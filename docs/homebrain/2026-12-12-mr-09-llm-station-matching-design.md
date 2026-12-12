# MR-09 — Natural-language station lookup: search first, act only when sure

**Status:** resolver work **built and tested, not deployed**. The `find_radio` tool is **design only**
and touches the exposed tool surface — it needs explicit owner approval before any HA edit.

**Date:** 2026-12-12 · **Revised 2026-12-12 after review** · Related: MR-08d, MR-08g, MR-06,
`2026-08-03-agent-split-routing-adr.md` · Operational record: `CHANGELOG.md` 2026-12-12

---

## 0. What changed in this revision, and why

The first draft of this document recommended **"let the conversation agent resolve station names"** —
loosen the prompt, trust gpt-4o-mini to name the station, add alternates. That recommendation was
made without reading `2026-08-03-agent-split-routing-adr.md`, which is **accepted and live**, and
which had already considered and rejected that trade:

> 2. **Keep command handling deterministic** — NL-01's original goal; live evidence this week showed
>    the LLM mis-selecting tools (volume requests landing on `ceiling_pause`, **the wrong station
>    played**).

> Option B (LLM-first, local fallback) … trades a **safe** failure mode ("didn't understand") for an
> **unsafe** one (**wrong action taken**).

That is not an abstract objection. On the same day this document was first written, a four-character
alias key (`chfm`) substring-matched **Touch FM**, **Beach FM** and a dozen others, and the live
system played the wrong station for a correctly-understood request. The ADR's stated fear reproduced
itself within hours.

**The original framing is therefore withdrawn.** It is kept visible in §6 rather than deleted,
because the reasoning behind a reversed decision is worth more than a clean document.

## 1. The problem, stated as the owner stated it

> "What we try to do here is to not be deterministic by using an LLM. So that defeats the purpose of
> us having to be specific or have aliases instead of benefiting from the LLM taking reasoning about
> what we want and translating that into the search."

and, on what the system should be able to answer:

> "Let's say I want to search something, but I don't know. So I'm saying this, or a radio station
> that has this songs or this type of genre … using an LLM to reason and do that would be more
> efficient than just trying to deterministically scan across several things and build up a
> convoluted logic there."

Both are correct, and the alias fix shipped earlier on 2026-12-12 answers neither. It costs one
hand-written entry per station, forever, and only ever repairs failures that have **already happened
in the field**.

## 2. The resolution: split understanding from action

The apparent conflict between "use the LLM's reasoning" and "keep commands deterministic" dissolves
once the two halves of a request are separated:

| Half | Who decides | Why it is safe there |
|---|---|---|
| **What to search for** — "something with old rock, maybe Romanian" → terms | **LLM** | This is where a deterministic implementation would need the convoluted synonym tables. Being wrong costs a fruitless search. |
| **What exists** | **RadioBrowser only** | The LLM never asserts a station exists. This is the hallucination boundary. |
| **Which result is best, among real ones** | **LLM** (after the search) | It is choosing among stations that came back, not inventing one. |
| **Whether to act** | **Deterministic code** | The unsafe step. Gated on a score, not on judgement. |

**The ADR forbids non-deterministic _actions_, not non-deterministic _search_.** A search that ends
in a question is safe by construction: the worst outcome is *"I found three — which one?"* rather
than the wrong station filling the room. That is precisely the trade the ADR was protecting, and it
puts the LLM's reasoning where being wrong is cheap.

## 3. Why lookups failed, with evidence

The pipeline is: Whisper → `conversation.openai_conversation` (**gpt-4o-mini**, tools) →
`script.play_radio` → `/command` → resolver → MA/RadioBrowser.

### 3.1 Evidence (resolver.log, 2026-12-12)

| Spoken | Reached the resolver as | Candidates |
|---|---|---|
| "Star 95.9" | `star ninety-five point nine` | 0 |
| "CHFM" | `C H F M` | 0 |
| "The Christmas Radio" | `The Christmas Radio` | 0 |
| "Christmas radio" | `Christmas Radio` | 4 ✅ |

The directory entry is `CHFM-FM "Star 95.9" Calgary, AB`. Probing the public RadioBrowser API shows
how narrow the match is — only the exact `star 95.9` hits; `star 959`, `star ninety five nine`,
`star 95.9 fm` and `star 95.9 calgary` all return **0**.

### 3.2 Four structural causes, all now addressed in code

| # | Cause | Evidence | Fixed by |
|---|---|---|---|
| C1 | No query normalisation anywhere. `radiobrowser.search()` passed the string to MA verbatim. | `radiobrowser.py:68` | `spoken.py` |
| C2 | Search dimensions were mutually exclusive — station **xor** country **xor** language **xor** genre. | `radio.py` `_candidates`, old if/elif chain | fan-out in `_candidates` |
| C3 | `match_rank` existed but was **never applied to radio results**; play took `candidates[0]` in MA's order. | used only in `favorites.py:148`, `music.py:81` | `ranking.py` |
| C4 | The agent has only one radio verb. `play_radio.json` hardcodes `"mode": "play"`; `mode=find` is fully implemented in the resolver but **unreachable**. | `play_radio.json` sequence; `radio.py` `execute` | **not fixed — §5** |

⚠️ C4 is why *"is there any Star 95-something station?"* cannot work today, and it has nothing to do
with aliases or normalisation. The system cannot ask. It can only act.

## 4. What is built (commits `05ffebd`, `115a312`)

Resolver only. **Not deployed. No HA script, exposure or runtime config touched.**

**`spoken.py` — deterministic repair of the query, and nothing else.** Number words to digits in both
readings (`ninety five point nine` → `95.9`; `nine five nine` → `959`), spelled-out call signs
(`C H F M` → `chfm`), leading article (`The Christmas Radio` → `Christmas Radio`).

It rewrites the **query** only — it never names, scores or plays a station, so a bad rule costs one
fruitless probe. This is the structural difference from the alias table, where a bad key silently
played a different station.

**Fan-out and probe order in `radio.py`.** Every supplied dimension contributes candidates. A spoken
name is probed as: curated alias (if one fires) → untouched original → deterministic repairs.
Probing stops at the first form that finds anything, so a name that already works still costs
exactly one round trip; only a lookup that would have failed outright pays for retries.

The alias leads deliberately: needing an alias is proof the raw text is bad, and because probing
stops on the first hit, a junk match on the raw text would otherwise be taken and the alias never
tried. *(Caught by an existing test during implementation, not by design foresight.)*

**`ranking.py` — the gate.** Play requires an anchored match (`match_rank` 0 or 1), a curated
favourite, or no alternative to choose from. Otherwise it names what it found and asks. The gate
applies **only when a station name was requested** — genre, country and language results legitimately
share no words with the query, and gating them would break every working category request.

**Verification.** 1097 tests green. `spoken.py`, `ranking.py` and `radio.py` were each
mutation-checked against seeded defects — 6, 7 and 7 respectively, all caught. ⚠️ The first mutation
run was **invalid**: a stale `__pycache__` made a clean baseline look like a failure, so those
results were discarded and the run repeated with bytecode disabled. Nothing here has been exercised
against the live system.

## 5. What is NOT built — `find_radio` (needs approval)

A second verb, so the agent can look something up without committing to it.

- Free-text `query`, plus optional `country` / `language` / `genre`. The agent passes its own
  interpretation, not a verbatim transcript.
- Calls the resolver with `mode=find`, which **already works** — it returns and speaks candidates.
- The agent reads the real names back and either asks, or calls `play_radio` on a resolved name.

**This changes the exposed tool surface, which `CLAUDE.md` forbids without explicit approval.** It is
listed here as a proposal, not a plan.

Open design questions:
- Should `find_radio` return URIs, so `play_radio` can take a resolved identifier rather than a name
  that must be matched a second time? (Cleaner, but widens the tool's output surface.)
- Does the 17-name list in `play_radio.json`'s `station` description shrink once the agent can look
  names up? Probably — but that is an edit to live config and belongs in its own change.

## 6. Withdrawn: the original levers

Kept for the record. **Not recommended.**

- **Lever 1 — loosen the `station` description so the agent normalises.** Superseded by `spoken.py`,
  which does the mechanical conversions deterministically and testably. The half of lever 1 that
  `spoken.py` does *not* replace — the agent knowing *Star 95.9 = CHFM = Calgary* — was never probed,
  and remains unverified.
- **Lever 2 — `station_alternates`.** The draft called this "costs nothing"; it does not. Candidates
  were to be tried in order, so an invented name that substring-matched a different real station
  would play it, and the verbatim candidate would never be reached — the `chfm` hijack exactly.
  Superseded by fan-out plus ranking, which compares candidates instead of racing them.
- **Lever 3 — make a miss a conversation.** **Retained**, and is now §5 plus the gate in §4.
- **Lever 4 — allow `country` alongside `station`.** **Built** (§4, fan-out).

**On the model.** The house agent is gpt-4o-mini (`ONBOARDING.md` §Conversation agents; split in the
2026-08-03 ADR, integration added 2026-06-27/28). A newer model would plausibly do §5 better for
identical wiring — a config change, not a design change. Note `conversation.openai_conversation_2`
(gpt-4o) has **no tools**, so it never reaches `play_radio` and is irrelevant here.

## 7. Unresolved, and blocking

**"Play chfm" produced no tool call at all.** resolver.log for 2026-12-12 shows a complete voice turn
(`TURN start 12:35:32`, DUCK, `SAY start 12:35:38`, finished 12:35:46) with **zero `radio mode=play`
lines** and no `MISS query=` line. The resolver was never asked.

Nothing in §4 or §5 changes this, because the failure is upstream of the resolver entirely. Cause
unknown — the inference that the local intent agent answered first is **unproven**. Needs either HA's
conversation log (no HA token currently available) or a live session tailing `resolver.log` while
phrases are tried.

## 8. Gates before anything ships

| Gate | Check | State |
|---|---|---|
| G1 | Resolver suite green, including the 17 favourites and their `say_as` handles | ✅ 1097 tests |
| G2 | Mutation-check every new module; no test that passes against its own bug | ✅ 20 seeded defects caught |
| G3 | Deploy backup under `~/mass-resolver/.bak/<ts>/`, and `py_compile` on host Python 3.5.2 | ⬜ |
| G4 | Live `dry_run` for: Star 95.9, CHFM, christmas radio, russian songs, jazz, Costa Mix | ⬜ |
| G5 | Live `dry_run` proving the gate withholds: a `chfm`-shaped request must ask, not play | ⬜ |
| G6 | Hallucination probe — a station that does not exist must produce an honest miss | ⬜ |
| G7 | Owner approval before `find_radio` or any `play_radio.json` edit | ⬜ |
| G8 | Retire the four `chfm` aliases once normalisation is live; they are redundant and are the remaining hijack surface | ⬜ |

**Rollback:** restore the previous `~/mass-resolver/` from the backup in G3. The resolver change is
self-contained; no HA-side edit is involved until G7.
