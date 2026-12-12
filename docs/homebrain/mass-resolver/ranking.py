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
    # None sorts last; ties keep original order.
    annotated.sort(key=lambda p: (p[1]["_rank"] is None, p[1]["_rank"] if p[1]["_rank"] is not None else 0, p[0]))
    return [s for _, s in annotated]


def is_confident(ranked):
    """Is the top candidate safe to play without asking?

    Deliberately conservative, but narrow: it only ever withholds a play when there is both a weak
    top match AND something else it could have meant. With one candidate there is nothing to
    disambiguate, so the old behaviour stands.
    """
    if not ranked:
        return False
    if len(ranked) == 1:
        return True
    top = ranked[0]
    # Favourites are hand-curated and matched by by_name(), which already applies the alias and
    # say_as handles. A favourite reaching the top is an intentional hit, not a coincidence.
    if top.get("source") == "favorite":
        return True
    r = top.get("_rank")
    return r is not None and r <= CONFIDENT_RANK


def ambiguous_names(ranked, cap):
    """The names to offer when is_confident() says no."""
    return [s.get("name") or "" for s in (ranked or [])[:cap] if s.get("name")]
