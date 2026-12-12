# MR-09 — Let the conversation agent resolve station names, instead of an alias table

**Status:** design only. **Nothing here is built or deployed.** No resolver code, HA script, exposure or
runtime config is changed by this document. Levers 1–2 touch the **exposed tool surface** and need
explicit owner approval before any edit.

**Date:** 2026-12-12 · **Owner decision pending** · Related: MR-08d, MR-08g, MR-06 ·
Operational record: `CHANGELOG.md` 2026-12-12

---

## 1. The problem, stated as the owner stated it

> "What we try to do here is to not be deterministic by using an LLM. So that defeats the purpose of us
> having to be specific or have aliases instead of benefiting from the LLM taking reasoning about what we
> want and translating that into the search."

This is correct, and the alias fix shipped on 2026-12-12 is a patch, not an answer. It costs one
hand-written entry per station, forever, and it only ever repairs failures that have **already happened
in the field**.

## 2. Why the LLM is not helping today

The pipeline is: Whisper → `conversation.openai_conversation` (**gpt-4o-mini**, tools) → `script.play_radio`
→ `/command` → resolver → MA/RadioBrowser.

The agent *is* an LLM, but `ha/scripts/play_radio.json` instructs it to behave like a transcription relay:

> "Station name, **VERBATIM as the user said it**."

followed by a hardcoded list of 17 station names. The resolver then hands that raw string to a **literal
substring** match. **No stage in the chain is permitted to reason.**

### Evidence (resolver.log, 2026-12-12)

| Spoken | Reached the resolver as | Candidates |
|---|---|---|
| "Star 95.9" | `star ninety-five point nine` | 0 |
| "CHFM" | `C H F M` | 0 |
| "The Christmas Radio" | `The Christmas Radio` | 0 |
| "Christmas radio" | `Christmas Radio` | 4 ✅ |

The directory entry is `CHFM-FM "Star 95.9" Calgary, AB`. Probing the public RadioBrowser API shows how
narrow the match is — only the exact `star 95.9` hits; `star 959`, `star ninety five nine`, `star 95.9 fm`
and `star 95.9 calgary` all return **0**.

⚠️ The verbatim instruction was not a mistake. It was written to stop the agent **inventing** station
names, and it does that job. Any change here must keep that guarantee.

## 3. Four levers

### Lever 1 — Make the field description ask for normalisation (prompt only, no code)

Replace "VERBATIM as the user said it" with a normalising instruction:

> Write the station as it would appear in a radio directory. Convert spoken numbers to digits
> ("ninety-five point nine" → "95.9"), join spelled-out call letters ("C H F M" → "CHFM"), drop a leading
> "The", drop filler ("the station", "please"). If you know the station's directory name or call sign,
> use it.

- **Cost:** one HA script field description. No resolver change.
- **Expected to catch — untested:** every failure in the table above. No probe has been run; §6
  decides whether this is worth anything on its own.
- **Risk:** the agent invents a plausible-but-wrong name, and unlike today's verbatim string there is no
  second chance. Mitigated by lever 2.
- ⚠️ **Both halves are unverified.** Neither that gpt-4o-mini does the mechanical conversions
  (digits, call letters) reliably, nor that it knows *Star 95.9 = CHFM = Calgary*. No probe is
  recorded anywhere in this repo. The mechanical half is the more plausible of the two, and that
  is a prior, not a result — §6 asks exactly this.

### Lever 2 — Let the agent offer several candidates, not one

Add an optional `station_alternates` field: *"2–3 alternative spellings, most likely first."* The resolver
tries each in order until one returns candidates.

- Keeps the verbatim string as one candidate. ⚠️ **"Costs nothing" only holds with an ordering
  guarantee.** Candidates are tried in order and the first one with hits wins, so if an invented
  name happens to substring-match a *different* real station in the global directory, that station
  plays and the verbatim candidate is never reached — the same "wrong station, silently" failure as
  the `chfm` hijack. **The verbatim string must be tried first**, or the alternates must be ranked
  rather than taken in order. §4 leans on this claim, so it has to be built, not assumed.
- Bounded: cap at 3, same search path, no new provider calls on the happy path.
- **This is the lever that actually buys LLM reasoning**, rather than swapping one brittle string for another.

### Lever 3 — Make a miss a conversation, not a dead end

Today a miss returns `not_found` and the turn ends with "I couldn't find a station for X."

Instead return what *was* found nearby (drop the number, search the distinctive token, filter by country),
so the agent can say: *"I didn't find Star 95.9 — I found Wild 95.3 and CHFM-FM. Which?"*

`script.find_stations` already exists to support this. Most "non-deterministic" of the four, and the one
that best fits an LLM's strengths. Overlaps MR-08g.

### Lever 4 — Allow `country` alongside `station`

`radio.py:32-55` returns on the **first** populated field, so `station` and `country` are mutually
exclusive. Searching `star` globally returns 60 stations; `star` + Canada finds CHFM immediately.

- Small, local, well-tested area. Removes a whole class of miss without any prompt change.

### Non-lever, worth noting

The house agent is **gpt-4o-mini** (`ONBOARDING.md` §Conversation agents; split recorded in
`2026-08-03-agent-split-routing-adr.md`, integration added 2026-06-27/28 — mid-2024 is the model's
release date, not the house's choice date). A newer model would plausibly do levers 1 and 2 better
for identical wiring. That is a config change, not a design change.

Note the house also runs `conversation.openai_conversation_2` (gpt-4o) on a second wake word. It has
**no tools**, so it never reaches `play_radio` and is irrelevant here — but "the house agent is
gpt-4o-mini" is a simplification, not the whole picture.

## 4. Recommendation

**Levers 1 + 2 together, then 4, then 3.**

1 alone trades a brittle transcription for a brittle guess. 2 alone leaves the agent still told to be a
relay. Together, the prompt stops suppressing the reasoning and alternates make trusting it safe. 4 is a
cheap independent win. 3 is the most valuable long-term and the largest change.

Aliases stay for genuine oddities only (`norok`), not as the primary mechanism.

## 5. What must be true before this ships

| Gate | Check |
|---|---|
| G1 | Agreed wording for the `station` description and `station_alternates`, reviewed before any HA edit |
| G2 | Resolver tries the **verbatim string first**, then the alternates, stopping at the first hit; unit tests incl. the empty/absent case, and one proving a wrong alternate cannot pre-empt the verbatim match |
| G3 | **No regression** on the 17 existing favourites and their `say_as` handles — full `test_radio.py` + `test_favorites.py` |
| G4 | Script backup to `~/script_backups/*.preMR09.json` before the HA change |
| G5 | Live check by `dry_run` for: Star 95.9, CHFM, christmas radio, russian songs, jazz, Costa Mix |
| G6 | Hallucination probe — ask for a station that does not exist; the reply must be an honest miss, not an invented play |

**Rollback:** restore the script backup (reverts the prompt) and/or the previous `radio.json`; the
resolver change is inert without the new field.

## 6. Open questions

- Does gpt-4o-mini reliably map a local frequency to a call sign, or only do the mechanical conversions?
  **Decides whether lever 1 is worth anything on its own.** Test before building.
- Should `station_alternates` be capped at 3, or should the resolver fan out and rank?
- Does lever 3's "here's what I did find" belong in the resolver, or in the agent via `find_stations`?
