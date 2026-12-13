#!/usr/bin/env python3
# Deterministic repair of speech-to-text manglings, so a spoken station name can be probed in the
# forms a directory actually stores. Pure text, no I/O, no deps beyond stdlib. Python 3.5 safe.
#
# WHY THIS EXISTS: RadioBrowser matches station names by LITERAL SUBSTRING. Whisper renders
# "Star 95.9" as "star ninety-five point nine" and "CHFM" as "C H F M"; neither is a substring of
# any real name, so both return zero candidates. These are MECHANICAL manglings with mechanical
# inverses -- repairing them needs no per-station table and no judgement.
#
# SCOPE, deliberately narrow: this only rewrites the QUERY. It never picks a station, never scores
# one, and never decides to play. A wrong rule here costs an extra fruitless probe; it cannot play
# the wrong thing. That is the difference between this and the alias table, where a bad key DID
# silently play another station.
import re

_ONES = {"zero": 0, "oh": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
         "six": 6, "seven": 7, "eight": 8, "nine": 9}
_TEENS = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
          "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
         "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SCALES = {"hundred": 100, "thousand": 1000}


def _is_number_word(t):
    return t in _ONES or t in _TEENS or t in _TENS or t in _SCALES

# "ninety-five" arrives hyphenated from Whisper as often as spaced.
_SPLIT_RE = re.compile(r"[\s\-]+")


def _tokens(q):
    return [t for t in _SPLIT_RE.split((q or "").lower()) if t]


def _is_num_piece(s):
    return bool(s) and (s == "." or s[0].isdigit())


def _fuse_numbers(toks):
    """Turn runs of number words into digit strings.

    Two shapes occur in real station names and both must survive:
      compound  -- "ninety five"    -> "95"   (tens + ones, read as one number)
      digit-run -- "nine five nine" -> "959"  (digits read one at a time)
    A tens word absorbs a following ones word; otherwise digits concatenate. "point" becomes "."
    so "ninety five point nine" lands on "95.9", which IS a substring of "Star 95.9".
    """
    out = []
    i = 0
    n = len(toks)
    # When a scale word has just multiplied out[-1] ("one hundred" -> 100), the NEXT number below
    # that scale is added to it rather than concatenated: "one hundred three" is 103, not 1003.
    pending_scale = 0
    while i < n:
        t = toks[i]
        val = None
        if t in _SCALES and out and out[-1][1] and "." not in out[-1][0]:
            # 100.x and 101.x are ordinary FM frequencies and this is a natural way to say them.
            # Without it the query is left as the useless literal "1 hundred".
            out[-1] = (str(int(out[-1][0]) * _SCALES[t]), True)
            pending_scale = _SCALES[t]
            i += 1
            continue
        if t == "and" and pending_scale and i + 1 < n and _is_number_word(toks[i + 1]):
            i += 1                      # "a hundred AND one" -- filler inside one spoken number
            continue
        if t in _TENS:
            val = _TENS[t]
            if i + 1 < n and toks[i + 1] in _ONES and _ONES[toks[i + 1]] != 0:
                val += _ONES[toks[i + 1]]
                i += 1
        elif t in _TEENS:
            val = _TEENS[t]
        elif t in _ONES:
            val = _ONES[t]

        if val is not None:
            if pending_scale and val < pending_scale:
                out[-1] = (str(int(out[-1][0]) + val), True)
                pending_scale = 0       # only the first remainder is additive
            else:
                out.append((str(val), True))
                pending_scale = 0
        elif t == "point" and out and out[-1][1] and i + 1 < n and _is_number_word(toks[i + 1]):
            # Only a decimal point when it actually sits BETWEEN spoken numbers. "West Point Radio"
            # and "Point Blank FM" are station names, and turning their "point" into "." corrupted
            # the query outright.
            out.append((".", True))
            pending_scale = 0
        else:
            out.append((t, False))
            pending_scale = 0
        i += 1
    # Join adjacent pieces THIS FUNCTION GENERATED ("9","5","9" -> "959"; "95",".","9" -> "95.9").
    # Only generated pieces fuse: a digit the user already said as a digit is a real token, and
    # fusing it corrupts the query -- "top 40 2000s" must not become "top 402000s".
    fused = []
    for text, generated in out:
        if fused and generated and fused[-1][1]:
            fused[-1] = (fused[-1][0] + text, True)
        else:
            fused.append((text, generated))
    return [text for text, _ in fused]


def _fuse_initials(toks):
    """Collapse a run of 2+ single letters into one token: "c h f m" -> "chfm".

    Whisper spells unfamiliar call signs out. A single stray letter is left alone -- "radio x" is a
    real name shape, and fusing it would corrupt more than it fixed.
    """
    out = []
    run = []
    for t in toks:
        if len(t) == 1 and t.isalpha():
            run.append(t)
            continue
        if len(run) >= 2:
            out.append("".join(run))
        else:
            out.extend(run)
        run = []
        out.append(t)
    if len(run) >= 2:
        out.append("".join(run))
    else:
        out.extend(run)
    return out


_LEADING_ARTICLE_RE = re.compile(r"^(?:the|a|an)\s+", re.IGNORECASE)


def strip_article(q):
    """"The Christmas Radio" -> "Christmas Radio".

    A leading article is almost never part of a station's stored name, and because matching is
    substring-based it breaks the ENTIRE query, not just the article. Observed live: 'Christmas
    Radio' returned 4 candidates, 'The Christmas Radio' returned 0.
    """
    return _LEADING_ARTICLE_RE.sub("", (q or "").strip())


def normalize(q):
    """Best single deterministic repair of a spoken query.

    ⚠️ ORDER IS LOAD-BEARING: initials fuse BEFORE the article is stripped. "A B C Jazz" is spelled
    out by Whisper as "a b c jazz", and stripping first ate the station's own first letter, leaving
    "bc jazz" -- which then scored as an anchored match against a real "BC Jazz" and would have
    played it. Fusing first gives "abc jazz", which has no leading article at all.
    """
    fused = " ".join(_fuse_initials(_tokens(q)))
    return " ".join(_fuse_numbers(_tokens(strip_article(fused)))).strip()


def variants(q):
    """Ordered, de-duplicated query forms to probe, ORIGINAL FIRST.

    Original first matters: it is the only form no rule has touched, so a query that was already
    correct keeps its exact current behaviour. These rules can then only ADD reach, never remove it.
    """
    out = []
    seen = set()
    for cand in (q, strip_article(q), normalize(q)):
        c = (cand or "").strip()
        if not c:
            continue
        # De-duplicate CASE-INSENSITIVELY. normalize() lowercases, so without this every ordinary
        # capitalised name ("Star 95.9", "Mega Hits") produced a second probe that differs only in
        # case -- a wasted round trip on exactly the lookups that are already failing.
        key = c.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(c)
    return out
