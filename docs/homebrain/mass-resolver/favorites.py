#!/usr/bin/env python3
# Match radio.json favorites by name/country/genre/language. Pure. Python 3.5 safe.
import logging
import config
from match import match_rank, compact

LOG = logging.getLogger("resolver")


def _st(fav):
    return {"name": fav.get("name"), "uri": fav.get("uri"), "source": "favorite",
            "say_as": fav.get("say_as")}


def all_favorites(radio_cfg):
    """Every favorite, in radio.json order -- the order the listing reads them out in."""
    return [_st(f) for f in config.favorites(radio_cfg)]


def spoken_name(station):
    """What to SAY for a station: its short handle when it has one, else its real name.
    Cyrillic names are unusable aloud (Piper mangles them and the user cannot say them back),
    so a handle is the only useful thing to read out for those."""
    # Never return None: this feeds ", ".join() on the live media path, where a None would raise
    # a TypeError mid-turn instead of merely reading badly.
    st = station or {}
    return st.get("say_as") or st.get("name") or ""


def _alias_map(radio_cfg):
    """Explicit `aliases` plus each favorite's `say_as`, so one handle both gets read out and
    gets understood. Explicit aliases win: they are the hand-tuned STT-mangling repairs."""
    out = {}
    for f in config.favorites(radio_cfg):
        h = f.get("say_as")
        if h and f.get("name"):
            out[h] = f.get("name")
    out.update((radio_cfg or {}).get("aliases", {}))
    return out


_MIN_ALIAS_KEY = 4          # shorter keys would collide with ordinary words inside a long query
# ...and 4 is not enough for a SUBSTRING match, because compact() deletes the spaces that would
# have bounded the word. "chfm" (the spelled-out call sign "C H F M") is a substring of
# compact("touch fm"), compact("beach fm"), compact("french fm"), compact("church fm") and about
# fifteen other real station names -- so as a substring key it silently hijacks them. A short key
# is still safe as a WHOLE-query match, which is how "C H F M" has to resolve anyway, so the two
# thresholds are separate. Every other key in radio.json compacts to 5+; this bites only the ones
# that are exactly as long as a spelled-out call sign.
_MIN_SUBSTRING_KEY = 5


def _token_runs(ql):
    """Every contiguous run of whitespace-separated tokens, compacted.

    This is the boundary that compact() destroys. "play C.H.F.M." yields {"play", "chfm",
    "playchfm"} -- so a 4-char key matches the run it actually spells. "touch fm" yields
    {"touch", "fm", "touchfm"} and matches nothing, because "chfm" is not a run there, only an
    offset inside one. The agent does wrap station names ("Play Russian songs." is a real logged
    query), so a short key has to survive the wrapping without matching mid-word.
    """
    toks = [t for t in (ql or "").split() if t]
    runs = set()
    for i in range(len(toks)):
        acc = ""
        for j in range(i, len(toks)):
            acc += compact(toks[j])
            if acc:
                runs.add(acc)
    return runs


def match_alias(aliases, query, substring=False):
    """Provider-neutral alias match -> (key, target) or None. `key` keeps its configured casing.

    Exact first (case-insensitive, then compacted so "Costea-Mix" == "costea mix"). With
    substring=True (radio only) an alias key is also looked for INSIDE the query, longest key first,
    because radio station arguments arrive noisy and over-long. Playlists use the exact form only:
    a music query spans the whole library and a short alias must not swallow an unrelated title."""
    q = (query or "").strip()
    if not q or not aliases:
        return None
    lowered = {}
    for k, v in aliases.items():
        lowered[k.lower()] = (k, v)
    ql = q.lower()
    if ql in lowered:                       # exact alias, the cheap and unambiguous case
        return lowered[ql]
    qc = compact(ql)
    # Longest key first so the most specific alias wins; then alphabetical, so equal-length keys
    # resolve the same way on every run rather than inheriting dict order.
    ordered = sorted(lowered.keys(), key=lambda x: (-len(x), x))
    # Compacted-exact, in BOTH modes. This is a whole-query match -- the query IS the key once
    # punctuation and spacing are discarded ("C H F M", "C.H.F.M.") -- so there is nothing for a
    # short key to collide with, and it must run before the substring pass below rather than
    # being folded into it.
    for k in ordered:
        if qc and compact(k) == qc:
            return lowered[k]
    if not substring:
        return None
    # Token-run exact: safe for a short key, because the key must spell whole tokens rather than
    # land mid-word. This is what lets "C H F M" survive a "play …" wrapper without "touch fm"
    # resolving to the same station.
    runs = _token_runs(ql)
    for k in ordered:
        kc = compact(k)
        if len(kc) >= _MIN_ALIAS_KEY and kc in runs:
            LOG.info("radio alias matched %r as whole words in %r -> %r", k, q, lowered[k][1])
            return lowered[k]
    for k in ordered:
        kc = compact(k)
        if len(kc) < _MIN_SUBSTRING_KEY:
            continue
        if k in ql or (kc and kc in qc):
            LOG.info("radio alias matched %r inside %r -> %r", k, q, lowered[k][1])
            return lowered[k]
    return None


def resolve_alias(radio_cfg, query):
    """Map a spoken/STT-mangled station name onto its canonical name via radio.json `aliases`
    (returns the query unchanged when there is no alias). Exposed so the MA/RadioBrowser search
    can use the SAME canonical name as the local favorites match -- otherwise an alias only ever
    helps stations that happen to be listed in radio.json. Substring matching, keys shorter than 4
    chars skipped (they would fire on ordinary words) -- see match_alias."""
    q = (query or "").strip()
    hit = match_alias(_alias_map(radio_cfg), q, substring=True)
    return hit[1] if hit else q


def by_name(radio_cfg, query):
    favs = config.favorites(radio_cfg)
    q = (query or "").strip()
    target = resolve_alias(radio_cfg, q)
    tl = target.strip().lower()
    out = []
    seen = set()
    # 1) exact case-insensitive raw-name match (works for non-ASCII/Cyrillic names)
    for f in favs:
        if (f.get("name") or "").strip().lower() == tl and f.get("uri") not in seen:
            seen.add(f.get("uri")); out.append(_st(f))
    # 2) ASCII fuzzy fallback via match_rank
    ranked = []
    for f in favs:
        if f.get("uri") in seen:
            continue
        r = match_rank(target, f.get("name"))
        if r is not None:
            ranked.append((r, f))
    ranked.sort(key=lambda t: t[0])
    for _, f in ranked:
        if f.get("uri") not in seen:
            seen.add(f.get("uri")); out.append(_st(f))
    return out


def by_country(radio_cfg, code):
    return [_st(f) for f in config.favorites(radio_cfg) if f.get("country") == code]


def by_genre(radio_cfg, synonyms):
    want = set(str(x).lower() for x in (synonyms or []))
    out = []
    for f in config.favorites(radio_cfg):
        genres = set(str(g).lower() for g in (f.get("genres") or []))
        if genres & want:
            out.append(_st(f))
    return out


def by_language(radio_cfg, code):
    return [_st(f) for f in config.favorites(radio_cfg) if f.get("language") == code]
