#!/usr/bin/env python3
# Score station candidates against what was asked for, and decide whether the best one is good
# enough to PLAY without confirming. Pure functions, no I/O. Python 3.5 safe.
#
# WHY: until now the radio path played candidates[0] unconditionally -- whatever order Music
# Assistant happened to return. There was no notion of a good match versus a poor one, so a weak
# substring hit on an unrelated station was indistinguishable from an exact hit and played just the
# same. That is how a request for CHFM played Touch FM.
#
# match_rank already existed in match.py and was used for favourites and music, but never for radio
# results. This wires it up and adds the gate on top.
import match

# match_rank: 0 exact, 1 prefix, 2 substring, 3 all-words, 4 close typo, None no match.
# At or below this, a single top candidate is played without asking.
# 0 and 1 are anchored matches -- the station's name STARTS with what was asked for. 2 is a bare
# substring, which is exactly the "chfm" inside "Touch FM" shape, so it must not be auto-played
# when there is anything else to choose from.
CONFIDENT_RANK = 1


def rank_stations(query, stations):
    """Return stations ordered best-first, each annotated with _rank.

    Stable within a rank: Music Assistant's own ordering is a weak popularity signal and is worth
    keeping as the tie-break. Unmatched stations (_rank None) keep their place at the END rather
    than being dropped -- on a genre or country browse the names legitimately do not contain the
    query, and discarding them would empty the result.
    """
    annotated = []
    for i, st in enumerate(stations or []):
        s = dict(st)
        s["_rank"] = match.match_rank(query, st.get("name")) if query else None
        annotated.append((i, s))
    # Curated first, so the ORDER agrees with the gate: is_confident() looks only at the top
    # candidate, and a curated station often scores None (Cyrillic names, say_as handles). Sorting
    # on rank alone let an uncurated hit outrank the station a human had explicitly named, and the
    # gate then judged the wrong one. After that: None sorts last; ties keep original order.
    annotated.sort(key=lambda p: (not p[1].get("_curated"),
                                  p[1]["_rank"] is None,
                                  p[1]["_rank"] if p[1]["_rank"] is not None else 0,
                                  p[0]))
    return [s for _, s in annotated]


def is_confident(ranked):
    """Is the top candidate safe to play without asking?

    Two ways to earn a play, and no others:

      _curated  -- a human in radio.json declared that this phrase means this station, by naming it
                   a favourite or writing the alias that found it. That is a stronger statement
                   than any score, and it is the only trust this module extends on faith.
      _rank     -- an ANCHORED name match: the station's name is, or starts with, what was asked
                   for. Rank 2 is a bare substring, which is the "chfm" inside "Touch FM" shape,
                   so it never qualifies.

    ⚠️ There is deliberately NO "only one candidate, so play it" rule. One weak candidate is still
    a weak candidate: a lone incidental substring hit is EXACTLY the original incident, where a
    request for CHFM played Touch FM and nothing else had come back. "Nothing to disambiguate" is
    not the same claim as "the match is good", and the honest answer to a poor lone match is to
    confirm it, not to act on it.

    ⚠️ And NO rule keyed on source == "favorite". That field does not mean curated:
    radiobrowser.station_from_item() sets it for ANY Music Assistant library item, including one
    found by nothing but MA's own substring search. An earlier version of this gate trusted it and
    re-created the very bug it exists to prevent.
    """
    if not ranked:
        return False
    top = ranked[0]
    if top.get("_curated"):
        return True
    r = top.get("_rank")
    return r is not None and r <= CONFIDENT_RANK


def ambiguous_names(ranked, cap, display=None):
    """The names to offer when is_confident() says no.

    `display` must be the caller's speech-facing name function. Raw directory names are not
    speakable -- Cyrillic is mangled by Piper and unrepeatable by the user, and RadioBrowser names
    carry bitrate cruft ("Hit FM (UKraine) - 128kb/s") -- so a question built from them cannot be
    answered, which would make withholding the play strictly worse than guessing.
    """
    out = []
    for s in (ranked or [])[:cap]:
        n = display(s) if display else (s.get("name") or "")
        if n:
            out.append(n)
    return out


def public(stations):
    """Strip this module's internal annotations before a station leaves the resolver."""
    return [dict((k, v) for k, v in s.items() if not k.startswith("_")) for s in (stations or [])]
