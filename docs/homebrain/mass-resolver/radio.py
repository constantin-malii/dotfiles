#!/usr/bin/env python3
# Radio capability: play/find by name/country/genre/language, favorites-first then
# RadioBrowser, with dry-run and honest feedback. Python 3.5 safe.
import logging, threading
import capability
import command_result as cr
import config
import favorites
import match
import radiobrowser as rb
import ranking
import spoken

LOG = logging.getLogger("resolver")


def _dedupe(stations, cap):
    seen_uri = set(); seen_name = set(); out = []
    for s in stations:
        u = s.get("uri")
        n = (s.get("name") or "").strip().lower()
        if (not u) or (u in seen_uri) or (n and n in seen_name):
            continue
        seen_uri.add(u)
        if n:
            seen_name.add(n)
        out.append(s)
        if len(out) >= cap:
            break
    return out


# Query forms to try against Music Assistant for one spoken name, at most. Each is a round trip,
# but the loop stops as soon as it has enough candidates -- so a name that already works costs
# exactly one probe, as before, and only a FAILING lookup pays for the extra attempts. A failing
# lookup previously cost the user the whole request.
_MAX_NAME_PROBES = 4


def _name_probes(radio_cfg, q):
    """Ordered query forms for a spoken station name.

    A CURATED ALIAS GOES FIRST when one fires. It is a human stating that this exact phrase means
    that exact station, which outranks both the raw text and any rule here -- and the raw text is
    known bad in that case, since needing an alias is why it exists. It also matters that the alias
    runs at all: the loop below stops once it has enough candidates, so a junk hit on the raw text
    could otherwise fill the cap and the alias would never be tried.

    Otherwise the untouched original leads, so anything that resolves today resolves on probe 1 and
    the repairs never run.
    """
    probes = list(spoken.variants(q))
    sq = favorites.resolve_alias(radio_cfg, q)
    if sq and sq not in probes:
        probes.insert(0, sq)
        LOG.info("radio alias %r -> %r", q, sq)
    return probes[:_MAX_NAME_PROBES]


def _matched_as_words(query, name):
    """Did `query` match `name` as WORDS, rather than as a fragment of letter soup?

    These are match_rank's clean-text tests only -- exact, prefix, substring, all-words -- with its
    compacted and close-typo paths deliberately left out. compact() deletes spaces, so under it
    "chfm" sits inside "Touch FM", "Beach FM" and "French FM"; that is the single mechanism behind
    every wrong-station incident here. Requiring whole words is what separates a real hit like
    "smooth jazz" in "101 SMOOTH JAZZ" from a coincidence.
    """
    q = match.clean(query)
    n = match.clean(name)
    if not q or not n:
        return False
    # The substring test is PADDED, so it only matches on word boundaries. A bare `q in n` is a
    # raw substring on cleaned text and reopens the incident shape without needing compact() at
    # all: "star" sits inside "Mustard Radio", "ouch" inside "Touch FM", "hit" inside "White
    # Radio". Each scores match_rank 2, so each would have been handed full trust.
    if n == q or n.startswith(q) or (" " + q + " ") in (" " + n + " "):
        return True
    return all(w in n.split() for w in q.split())


def _curate_named(radio_cfg, q, stations):
    """Curate only the favourites the query actually named.

    favorites.by_name() has two passes: an exact case-insensitive name match, then a match_rank
    FUZZY fallback that also returns compacted-substring and close-typo hits. Curating everything
    it returned handed full trust to a guess: with a favourite called "Touch FM" and no alias, the
    query "chfm" reached it through compaction and played without asking -- the original incident,
    arriving via the favourites path instead of RadioBrowser.

    A human vouched for the STATION, not for every phrase that might collide with its name. So the
    flag is earned by an exact hit on the name or the alias target, or by matching it on word
    boundaries; a compaction-only or typo hit is left to the rank gate. say_as handles are covered
    because _alias_map folds them into the alias map, so resolve_alias turns a handle into the real
    name before this comparison.
    """
    target = (favorites.resolve_alias(radio_cfg, q) or "").strip().lower()
    raw = (q or "").strip().lower()
    out = []
    for s in stations:
        name = (s.get("name") or "").strip().lower()
        earned = bool(name) and (name in (target, raw)
                                 or _matched_as_words(target, name)
                                 or _matched_as_words(raw, name))
        out.append(dict(s, _curated=True) if earned else dict(s))
    return out


def _by_name(ma, radio_cfg, q, cap):
    """Return (stations, scoring_query).

    `scoring_query` is the query form that actually produced the Music Assistant hits, and it is
    what the confidence gate must score against. Scoring the RAW spoken text instead is wrong
    whenever a probe other than the first one matched: an alias exists precisely to declare the raw
    text unusable, so "C H F M" scores None against "Star 95.9" and the gate would withhold the
    station the alias had just correctly identified.

    Stopping at the first non-empty probe is both cheaper and safer. Cheaper: a name that already
    works costs exactly one round trip, as it always did -- only a lookup that would otherwise have
    failed outright pays for the retries. Safer: the probes are ordered by how much they are
    trusted, so once a form has matched, continuing would only fold in results from forms this code
    trusts LESS, giving a repaired guess a chance to compete with a station the user named exactly.
    """
    out = _curate_named(radio_cfg, q, favorites.by_name(radio_cfg, q))
    alias = favorites.resolve_alias(radio_cfg, q)
    for p in _name_probes(radio_cfg, q):
        hits = rb.search(ma, p, cap)
        if not hits:
            continue
        # A hit found through the alias carries the alias author's authority -- but only as far as
        # the author actually went. They vouched that the phrase means the TARGET station, not
        # that every Music Assistant substring hit on that target is it. Searching "Star 95.9"
        # also returns "Superstar 95.9", which curating blindly played for "chfm". So an alias hit
        # earns the flag through the same test as a favourite, and anything else falls to the gate.
        out.extend(_curate_named(radio_cfg, q, hits)
                   if (alias and p == alias and alias != q) else hits)
        return out, p
    return out, q


def _candidates(ma, radio_cfg, params, cap):
    """Return (ordered stations, target_label, scoring_query).

    Every dimension the caller supplied contributes candidates. This used to be an exclusive
    if/elif chain, so "a Romanian station playing jazz" could only ever be searched as ONE of
    those, chosen upstream before anything was known about what exists.

    ⚠️ Candidates from the dimensions are CONCATENATED, not intersected, and the whole list is
    capped afterwards -- so a station query that fills the cap leaves no room for the others. A
    true "Romanian AND jazz" needs intersection, which is a separate change.
    """
    out = []
    labels = []
    scoring_query = ""
    if params.get("station"):
        word = params["station"]
        found, scoring_query = _by_name(ma, radio_cfg, word, cap)
        out.extend(found)
        labels.append(word)
    if params.get("country"):
        word = params["country"]; code = config.resolve_country(radio_cfg, word)
        if code:
            out.extend(favorites.by_country(radio_cfg, code))
            out.extend(rb.country_stations(ma, code, cap))
        labels.append(word)
    if params.get("language"):
        word = params["language"]; code = config.resolve_language(radio_cfg, word)
        if code:
            out.extend(favorites.by_language(radio_cfg, code))
            out.extend(rb.language_stations(ma, code, cap))
        labels.append(word)
    if params.get("genre"):
        word = params["genre"]; canonical, synonyms = config.resolve_genre(radio_cfg, word)
        out.extend(favorites.by_genre(radio_cfg, synonyms))
        out.extend(rb.genre_stations(ma, canonical, cap))
        labels.append(word)
    return _dedupe(out, cap), ", ".join(labels), scoring_query


def _disp(station):
    """Presentation name for chat text and metadata. RadioBrowser names carry bitrate/quality cruft
    ("Hit FM (UKraine) - 128kb/s"); curated favorites are hand-named and are left exactly alone.
    Matching and dedupe already ran on the RAW names in `resolve`, so this is UX-only and cannot
    change which station is chosen -- and the logs below deliberately keep the raw name, so a report
    of "it played the wrong thing" is still diagnosable."""
    st = station or {}
    name = st.get("name") or ""
    return rb.tidy_name(name) if st.get("source") == "radiobrowser" else name


def _spoken(station):
    """What to SAY: the short handle when the station has one -- a Cyrillic name is unusable aloud,
    Piper mangles it and the user cannot say it back -- else the tidied display name. Never None:
    this feeds ", ".join() on the live path."""
    handle = (station or {}).get("say_as")
    return handle if handle else _disp(station)


class RadioCapability(capability.Capability):
    name = "radio"

    def __init__(self, timer_factory=None):
        self._timer_factory = timer_factory or threading.Timer

    def _confirm_play_later(self, ctx, rid, station, uri):
        """`RADIO PLAYING` only ever meant "MA accepted the request" -- it was logged straight off
        the play call's return, so a station that resolved fine and produced NO AUDIO still logged
        as a success. Read the player back a few seconds later and log what actually happened.

        Runs on a timer thread so the synchronous tool call pays no extra latency; diagnostic only,
        it never changes the result already returned to the caller."""
        secs = int(getattr(ctx.settings, "radio_confirm_after_ms", 8000)) / 1000.0
        if secs <= 0:
            return
        zone = getattr(ctx.settings, "ceiling_entity", "") or ""
        if not zone:
            return

        def check():
            try:
                st = ctx.ha.get_entity_state(zone) or {}
                cid = (st.get("attributes") or {}).get("media_content_id") or ""
                state = st.get("state")
                match = bool(cid) and (uri in cid or cid in uri)
                if state == "playing" and match:
                    LOG.info("RADIO CONFIRM req=%s %r is playing (cid=%s)", rid, station, cid)
                else:
                    LOG.warning("RADIO CONFIRM req=%s %r NOT confirmed after %.0fs: state=%s cid=%s "
                                "requested=%s -- MA accepted the play but the zone is not playing it",
                                rid, station, secs, state, cid, uri)
            except Exception as e:
                LOG.warning("RADIO CONFIRM req=%s read failed (%r)", rid, e)

        try:
            t = self._timer_factory(secs, check)
            t.daemon = True                      # never hold up a resolver shutdown
            t.start()
        except Exception as e:
            LOG.warning("RADIO CONFIRM req=%s could not arm check (%r)", rid, e)

    def resolve(self, ctx, params):
        radio_cfg = ctx.radio_cfg or {}
        d = config.radio_defaults(radio_cfg)
        ma = ctx.ma_factory()
        rid = params.get("_rid", "")
        try:
            if getattr(ma, "s", None) is None:
                ma.connect()
            mode = params.get("mode") or "play"
            filtered = any(params.get(k) for k in ("station", "country", "language", "genre"))
            # A bare "play radio" has no station: fall back to the configured default rather than
            # picking an arbitrary favorite.
            if not filtered and mode == "play" and d.get("default_station"):
                params = dict(params); params["station"] = d["default_station"]; filtered = True
            # A bare "list my favourites" has no filter either -- that used to fall through
            # _candidates() to `return [], ""` and answer "I couldn't find a station".
            listing = (not filtered and mode == "find")
            if listing:
                cands, label, scoring_query = favorites.all_favorites(radio_cfg), "favorites", ""
            else:
                cands, label, scoring_query = _candidates(ma, radio_cfg, params, d["find_internal"])
            dry_run = bool(params.get("dry_run"))
            LOG.info("req=%s radio mode=%s target=%r candidates=%d", rid, mode, label, len(cands))
            return {"ma": ma, "mode": mode, "candidates": cands, "label": label,
                    "dry_run": dry_run, "find_speak": d["find_speak"],
                    "listing": listing, "favorites_speak": d.get("favorites_speak", 5),
                    # The query form that actually FOUND these stations -- not the raw spoken text.
                    # Only a name can be scored against a station's name, so only a name request is
                    # gated; a genre or country request legitimately returns stations whose names
                    # share nothing with it, and leaves this empty.
                    "query": scoring_query}
        except Exception:
            ma.close()
            raise

    def validate(self, ctx, resolved):
        # An empty FAVOURITES listing is not a failed lookup -- "I couldn't find a station for
        # favorites" is nonsense. execute() answers it plainly instead.
        if resolved.get("listing"):
            return None
        if not resolved.get("candidates"):
            label = resolved.get("label") or "that"
            resolved["ma"].close()
            return {"code": "not_found", "reason": "no match",
                    "chat_text": "I couldn't find a station for " + label + ".",
                    "spoken_text": "I couldn't find a station for " + label + ".",
                    "metadata": {"label": label}}
        return None

    def execute(self, ctx, resolved, rid):
        ma = resolved["ma"]
        mode = resolved["mode"]
        cands = resolved["candidates"]
        label = resolved.get("label") or "that"
        find_speak = resolved.get("find_speak") or 3
        try:
            if mode == "find" and resolved.get("listing"):
                total = len(cands)
                if total == 0:
                    spoken = "You don't have any favourites yet."
                    return cr.ok(self.name, rid, spoken, spoken_text=spoken,
                                 metadata={"stations": [], "mode": "find", "label": label})
                cap = resolved.get("favorites_speak") or 5
                names = [_spoken(s) for s in cands[:cap]]
                joined = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
                if total <= cap:
                    spoken = "You have %d favourites: %s." % (total, joined)
                else:
                    spoken = "You have %d favourites. The first %d are: %s." % (total, len(names), joined)
                return cr.ok(self.name, rid, spoken, spoken_text=spoken,
                             metadata={"stations": ranking.public(cands), "mode": "find", "label": label})

            if mode == "find":
                picked = cands[:find_speak]
                names = [_disp(s) for s in picked]
                # SPEAK the handles: a Cyrillic station name is unusable aloud (Piper mangles it and
                # the user cannot say it back). The chat text keeps the real names.
                said = [_spoken(s) for s in picked]
                if len(names) == 1:
                    spoken = "I found " + said[0] + "."
                    chat = "Here are some stations: " + names[0] + "."
                else:
                    spoken = "I found " + ", ".join(said[:-1]) + " and " + said[-1] + "."
                    chat = "Here are some stations: " + ", ".join(names[:-1]) + " and " + names[-1] + "."
                return cr.ok(self.name, rid, chat, spoken_text=spoken,
                             metadata={"stations": ranking.public(cands), "mode": "find", "label": label})

            # mode == play
            query = resolved.get("query") or ""
            if query:
                # Score by name and refuse to commit on a weak match when there is a real
                # alternative. Before this, play took candidates[0] in whatever order Music
                # Assistant returned, so an incidental substring hit on an unrelated station was
                # indistinguishable from an exact one -- which is how a request for CHFM started
                # Touch FM. Withholding costs the user one extra turn; guessing costs them the
                # wrong room filling with the wrong station.
                cands = ranking.rank_stations(query, cands)
                if not ranking.is_confident(cands):
                    # SPEAK the handles, as every other speech path here does: a raw Cyrillic or
                    # bitrate-suffixed directory name is unusable aloud, and a question the user
                    # cannot repeat back would make withholding worse than guessing.
                    names = ranking.ambiguous_names(cands, find_speak, display=_spoken)
                    if not names:
                        # Every candidate was nameless, so there is nothing to offer and no
                        # question to ask. Fall through to the honest miss rather than raising.
                        LOG.warning("req=%s radio AMBIGUOUS query=%r but no speakable names",
                                    rid, query)
                        return cr.err(self.name, rid, "not_found", "no match",
                                      "I couldn't find a station for " + label + ".",
                                      spoken_text="I couldn't find a station for " + label + ".",
                                      metadata={"label": label, "played": False})
                    if len(names) == 1:
                        spoken_text = "I found " + names[0] + ". Did you want that one?"
                    else:
                        joined = ", ".join(names[:-1]) + " or " + names[-1]
                        spoken_text = "I'm not sure which you meant. Did you want " + joined + "?"
                    LOG.info("req=%s radio AMBIGUOUS query=%r top=%r rank=%s offering=%d",
                             rid, query, cands[0].get("name"), cands[0].get("_rank"), len(names))
                    return cr.ok(self.name, rid, spoken_text, spoken_text=spoken_text,
                                 metadata={"stations": ranking.public(cands), "mode": "ambiguous",
                                           "label": label, "played": False})
            chosen = cands[0]
            disp = _disp(chosen)                 # presentation only; logs below keep the raw name
            md = {"uri": chosen["uri"], "station": disp, "source": chosen["source"], "mode": "play"}
            if resolved["dry_run"]:
                LOG.info("[DRY-RUN] req=%s WOULD PLAY radio %r uri=%s source=%s",
                         rid, chosen["name"], chosen["uri"], chosen["source"])
                md["played"] = False
                return cr.ok(self.name, rid, "Would play " + disp + ".",
                             spoken_text=None, metadata=md)
            pr = ma.play(ctx.settings.queue_id, chosen["uri"])
            if (not pr) or ("error_code" in pr):
                # Log MA's own explanation, not just the bare code: `code=2` alone identifies
                # nothing, and this is the layer where the known playback-lock/stream failures land.
                LOG.error("req=%s RADIO PLAY FAILED code=%s details=%r station=%r uri=%s (MA refused "
                          "the play; resolution was fine)", rid,
                          pr.get("error_code") if pr else None,
                          (pr.get("details") or pr.get("error") or pr.get("message")) if pr else None,
                          chosen["name"], chosen["uri"])
                md["played"] = False
                return cr.err(self.name, rid, "play_failed", "play failed",
                              "I found " + disp + ", but couldn't start it.",
                              spoken_text="I found " + disp + ", but couldn't start it.",
                              metadata=md)
            # "accepted", not "playing" -- MA returning without an error_code says nothing about audio.
            LOG.info("req=%s RADIO PLAY ACCEPTED by MA %r uri=%s source=%s (confirming shortly)",
                     rid, chosen["name"], chosen["uri"], chosen["source"])
            self._confirm_play_later(ctx, rid, chosen["name"], chosen["uri"])
            md["played"] = True
            return cr.ok(self.name, rid, "Playing " + disp + ".",
                         spoken_text=None, metadata=md)
        finally:
            ma.close()


def resolve_radio(ctx, params, rid):
    """Legacy wrapper: runs RadioCapability and maps CommandResult back to the Inc 1 dict."""
    res = capability.run(RadioCapability(), ctx, params, rid)
    md = res.get("metadata") or {}
    out = {"ok": res["ok"], "intent": "radio", "request_id": rid,
           "spoken": res.get("spoken_text")}
    # play fields
    for k in ("uri", "station", "source", "played"):
        if k in md:
            out[k] = md[k]
    # find fields
    if "stations" in md:
        out["stations"] = md["stations"]
    # speak_success: True when ok and spoken_text is not None (find-list case)
    out["speak_success"] = bool(res["ok"] and res.get("spoken_text") is not None)
    if not res["ok"]:
        out["reason"] = (res.get("error") or {}).get("reason")
    return out
