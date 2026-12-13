# HomeBrain Backlog

> **Single source of truth for *future work* and the *parallel-agent operating model*.**
> `ONBOARDING.md` and `CHANGELOG.md` remain authoritative for **current running state** — this
> file points to them and never duplicates them. When an item ships, mark it Done here and record
> the operational detail in `CHANGELOG.md`.

**Last refined:** 2026-07-01. Taxonomy = 10 tracks (locked). Item schema = 14 fields (locked).

**Layout:** §2 is the **compact board** (navigation only). §5 is the **extended item index** — the
working backlog, every item with all 14 fields as explicit columns.

---

## 1. How to use this file

- Every backlog item lives in exactly one **track** (§3) and carries the full **14-field schema** (§4),
  shown explicitly in the **extended index** (§5).
- The **compact board** (§2) is for navigation; the **extended index** (§5) is the working detail.
- Work happens **one branch/worktree per track** (§8), off protected `main`.
- **At most one live-system gate is active at a time** — see the **gate register** (§10).
- Items marked `Done` link to `CHANGELOG.md` for the operational record.

---

## 2. Compact board (navigation)

### 🟢 Active
- `INF-01` Adopt parallel-agent operating model + maintain this `BACKLOG.md` *(INF)*

### 🔵 Ready / Next *(all read-only / design / decision; no live gate)*
- `RQ-06` Z-Wave coordinator adoption decision *(RQ)*
- `P0` PCL notes-only MVP — Ready, **not** Active *(P)*
- `NL-02` Prompt / `assistant-capabilities.md` lockstep discipline *(NL)*
- **`INF-13` preserve the unique data on the failing host media disk — priority P0, definition ready, execution not authorized** *(INF; independent of `INI-001`)*
- `INF-15` documentation debt: `ONBOARDING.md` + architecture docs trail the live state *(INF)*
- `INF-16` independent backup of personal data (photos, videos, documents); discovery concluded; Volume 1 → Volume 2 Hyper Backup **operational 2026-12-09** (daily 03:00, integrity check clean); Volume 2 → Volume 1 deferred *(INF)*

> **Pruned 2026-09-27.** Two entries here were stale and sent a reader at work that was already
> finished. **`MR-05`** shipped 2026-07-07 (`00c795b`) and is deployed — moved to Done below.
> **`RQ-03`** was decided 2026-07-06 (local-first; see `2026-07-06-rq-03-music-source-decision.md`)
> and its own detail row already said so. A queue is only useful if its entries are real, so they were
> removed rather than annotated in place.

### 🟡 Later
- `MR-Inc3` acquire (Lidarr, guarded — unblocked by RQ-03 2026-07-06) · `MR-Inc2B` · `MR-Inc4B` · `MR-04` · `MR-06` · `MR-07`
- `P1` reminders · `P2` decisions/referents · `P3` HA delivery · `P4` drafting/recall · `P5` receipts · `P6` multi-user · `P7` semantic memory
- `HA-02` plugs/switches · `HA-03` vacuum · `HA-04` cameras · `HA-05` routines · `HA-06` device health · `HA-08` garage door (Meross) · `HA-09` ecobee climate
- `SA-03` smoke/CO alerting · `SA-04` water/leak alerting · `SA-05` security/camera detection
- `DV-01` home status · `DV-02` needs-attention · `DV-03` dashboards · `DV-04` energy
- `NL-01` NL device control · `NL-03` gpt-4o eval
- `INF-03` soundbar · `INF-04` `/hassio` panel · `INF-06` Lidarr/Beets/Plex · `INF-07` backup target · `INF-08` UPS + NUT resilience
- `INI-001` modular home application platform — umbrella initiative, strategic direction only. **Jellyfin + Tailscale remote media delivered 2026-12-09**; Plex kept; the rest stays deferred until explicitly authorized *(INF; see INF section note)*
- `S1b`–`S4` satellite routing *(after S1a)* · `RQ-04` hardware volume buttons

### 🔴 Blocked
- `RQ-02` upstream MA lock issue — YTM reliability + approval
- `INF-05` HAOS upgrade / host modernization — backups + risk plan

### ✅ Done *(detail in `CHANGELOG.md`)*
- `MR-Inc0` foundation · `MR-Inc1` radio · `F1`/`F1-R` CommandResult + relay · `BUG-Speaker` reconnect fix · `MR-Inc4A` status · **`MR-Inc2A` News (deployed + exposed + validated)**
- `HA-01` device & entity inventory · `SA-01` smoke/CO design · `SA-02` water/leak design · `HA-07` device integration roadmap · `RQ-05` purchase-gap *(fulfilled by `HA-07`)* · `AU-01` audio-policy design · `S0` satellite inventory (reSpeaker Living Room)
- **`AU-02`+`AU-03` interaction duck/restore** (`InteractionCapability`, deployed + live-validated 2026-07-15)
- **`S1a`** satellite→ceiling duck/restore trigger (HA automation, installed + live-validated 2026-07-15)
- **`MR-05`** tidy verbose RadioBrowser station names — shipped 2026-07-07 (`00c795b`), deployed, `radiobrowser.tidy_name` + `radio._disp`, 13 + 35 tests green. **Presentation only:** tidying runs *after* matching and dedupe, which use the raw names, and the logs keep the raw name — so it cannot change which station is chosen.
- **`INF-14`** NAS redundancy + backup coverage — findings 2026-12-08: **no disk redundancy on either volume, no independent backup found**; backup gap registered as `INF-16`, capacity/redundancy left with `INI-001` (`2026-12-08-inf-14-nas-redundancy-backup-findings.md`)

### 🔬 Research / Purchasing
- `RQ-01` YTM reliability · `RQ-03` music-source decision *(also Ready)* · `INF-02` HA↔MA reconnect root-cause · `MR-06` semantic match

---

## 3. Track definitions

Each track = one branch/worktree prefix `homebrain/<track-code>-<slug>`. Established labels
(`Inc N`, `P#`, `S#`) are preserved inside their tracks.

| Code | Track | Owner component | Scope |
|---|---|---|---|
| **MR** | Media / Resolver | resolver | Media execution + media TTS: music, radio, news, status, transport, volume, acquire. Keeps `Inc 2A/2B/3/4A/4B`. |
| **P** | PCL / `homebrain-companion` | PCL | Notes, reminders, decisions, household memory, drafts, family logistics, receipts, personal context. Keeps `P0–P7`. |
| **HA** | Home Assistant Devices | HA / device | Devices, entities, rooms/areas, integrations, sensors, device health. |
| **NL** | Natural-Language Control Surface | resolver + HA | Thin routing layer + prompt/tool-description discipline over deterministic caps. |
| **SA** | Safety / Alerts | HA / device + PCL escalation | Smoke/CO, water/leak, security. **Stricter gates** (§4, §8). |
| **DV** | Dashboards / Value Features | HA + PCL read models | Household status read-models, dashboards, energy. |
| **S** | Satellites / Room Routing | HA + PCL | Satellite endpoints + `InteractionContext`/`ResponseRoutingPolicy`. Design/inventory-first. Keeps `S0–S4`. |
| **AU** | Interaction Audio Policy | resolver + HA | Pause/duck/resume during conversation; resume-restore. **AU / Track S boundary — not PCL P0 mechanics.** |
| **INF** | Infrastructure / Operating Model | process / host | Operating model, host/VM, MA/HA reconnect, deploy/backup, upstream issues. |
| **RQ** | Backlog / Research / Purchasing | research / device-purchase | Decisions, research spikes, hardware buy-lists. |

---

## 4. Item schema (14 fields)

Every item in the extended index (§5) carries all 14 fields as explicit columns:

`id` · `title` · `track` · `status` · `type` · `priority` · `owner` · `dependency` ·
`risk/blast-radius` · `likely-files` · `live-gates` · `rollback` · `next-action` · `source-ref`

- **status:** `active` | `ready` | `later` | `blocked` | `done` | `research`
- **type:** `design` | `repo-code` | `HA-live` | `host-live` | `device-purchase` | `research` | `documentation`
- **priority:** `P0` | `P1` | `P2` | `later`
- **owner:** `resolver` | `PCL` | `HA` | `device` | `process`

**Default-fill conventions** (so cells stay terse; a cell may override):
- **rollback** — repo-code → `git revert` on branch; resolver-live → restore `~/mass-resolver/.bak/<ts>/`
  + approval-gated restart; HA-script → delete script + reload (per-script `*.pre<X>.json` backup);
  exposure → un-expose via `homeassistant/expose_entity`; design/research → n/a.
- **likely-files** — MR repo-code → `mass-resolver/<module>.py` + `tests/test_<module>.py` + design/plan doc;
  HA-live → none + `CHANGELOG.md`; PCL → new `homebrain-companion` repo; design/research → a new doc.
- **risk/blast-radius** — read-only/design/research = none; repo-code = branch-isolated; resolver-live =
  media path (single gate); HA-live/exposure = shared conversation surface; **SA-live = life-safety/property (strictest)**.

---

## 5. Extended item index (working backlog — full 14-field schema)

> All 14 fields are explicit columns. Wide tables scroll horizontally.

### MR — Media / Resolver
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `MR-Inc2A` | News headlines | MR | done | repo-code→HA-live | — | resolver | — | shipped (media path) | `news.py`,`newsfeed.py`,`news.json`,tests | (closed) | restore `.inc2-bak/` + un-expose `script.news` | CHANGELOG 2026-06-29 |
| `MR-Inc2B` | News-station playback | MR | later | repo-code | P2 | resolver | MR-Inc2A | branch-isolated | `radio.py`/`news.py`+tests | none (build); exposure if surfaced | `git revert` | inc2a design |
| `MR-Inc3` | Acquire via Lidarr (guarded) | MR | later | repo-code→HA-live | P1 | resolver | RQ-03 ✅ (decided 2026-07-06) | guarded write to Lidarr | `acquire.py`+tests; `.lidarr` secret | host deploy + exposure | restore `.bak/` + un-expose | design `acquire` = guarded Lidarr add+search across both routes (Usenet + Soulseek); see 2026-07-06-rq-03 §7 | tooling §7 |
| `MR-Inc4B` | Sleep timer + shuffle/repeat + queue | MR | later | repo-code→HA-live | P2 | resolver | MR-Inc4A | media path | `status.py`/`core.py`+tests | exposure | restore `.bak/` + un-expose | inc4a design |
| `MR-04` | Status aspect enum / per-aspect text | MR | later | repo-code | P2 | resolver | MR-Inc4A | branch-isolated | `status.py`+tests | exposure | `git revert` | inc4a design |
| `MR-05` | Tidy verbose RadioBrowser names | MR | **done** | repo-code | P2 | resolver | — | branch-isolated (cosmetic) | `radiobrowser.py` (`tidy_name`) + `radio.py` (`_disp`) + tests | none | `git revert` | **DONE 2026-07-07 — `00c795b`, deployed (host checksums match `main`), 13 + 35 tests green.** Strips repeated trailing quality tokens (`"Hit FM (UKraine) - 128kb/s"` → `"Hit FM (UKraine)"`), never blanks a name (`"128kbps"` stays), and leaves hand-named favourites alone. Presentation-only by construction. Row was still marked `ready` until 2026-09-27. | tooling §10 |
| `MR-06` | Semantic / translation match hints | MR | research | repo-code | later | resolver | — | none (spike) | `match.py`+tests | none | `git revert` | tooling §10 |
| `MR-08` | Play curated playlists by voice (aliases; shuffle → MR-08b) | MR | done ✅ 2026-09-28 | repo-code→host-live | P1 | resolver | — | resolver deploy (single live gate) | `music.py`,`maconn.py`,`favorites.py`,`core.py`,`resolver.py`+tests; `config.json` `playlist_aliases` | host deploy (no HA/exposure change) | restore `.bak/<ts>/` + restart | 2026-09-27-mr-08-playlist-voice-design.md |
| `MR-08b` | Playlist shuffle via explicit `shuffle` field | MR | later | repo-code→HA-live | P2 | resolver + HA script | MR-08 | HA script/tool change (gated) + resolver deploy | `music.py`+tests; `script.play_music` field | HA script + exposure | restore script backup + `.bak/` | MR-08 design §7 |
| `MR-08c` | Playlist/album queues survive replies and resume, local-only (reply clip inserted, resume by queue id + seek, clip deleted; kill switch `say_queue_resume`) | MR | done ✅ 2026-09-29 | repo-code→host-live | P2 | resolver | MR-08 | resolver deploy | `interaction.py`,`maconn.py`,`config.py`+tests | host deploy | `say_queue_resume=false` + restart, or restore `.bak/<ts>` | 2026-09-28-mr-08c-queue-resume-design.md |
| `MR-08d` | Conversation agent knows playlist names/aliases, so it normalises STT variants ("Costa Mix") itself | MR | later | HA-live | P2 | HA prompt/tool description | MR-08 | HA prompt/script change (gated) | `assistant-capabilities.md` prompt; `script.play_music` description | HA prompt | restore prompt/script backup | CHANGELOG 2026-09-28 |
| `MR-08e` | Log the query (and chosen types) on a music miss | MR | done ✅ 2026-09-29 (with MR-08c) | repo-code→host-live | P3 | resolver | — | resolver deploy | `music.py`+tests | host deploy | restore `.bak/` | MR-08c design §9 |
| `MR-08f` | Short volume commands misheard over music ("volume up" → "Hold him up."); investigate mic/STT during playback | MR | later | read-only first | P2 | satellite + STT | — | investigation | — | none | — | CHANGELOG 2026-09-28 |
| `MR-08g` | A radio lookup that finds nothing tries the playlist aliases before giving up (the agent sent "Costa Mix"/"Costa Nix" to `play_radio`) | MR | later | repo-code→host-live | P2 | resolver | MR-08 | resolver deploy | `radio`/`music.py`+tests | host deploy | restore `.bak/` | CHANGELOG 2026-09-29 |
| `MR-08h` | After a "Paused." reply MA restarts the music ~1 s later; the resolver re-pauses after ~2 s (audible). Tighten or avoid (e.g. skip the spoken "Paused." or pause on MA's restart signature) | MR | later | repo-code→host-live | P3 | resolver | MR-08c | resolver deploy | `interaction.py`+tests | host deploy | restore `.bak/` | MR-08c design §3.3, §4.8 |
| `MR-09` | Natural-language station lookup: deterministic query repair + multi-dimension fan-out + a confidence gate that asks instead of guessing; `find_radio` tool so the agent can search before it acts — replaces the per-station alias table | MR | **resolver deployed 2026-12-13**; `find_radio` still open | repo-code→**deployed**→HA-live (gated) | P2 | resolver + HA script | — | `find_radio` needs owner approval | `spoken.py`, `ranking.py`, `radio.py`+tests (PR #78) | HA exposure (not yet) | restore `~/mass-resolver/.bak/20261213T010619Z/` | 2026-12-12-mr-09-llm-station-matching-design.md; deploy recorded in CHANGELOG 2026-12-13; withdraws the original `station_alternates` lever per 2026-08-03 ADR; related MR-08d, MR-08g, MR-06, MR-10 |
| `MR-10` | Naming a station exactly asks for confirmation while a mangled form plays — let an unambiguous **word-boundary** match earn a play, without re-admitting compaction-only matches | MR | next | repo-code→deploy | P3 | resolver | MR-09 deployed | resolver deploy only; no HA change. ⚠️ loosens the gate, which produced six wrong-station defects in MR-09 — needs independent review before merge | `ranking.py` (`is_confident`), `radio.py` (`_matched_as_words` reuse) +tests | — | restore `~/mass-resolver/.bak/<ts>/` and restart | Live `dry_run` 2026-12-13: `Star 95.9` → ASK, `C H F M` → PLAY. Cause: a plain RadioBrowser hit earns a play only on an anchored match (rank 0/1); `Star 95.9` sits mid-name in `CHFM-FM "Star 95.9" Calgary, AB` (rank 2). See CHANGELOG 2026-12-13 |
| `MR-07` | Provider/metadata/Plex cleanup | MR | later | host-live | P2 | resolver | — | host data edit | none (host/MA) | host change | restore prior MA config | local-music; tooling §10 |

### P — PCL / homebrain-companion
> **Phase renumber (this backlog):** `P0`=notes-only · `P1`=reminders · `P2`=decisions/referents. More
> granular than the design doc's combined P0 MVP (`personal-assistant-layer-brainstorm.md` C§6) and aligned
> with the PCL critique branch's notes-only narrowing. **Reconcile the design doc when the P-track activates.**
> Both P0 entry gates met (F1-R music stable ✅, Speaker reconnect ✅). P0 is Ready, deliberately **not** Active.

| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `P0` | Notes-only MVP (create/recall/forget + audit, SQLite) | P | ready | repo-code | P1 | PCL | gates met | new isolated service (no media risk) | new `homebrain-companion` repo | none (build); exposure later | delete container/repo; nothing live touched | PCL §14, C§6 |
| `P1` | Durable reminders (record + confirmed `due_at`) | P | later | repo-code | P2 | PCL | P0 | branch-isolated | `homebrain-companion` repo | none | `git revert` | PCL §9 |
| `P2` | Light decisions + short-term referents | P | later | repo-code | later | PCL | P0 | branch-isolated | `homebrain-companion` repo | none | `git revert` | PCL §8/§10 |
| `P3` | HA delivery wiring (reminder firing, privacy-gated) | P | later | HA-live | later | PCL | P1 | shared conversation surface | HA script + repo | new tool + exposure | delete script + un-expose | PCL §15 (was design-P1) |
| `P4` | Drafting (human sends) + richer recall | P | later | repo-code | later | PCL | P1 | branch-isolated | `homebrain-companion` repo | none | `git revert` | PCL §15 (was design-P2) |
| `P5` | Receipts: meta → images → OCR | P | later | repo-code | later | PCL | P4 + privacy review | high-sensitivity (financial PII) | `homebrain-companion` repo + blob dir | none | `git revert` + purge blobs | PCL §15 (was design-P3/4) |
| `P6` | Multi-user / family | P | later | repo-code | later | PCL | privacy review | security boundary (cross-user leak) | `homebrain-companion` repo | none | `git revert` | PCL §15 (was design-P5) |
| `P7` | Semantic / smart memory (opt-in) | P | later | repo-code | later | PCL | evidence of need | trust/privacy (silent memory) | `homebrain-companion` repo | none | `git revert` | PCL §15 (was design-P6) |

### HA — Home Assistant Devices
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `HA-01` | **Device & entity inventory** | HA | done | documentation/research | P1 | HA | — | none (read-only) | new inventory doc | none (read-only HA queries) | n/a | done | ha-device-inventory.md |
| `HA-02` | Smart plugs / switches control | HA | later | repo-code→HA-live | P2 | device | HA-07 + NL-01 · Kasa HS220 dimmer (`light`, no energy) | shared conversation surface | resolver/HA cap + script | exposure | delete script + un-expose | new |
| `HA-03` | Vacuum control | HA | later | repo-code→HA-live | later | device | HA-07 · iRobot Roomba Combo (`roomba` local push, no maps) | shared conversation surface | resolver/HA cap + script | exposure | delete script + un-expose | new |
| `HA-04` | Cameras (view / snapshot) | HA | later | design→HA-live | later | device | HA-07; privacy · Reolink (local path) | privacy-sensitive surface | design doc → HA script | exposure (strict) | delete script + un-expose | new |
| `HA-05` | Routines / automations exposure | HA | later | design | later | HA | HA-01 | HA-config surface | design doc | HA change | revert HA change | new |
| `HA-06` | Device health / battery / offline read-model | HA | later | design→repo-code | P2 | HA | HA-01 ✅ | none (read-only model) | design doc → cap | read-only | `git revert` | **design DELIVERED 2026-07-06**; impl = resolver health read fn (fresh HA read, like status); supplies DV-02; SA keeps its own strict path | 2026-07-06-ha-06 |
| `HA-07` | Existing device integration architecture | HA | done | documentation/research | P1 | HA | HA-01, SA-01/02 | none (research) | device-integration roadmap doc | none | n/a | done | device-integration-architecture-roadmap.md |
| `HA-08` | Garage door (Meross MSG100) — access-sensitive | HA | later | design→HA-live | later | device | HA-07 | access/security-sensitive surface | design doc → HA script | exposure (strict) | delete script + un-expose | design local HomeKit-Controller `cover` path (strict, state-checked/confirmation-gated). **Checkpoint 2026-12-08** (`2026-12-08-ha-08-checkpoint.md`): stage 1 and the operator's door notifications are live, nothing half-applied, nothing exposed; the door entity has been `unavailable` since 2026-11-30 because the Meross is not on the LAN (§6, corrective steps proposed, not taken); safe to suspend. Transfer of the gate to `INF-13` accepted in principle, deferred until A2/A3, A5 review, equipment and a window; `HA-08` keeps the gate | device-integration-architecture-roadmap.md |
| `HA-09` | ecobee climate entity — cloud-dependent | HA | later | design→HA-live | later | device | HA-07 | cloud dependency | design doc → HA config | exposure | revert HA config | add `climate` via cloud `ecobee` (HA-01 saw ecobee only as MA `media_player`, no `climate`) | device-integration-architecture-roadmap.md |

### NL — Natural-Language Control Surface
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `NL-01` | NL device control = thin routing over deterministic caps | NL | later | design | P2 | resolver/HA | HA-01 | shared conversation surface | design doc | exposure | revert prompt/exposure | new |
| `NL-02` | Prompt / `assistant-capabilities.md` lockstep discipline | NL | ready | documentation | P2 | process | — | exposure-adjacent (truthfulness) | `assistant-capabilities.md` (locked, §9) | exposure-adjacent | revert doc/prompt | assistant-capabilities |
| `NL-03` | gpt-4o model evaluation (gated) | NL | later | research | later | resolver | persistent tool-selection declines | one-field model change | none | model flag | revert model field | tooling §10 |

### SA — Safety / Alerts *(stricter gates — §8)*
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `SA-01` | **Smoke/CO** inventory + escalation design (life-safety) | SA | done | research/design | P1 | HA/device | HA-01 | none (design) | new design doc | none | n/a | done | 2026-06-30-sa-01-02-safety-alerts-design.md |
| `SA-02` | **Water/leak** inventory + escalation design (property) | SA | done | research/design | P1 | HA/device | HA-01 | none (design) | new design doc | none | n/a | done | 2026-06-30-sa-01-02-safety-alerts-design.md |
| `SA-03` | Smoke/CO alerting + escalation (impl) | SA | later | design→HA-live | later | HA/device | SA-01 + HA-07 + Z-Wave coordinator (RQ-06, ZWA-2 on order) | **life-safety (strictest)** | HA automations/scripts | **exposure (strictest)** | **disable switch + one-step disable/rollback (mandatory)** | plan ready (`plans/2026-07-06-sa-03-smoke-co-alerting-plan.md`); await coordinator → enable (Path A), pair ZEN55, build per SA-01 §3, pass §3.9 gate. Confirm Q3 (ZEN55 wired) + critical-push | 2026-06-30-sa-01-02-safety-alerts-design.md · plans/2026-07-06-sa-03 |
| `SA-04` | Water/leak alerting + escalation (impl) | SA | later | design→HA-live | later | HA/device | SA-02 + HA-07 + leak-sensor ownership/purchase + likely Z-Wave coordinator | **property (strict)** | HA automations/scripts | **exposure (strict)** | **disable switch + one-step disable/rollback (mandatory)** | new |
| `SA-05` | Security alerts / camera person-detection | SA | later | design | later | HA/device | HA-04, SA-01/02 | privacy + safety | design doc | exposure (strict) | revert exposure | new |

> **SA gate (all SA-live items):** disable switch + tested false-pos/false-neg validation + confirmation
> flow + documented one-step disable/rollback **before** exposure. **Smoke/CO = life-safety (strictest);
> water/leak = property (strict).**

### DV — Dashboards / Value Features
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `DV-01` | "What's on / running / open?" home status | DV | later | design→repo-code | P2 | HA | HA-01 ✅ | none (read-only) | design doc → resolver read cap | read-only (exposure gated) | n/a | **design DELIVERED 2026-07-06**; impl = resolver read capability (reuse `media_status`, F1-R hard return), gated exposure | 2026-07-06-dv-01-02 |
| `DV-02` | "What needs attention?" household status | DV | later | design→repo-code | P2 | HA | HA-01 ✅, HA-06 | none (read-only) | design doc → resolver read cap | read-only (exposure gated) | n/a | **design DELIVERED 2026-07-06**; impl consumes HA-06 + (future) SA supervision; ranked, honest-reporting | 2026-07-06-dv-01-02 |
| `DV-03` | Dashboards (household view) | DV | later | HA-live | later | HA | HA-01 | HA-config surface | HA Lovelace config | HA change | revert dashboard | new |
| `DV-04` | Energy monitoring | DV | later | design | later | HA | metering hardware (HS220 has no energy monitoring) | none (read-only) | design doc | read-only | n/a | research | new |

### S — Satellites / Room Routing *(design/inventory-first; build only when approved + installed)*
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `S0` | Inventory satellites (entities/rooms/pipelines/TTS-reach/identity) | S | done | research | P2 | HA | hardware installed ✅ (reSpeaker Living Room, 2026-07-14) | none (read-only) | `s0-satellite-inventory.md` | read-only | n/a | **DELIVERED 2026-07-14** (`s0-satellite-inventory.md`): 1 satellite, `Living Room Voice` pipeline (Whisper+Piper), local TTS ✅; **gaps → S1**: area unassigned + no satellite→ceiling route | PCL §6A.8 · CHANGELOG 2026-07-14 · s0-satellite-inventory |
| `S1a` | Satellite→ceiling interaction duck/restore **trigger** (HA automation → resolver `interaction` intent) | S | done | HA-live | P2 | HA | S0 ✅ · AU-02/AU-03 ✅ | one HA automation | HA automation | HA-live (claimed+released 2026-07-15) | disable/delete automation | **DONE 2026-07-15** — `automation.s1a_satellite_ceiling_duck_restore` installed + live-validated (duck 0.32→0.15 on wake, coalesced re-ducks, restore→0.32, silent). See `CHANGELOG.md` 2026-07-15 · `plans/2026-07-15-s1a-satellite-ceiling-trigger.md` | 2026-07-14-s1a design |
| `S1b`–`S4` | reply-on-ceiling relay (`S1b`) → `ResponseRoutingPolicy` → privacy gating → household announce/targeting | S | blocked | design→repo-code | later | PCL/HA | S1a ✅ | privacy + delivery surface | design docs → `homebrain-companion` repo + HA | per-phase | `git revert` / revert HA delivery | **S1b-1′ deployed 2026-07-16, Spike-2 NOT passed** — `music_assistant.play_announcement` is silent on the ceiling (Universal→Squeezelite); plain `play_media` audible. **Reply-on-ceiling blocked** on an audible-announce fix (root-cause announce path/entity: Universal vs Squeezelite; or rework `say` to plain play+replay). **Hold S1b-2.** See `CHANGELOG.md` 2026-07-16 · `plans/2026-07-15-s1b-1p-say-announcement.md` | PCL §6A, C§7 · 2026-07-14-s1a §2 ⭐ **Reconciled 2026-09-27 — original wording left intact above, it is an accurate record of what was known on 2026-07-16.** The "audible announce blocked" status was superseded twice: first by resolver `say_text` (text → HA `tts_get_url` → `play_media`) on 2026-09-05, which is the proven audible route and is in daily use; then by **AN-01**, which built a full `announce` mode (chime + message, microphone muted for the duration, volume raised and restored, turn lock, dead-man). **AN-01 is NOT done:** it is deployed and deliberately **disabled** — roughly 1 announcement in 15 produces silence because its TTS url is not fetchable, a fault outside the resolver. `automation.voice_ceiling_announce` is the kill switch and is off. See `2026-09-08-an-01-post-g3-clip-completion-correction.md` (read its later sections; the earlier ones are retracted) and `upstream-issue-draft-tts-flac-404.md`. |

### AU — Interaction Audio Policy *(AU / Track S boundary — not PCL P0 mechanics)*
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `AU-01` | Audio policy design (media-zone ducking) | AU | done | design | P1 | resolver/HA | HA-07 ✅; S0 (multi-room only) | none (design) | design doc | none | n/a | **DELIVERED 2026-07-06** — single-zone pause/duck/ignore policy + restore semantics; feeds AU-02/AU-03; multi-room waits on S0. See `2026-07-06-au-01-interaction-audio-policy-design.md` | 2026-07-06-au-01 |
| `AU-02` | Explicit "resume music" restore behavior | AU | done | design→repo-code | P2 | resolver/HA | AU-01 ✅ | media path | `interaction.py`/`core.py`/`config.py`+tests | resolver + HA | restore `.bak/` | **DONE 2026-07-15** — shipped with AU-03 as one `InteractionCapability`; deployed + live-validated (duck 0.43→0.15, restore→0.43). See `CHANGELOG.md` 2026-07-15 · `plans/2026-07-14-au-02-03-interaction-duck-restore-plan.md` | 2026-07-06-au-01 §6 |
| `AU-03` | Ducking implementation | AU | done | repo-code→HA-live | later | resolver/HA | AU-01 ✅ / AU-02 | media path + HA | resolver modules + HA | host + HA | restore `.bak/` + revert HA | **DONE 2026-07-15** — merged with AU-02: verified fresh-REST duck/restore, 120s dead-man, silent intent; deployed + live-validated. See `CHANGELOG.md` 2026-07-15 | 2026-07-06-au-01 §3–§5 |

### INF — Infrastructure / Operating Model
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `INF-01` | Operating model + maintain `BACKLOG.md` | INF | active | documentation | P0 | process | — | none | `BACKLOG.md` | none | `git revert` | adopt §8/§9; keep board current | this doc |
| `INF-02` | HA↔MA reconnect root-cause | INF | research | research | P2 | process | — | none (read-only) | research notes | read-only | n/a | upstream/source dig | audio-arch §13 |
| `INF-03` | Samsung soundbar AirPlay-2 / Sendspin | INF | later | host-live | later | process | hardware | host/MA config | none (host/MA) | host change | revert MA player config | ceiling-zone §10 |
| `INF-04` | Supervisor `/hassio` panel | INF | later | HA-live | later | process | — | HA surface | none (HA) | HA change | revert HA change | audio-arch §13 |
| `INF-05` | HAOS upgrade / host modernization | INF | blocked | host-live | later | process | backups | **high (VM/host)** | none (host/VM) | host change (high risk) | restore VM snapshot/backup | haos-vm §12 |
| `INF-06` | Lidarr auto-sync · Beets · Plex Music add | INF | later | host-live | P2 | process | — | host data/services | none (host) | host change | revert host config | local-music §7 |
| `INF-07` | Companion backup target (local-only) | INF | later | process | P2 | process | P0 | none (local-only) | backup script/config | none | revert config | PCL Q5 |
| `INF-08` | UPS + NUT resilience (host + router/network + future coordinator) | INF | later | design→host-live | later | process | device roadmap; UPS ownership unknown | none (design) | design doc → NUT config | none (host-live at impl) | revert doc/config | confirm UPS ownership + design NUT approach | device-integration-architecture-roadmap.md |
| `INF-13` | Preserve the unique data on the failing host media disk `sda` (whole-disk image first, no writes to the original; reported, to verify: about 480 photos / about 6 GB + a 77 GB personal video library) | INF | ready | design→host-live | P0 | process | **none**: does not wait for `INI-001`, `INF-14` or the platform direction | **personal data at risk**; execution = host-live or physical (host outage if the disk is removed) | definition doc; execution plan under `plans/` (later) | none now; execution needs owner approval + a gate decision (`HA-08` holds the gate; preferred: temporary transfer, definition §7.1) | n/a now (nothing executed); original disk is never written | **A1 approved 2026-12-07** (not execution authorization); protective rule in effect. A4: option A (temporary gate transfer from `HA-08`) accepted in principle 2026-12-08; formal A4 and the transfer deferred until A2/A3 are resolved, A5 is reviewed, equipment is in hand and a window is set (`HA-08` keeps the gate). Next: owner decides A2/A3 (recommendation: `2026-12-07-inf-13-a2-a3-recommendation.md`), then the A5 execution plan (draft under `plans/`). `INF-14` (2026-12-08): copy 2 of the recovered files → NAS Volume 2, conditional; no NAS volume can hold the image. Execution planning is prioritized independently of `INI-001`. Owner 2026-12-08: before purchases or execution approval, check whether healthy storage already holds the reported files (`INF-16` discovery D6, which is V5 moved earlier); whether a whole-disk image is still needed, and its destination size, are reassessed then. **Result 2026-12-08:** of the 13,429 Plex-recorded failing-disk files, all 10 "Other Videos" (86.7 GB) have strong probable copies on the NAS, and 12,915 of 13,399 photos have an exact-size match (1,030 of 1,088 hash-checked match, 94.7 %); **484 photos (6.16 GB, 126 of them RAW) and library 10 (20 files, 76.8 GB) have no match: potentially missing, not confirmed missing**; **recovery deferred by the owner 2026-12-09** (protective rule unchanged; no purchase) (a 4 TB drive is a candidate only if recovery or backup capacity justifies it); about 1.5 TB was never indexed (`2026-12-08-inf-16-personal-data-discovery-approach.md` §3). Safeguards unchanged unless the owner approves a written recommendation. **No disk access until then** | 2026-12-07-inf-13-media-disk-data-preservation.md |
| `INF-14` | Verify NAS storage redundancy + independent backup coverage (read-only discovery: RAID/SHR per volume, disk health, free capacity; what is backed up, where, and whether any copy leaves the NAS: personal shares, *arr/Plex/Container Manager state, off-host HA backups; **metadata only**: share names, sizes, backup tasks, RAID state, no file listings or content) | INF | done ✅ 2026-12-08 | research | P1 | process | owner approval for read-only NAS (DSM) inspection | none (read-only; findings only, any remediation becomes its own item) | findings doc | none (read-only) | n/a | **DONE 2026-12-08** (owner-assisted DSM inspection, option A): both volumes are single-disk JBOD without redundancy, no backup package or working backup task, no manual backups; Volume 1 397.7 GB free (DSM space warning), Volume 2 246.7 GB free. Volume 2 is the conditional copy-2 candidate for `INF-13`; neither volume holds the full image. Recorded as significant risks. Reconciled 2026-12-08: the backup gap had no existing item and is registered as `INF-16`; capacity and redundancy stay under `INI-001` §5.1 (storage layer), no new item. See `2026-12-08-inf-14-nas-redundancy-backup-findings.md`. Carved out of `INI-001` §10.1/§10.6 so it can run before `INI-001` discovery; informs `INF-13` destinations, `INF-05` "backups" blocker and `INF-07`, without taking over their scope. Free capacity is measured here for the record; `INF-13` does its own capacity check so it does not wait | INI-001 §0 C7, §4.3, §8 |
| `INF-15` | Documentation debt: repo docs trail the live state (`homebrain-architecture.md` §3 and `music-assistant-audio-architecture.md`: `sda` mounted; `ONBOARDING.md` §1 and `homebrain-architecture.md` §5: host Plex as the media server; `local-music-architecture.md` §1–§6: host-local music library; host SSD free space) | INF | ready | documentation | P2 | process | `ONBOARDING.md` lock (§9): current-state edits only post-merge; facts come from 2026-09/10 probes | doc-only; risk is future work trusting stale state | the docs listed in the title | none (no live re-check for docs alone; findings come from authorized infrastructure work) | `git revert` | **Owner 2026-12-07:** write probe findings as **last-observed state, with their dates**, and reconcile progressively as related infrastructure work touches each area. No live inventory solely to update docs. In scope as well: reconcile `INF-09` (exporter, no row here; see note); fix `INF-05`'s source ref (cites a nonexistent "haos-vm §12"); the INF rows with 13 of 14 cells (`INF-03`–`INF-07` lack a next-action cell); `INF-07`'s type cell `process` is not a §4 type. Reconciling `INF-06`'s stale host framing (INI-001 D4) stays an owner decision | INI-001 §4.3 |
| `INF-16` | Independent, automated, versioned backup of the irreplaceable data, with at least one copy outside the NAS enclosure. **T1 (protect):** personal/family photos, videos, documents, about 600 GB by owner estimate, unmeasured, spread over both NAS volumes. **T2 (evaluate separately):** HA config/backups, custom app and *arr configuration, other hard-to-rebuild app state. **Excluded:** replaceable movies, TV, music, caches; full NAS replication is not required (owner 2026-12-08) | INF | active | research→design→NAS-live | P1 (proposed) | process | phase 1 read-only discovery; NAS read access (owner) | **personal data at risk until done**; discovery is read-only; setup later = a NAS backup package | discovery doc; later a backup design | none (not the HA live gate); AP1 done; NAS read access needed; setup needs separate approval | discovery: nothing to undo; setup: remove the job/package, sources only read | **Discovery concluded 2026-12-09** (`2026-12-08-inf-16-personal-data-discovery-approach.md`); temporary credentials file removed from the Dell, owner disables `inf16-ro`. **Approved 2026-12-09:** Hyper Backup install and the Volume 1 → Volume 2 task (`Books`, `Vio Data`, `costeadata`; doc §7), validated by a test restore and an integrity check; rollback pauses the task and keeps valid backup data. **Operational 2026-12-09 (owner report):** task *Volume 1 - Personal Data* → `backup-v1/v1-personal.hbk`; source 51.7 GB, 54,081 files; daily at 03:00; Smart Recycle, 30 versions; integrity check weekly, Sunday 05:00. The initial full backup and a scheduled incremental both succeeded. The first integrity check (2026-12-09) covered 48.9 GB in 28 min with no errors. The manual test restore was deferred by the owner. **Only Volume 2 → Volume 1 stays deferred**: it waits for about 550 GB reclaimed on Volume 1, and storage reclamation is itself deferred. Snapshots optional. No purchases. Also serves `INF-13` V5. T2 overlaps `INF-05` (backups blocker), `INF-07` and the `INF-09` HA-backup prerequisite; their scope is unchanged. No file is moved, renamed, deduplicated or deleted | 2026-12-08-inf-14-nas-redundancy-backup-findings.md §6; 2026-12-08-inf-16-personal-data-discovery-approach.md |
| `INI-001` | Modular self-hosted home application platform (umbrella initiative: storage/compute separation, remote access, runtime, recovery) | INF | later | research | later | process | **explicit owner authorization to start discovery** (deferred 2026-12-07); feeds `INF-05`; overlaps `INF-06`/`INF-07`/`INF-08`, `MR-07`; constrained by `MR-Inc3`, `RQ-03`, `RQ-06` and the physical constraints K1–K2 (initiative §6.1) | none (documentation + read-only discovery); implementation splits into its own gated items | initiative doc; later discovery/ADR docs | none (holds no gate; any SSH for discovery needs separate approval) | `git revert` | **Remote media delivered 2026-12-09 (owner-validated):** Jellyfin, the native SynoCommunity package on the DS224+, plus Tailscale on the NAS. The tailnet policy allows only TCP 8096 to the NAS, and remote playback works on an Android phone. DSM and Plex are not reachable over Tailscale. No hardware or subscription (CHANGELOG 2026-12-09). Plex stays until Jellyfin has proven itself in household use. **Completed 2026-12-09:** nightly throttled metadata scan 00:00–02:30; non-admin `family` account; VAAPI hardware transcoding enabled after a successful trial. TV Shows folder added 2026-12-09; both libraries fill in through the nightly scan. Still in operational validation: both libraries populated and normal playback satisfactory before Plex retirement is considered. Deferred: Volume 2 → Volume 1 backup, storage reclamation, failing-disk recovery (`INF-13`), Dell modernization. Rest of the initiative: none until the owner authorizes discovery. Strategic direction only, not an approved migration or implementation plan (owner decisions 2026-12-07, initiative §15) | 2026-12-06-ini-001-modular-home-platform-initiative.md |

> **`INI-###` = initiative, not a work item.** An initiative is a cross-track umbrella that records a
> target, its evidence and the decisions still owed; it does not get implemented itself. Its work is
> split into ordinary items in the track that owns each part (`INF`, `MR`, `HA` …), each claiming the
> live gate (§10) on its own. It sits in `INF` because its core scope (host/VM, deploy/backup) is that track's;
> storage placement has no closer track. It is **not** listed under 🔬 Research / Purchasing: that board section holds items
> whose research is under way (status `research`), INI-001's discovery has not started (status
> `later`), and purchasing is an explicit non-goal until discovery ends. **Classification and `later`
> status confirmed by the owner 2026-12-07.**
>
> **`INF-13`–`INF-15` were split out of the INI-001 review on 2026-12-07** so that urgent data
> protection and documentation fixes do not wait for platform discovery. None of them changes the
> scope or governance of `INF-05`, `INF-06`, `INF-07`, `MR-07` or the HA/SA items; they cross-reference
> them and add one protective constraint, **in effect since `INF-13` A1 was approved on 2026-12-07**: no item other than `INF-13` may
> use, wipe or repurpose `sda` before `INF-13` is done or closed by the owner (definition §8.1). **Priorities `INF-13` P0, `INF-14` P1 and `INF-15` P2 confirmed by the owner 2026-12-07.**
>
> **ID note.** `INF-09` and `INF-10`–`INF-12` are taken. **`INF-09` is skipped on purpose:** it is already used by the HA managed-state exporter
> (`plans/2026-09-06-inf-09-ha-managed-state-exporter-plan.md`, `runbooks/ha-managed-state-export.md`,
> `CHANGELOG.md` 2026-09-06/07), which never got a row in this table. **`INF-10`–`INF-12` are claimed
> on unmerged HA-08 branches:** `INF-10` (persist IPv4 multicast into the HA VM) and `INF-11` (MA
> self-heal after an HA core restart) on `homebrain/ha-08-meross-pairing`; `INF-12` (exporter `helpers`
> collection) in the plan on `homebrain/ha-08-garage-design`. Those rows arrive when that work merges.

### RQ — Backlog / Research / Purchasing
| ID | Title | Track | Status | Type | Pri | Owner | Dependency | Risk / blast radius | Likely files | Live gates | Rollback | Next action | Source ref |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `RQ-01` | YTM playback reliability / shelved guard | RQ | research | research | later | resolver | upstream fix | none | research notes | none | n/a | revisit only if YTM restored | research-playback-lock |
| `RQ-02` | File upstream MA lock issue | RQ | blocked | research | later | process | YTM reliability + approval | none (external) | `upstream-issue-draft.md` | none | retract issue if needed | upstream-issue-draft |
| `RQ-03` | **Music-source decision** (local/Tidal/Qobuz/Soulseek/YTM) | RQ | research | research | P2 | resolver | — | none (decision) | decision record | none | n/a | **DECIDED 2026-07-06: local-first** — add Soulseek (Soularr+slskd) alongside Lidarr+Usenet; defer streaming (Deezer/Tidal if ever, not Qobuz); keep YTM shelved. **Unblocks MR-Inc3.** See `2026-07-06-rq-03-music-source-decision.md` | tooling §10 · 2026-07-06-rq-03 |
| `RQ-04` | Hardware volume buttons → ceiling (Tasker) | RQ | later | research→repo-code | later | device | resolver HTTP (exists) | phone-side only | Tasker profile + resolver HTTP | phone-side | remove Tasker profile | tooling §11 |
| `RQ-05` | Device purchasing list | RQ | done | device-purchase | P2 | device | HA-01, SA-01/02 | none (procurement) | buy-list doc | none | n/a | done — purchase-gap analysis now lives in the `HA-07` roadmap (§11; gaps derived after existing-device mapping) | device-integration-architecture-roadmap.md |
| `RQ-06` | Z-Wave coordinator adoption decision | RQ | ready | research→device-purchase | P2 | device/process | — | none (decision) | decision record | none | n/a | **DECIDED 2026-07-06: HA Connect ZWA-2** (single worldwide SKU, 908.42 MHz auto-set; see `2026-07-01-rq-06-z-wave-coordinator-decision.md` §12); **coordinator on order**. Enablement = Path A USB passthrough (`runbooks/zwave-coordinator-enablement-path-a.md`), alerting impl = SA-03. Purchase/enablement still gated | device-integration-architecture-roadmap.md · 2026-07-01-rq-06 §12 |

---

## 6. Items that are natural-language triggered but **not PCL**

The misclassification risk is putting everything a user *says* under the companion. These are
NL-triggered but owned elsewhere:

| Item | Correct owner | Why not PCL |
|---|---|---|
| "Turn on/off the plug / lamp / switch" | **HA (device)** + **NL routing** | Deterministic entity action; PCL holds no device state. |
| "Start/stop the vacuum" | **HA (device)** | Deterministic entity command. |
| "What's playing / play the second one / volume" | **MR (resolver)** | Resolver-owned (`status`, `play_*`); PCL may cache referents, execution + TTS stay in resolver. |
| "Read the news / headlines" | **MR (resolver)** | Inc 2A content capability; deterministic feed + TTS. |
| "Pause the music while I talk / resume" | **AU + resolver/HA** | Deterministic media-interaction policy; no second TTS path in PCL. |
| "What's on / open / needs attention" | **DV read-model over HA** | Deterministic read across HA entities; truthfulness belongs to an HA-backed read-model. |
| "Is the door/leak/smoke OK / alert me" | **SA over HA** | Stricter gates, escalation, confirmation — separate track, never companion memory. |
| "Say it in the kitchen / tell everyone" | **S routing + HA delivery** | Output destination = deterministic `ResponseRoutingPolicy` (companion decides, HA delivers) — Track S. |
| Reminder **firing/delivery** | **HA** | PCL owns record + when; HA owns the firing channel, gated by routing policy. |
| Media **sleep timer** | **MR (Inc 4B)** | Locked C§5: media sleep timer = resolver; only *personal* reminders/timers = PCL. |

**PCL keeps only:** notes, durable personal reminders, light decisions, household memory/recall,
drafts, family logistics, receipts, personal context, and the *routing decision* computation.

---

## 7. Recommended first active / ready tracks

Biased to **reduce uncertainty and unblock** — all read-only / design / decision; **no implementation
stream, no live gate held**:

| # | Track | Why first | Type |
|---|---|---|---|
| 1 | `INF-01` Operating model + this `BACKLOG.md` | Establishes the rules everything runs under. | documentation |
| 2 | `HA-01` **Device & entity inventory** — ✅ done | Biggest uncertainty-reducer; **unblocked HA-02/03/04, SA-01/02, DV-01/02, AU-01, RQ-05** (RQ-05 now fulfilled by `HA-07`). Pure read-only. | documentation/research |
| 3 | `SA-01` + `SA-02` **Safety inventory + escalation design** — ✅ done | Life-safety + property; one read-only inventory yields both designs; strict gates defined up front. | research/design |
| 4 | `AU-01` **Audio policy design** (media-zone) | Daily voice usability; deterministic; design-only (multi-room waits on S0). | design |
| 5 | `RQ-03` **Music-source / Inc 3 decision** | Ends YTM-vs-local-vs-streaming ambiguity; **unblocks MR-Inc3**. | research/decision |

`P0` (notes-only PCL) stays **Ready** — deliberately **not** started, to avoid a second
implementation stream.

---

## 8. Parallel-agent operating rules

**Branching (protected `main`):**
- **One branch/worktree per track**, prefix `homebrain/<track-code>-<slug>`
  (e.g. `homebrain/ha-device-inventory`, `homebrain/au-audio-policy`).
- **No implementation on `main`.** Every track → feature branch → PR (remote `main` is protected).
- **Default merge, not rebase** when syncing from `main`.

**Live-system gate (hard rule):**
- **At most one** branch may hold an active **host-live / HA-live / exposure** gate at any time.
  The **gate register** (§10) names the current holder; others stay `ready` until it frees.
- All live actions stay **approval-gated** per `CLAUDE.md`: no host/SSH/HA/restart/exposure without
  explicit approval.

**Safety track (SA) — additional gates:**
- SA-live items require a **disable switch**, tested **false-positive/false-negative validation**, a
  **confirmation flow**, and a one-step **disable/rollback** documented *before* any exposure.
- Severity: **smoke/CO = life-safety (strictest)**, **water/leak = property (strict)**.

**Merge / PR strategy:**
- Small, reversible PRs per increment. **Doc / code / runtime-config commits kept separate**
  (`CLAUDE.md`). **Secret-scan before every commit. No Claude/AI attribution.**
- PR description states the **live-gate status** and the **rollback pointer**.

---

## 9. Shared-file lock rules

Serialize edits to these conflict-and-truth magnets — at most one track edits each at a time:

| File | Rule |
|---|---|
| `CHANGELOG.md` | Append-only; **one writer**; entry added **at merge**, not mid-branch. |
| `assistant-capabilities.md` | Locked to the track currently changing exposure (must stay in lockstep with the live OpenAI prompt). |
| `ONBOARDING.md` | Locked; update only when current-state truth changes (post-merge). |
| `mass-resolver/*.py` (resolver runtime) | MR track only; one deploy at a time (single live gate). |
| HA scripts / exposure docs | Locked to the track holding the exposure gate. |
| `BACKLOG.md` (this file) | INF track owns; other tracks propose status changes via their PR, INF reconciles the board. |

---

## 10. Live-system gate register

> **The single source of truth for who may take live action right now.**

| Gate | Holder | Status |
|---|---|---|
| **host-live / HA-live / exposure** | **HA-08** (`homebrain/ha-08-garage-design`) | **CLAIMED 2026-09-29 for the HA-08 garage-door rollout** (HA-live + exposure only, no host change; stages 1-4 per `2026-09-29-ha-08-garage-door-alerts-design.md` §6.2 and `plans/2026-09-29-ha-08-garage-door-alerts-plan.md`; released when the HA-08 PR merges). Prior: **FREE — released 2026-09-29.** MR-08c is live and verified: spoken replies keep the MA queue (+ MR-08e miss log); build `2976bdb`, **913 host tests on Python 3.5.2**, sha256-verified promote, operator restart 2026-09-28 20:41:40, `key=200`/`nokey=401`, all four live checks passed 2026-09-29 (check 4 on costa mix: both clips deleted, 8 tracks intact). Kill switch `say_queue_resume=false` + restart; rollback `.bak/20260928-202625`. Prior: **CLAIMED 2026-09-28 for the MR-08c resolver deploy** (spoken replies keep the MA queue + MR-08e miss log; staged host tests, sha256-verified promote, operator restart, dry-run, four live checks). Prior: **FREE — released 2026-09-28.** MR-08 is live and verified: curated playlists by voice + dry-run silence; **780 host tests on Python 3.5.2** (all 23 host modules, staged), sha256-verified promote, operator restarts 11:03:55 / 12:33:12 / 12:41:35, `key=200`/`nokey=401`, no tracebacks, announce count unchanged by dry-runs, live "play Costa mix" → `PLAYING library://playlist/28`. Rollback: `.bak/20260928-110035`. Prior: **FREE — released 2026-09-27.** The resolver redeploy is live and verified: `interaction.py 1b63edeb`, **487 host tests on Python 3.5.2**, operator restart at 18:23:37, `key=200`/`nokey=401`, no tracebacks. Announcements remain **disabled**; the only live path touched is the satellite reply. Rollback: `.bak/20260927-181921`. The resolver now logs the **resolved TTS url whole and redacted**, so the next failure is self-diagnosing rather than needing MA's log a day later. *(none)*

**Scope (owner, 2026-12-09):** NAS-only backup and media work (Hyper Backup, Jellyfin, Tailscale on the Synology) is outside this gate: it touches no Dell host, HA or exposure. `HA-08` keeps the gate.

**To claim the gate:** record the track ID + branch here in the claiming PR; release it on merge or
abandonment. The first recommended tracks (§7) are all read-only/design/decision and **do not claim
the gate** — it remains free for the next live increment (likely `MR-Inc3` once `RQ-03` settles).

---

## 11. Prompt generation queue

Ready-to-dispatch per-track agent prompts. Each runs **read-only / design** unless it claims the gate
(§10). Standard report format = §12.

- **`HA-01` — Device & entity inventory** (read-only) — ✅ dispatched & complete (`ha-device-inventory.md`):
  > "Read-only HA inventory. Do not change/expose/restart anything. Enumerate via HA REST/WS: all
  > entities (by domain), which entities are exposed to `conversation`, all areas/rooms and
  > device→area mapping, all integrations/config-entries, and every entity reporting battery level or
  > `unavailable`/offline. Produce a structured inventory doc + a candidate device-gap list. Output a
  > Markdown report; touch no files outside a new inventory doc draft."

- **`SA-01` + `SA-02` — Safety inventory + escalation design** (design/research) — ✅ dispatched & complete (`2026-06-30-sa-01-02-safety-alerts-design.md`):
  > "Read-only. Using HA-01's inventory, identify existing smoke/CO and water/leak sensors (or their
  > absence). Design alert + escalation flows separately for smoke/CO (life-safety) and water/leak
  > (property): triggers, severity, confirmation, delivery channels, and a mandatory disable/rollback
  > plan + false-pos/neg validation approach. No live changes; design doc only."

- **`AU-01` — Audio policy design** (design):
  > "Design the deterministic interaction-audio policy for the media zone: when/how to pause vs duck
  > vs ignore during a conversation, and how to resume. Depends on HA-01 (rooms/media-zone map);
  > note what multi-room/satellite behavior must wait on S0. Keep the resolver as sole media-TTS
  > owner; no second TTS path. Design doc only — no resolver/HA changes."

- **`RQ-03` — Music-source / Inc 3 decision** (research/decision):
  > "Read-only research. Summarize the trade-offs for the music-source direction (local-only vs
  > Tidal/Qobuz vs Soulseek vs reviving YTM), referencing the YTM playback-lock findings. Produce a
  > recommendation + decision record that unblocks MR-Inc3 (Lidarr/acquire). No implementation."

- **`P0` — PCL notes-only MVP** *(queued, not dispatched — stays Ready; do not start a 2nd stream)*.

---

## 12. Standard agent report format

Every track agent returns:

```
Track / item ID · branch · status change (old → new)
What changed (repo only) · tests (command + result)
Live actions taken (or "none — gated") · gate held? (y/n)
Shared files touched (§9) · rollback pointer
Next action · blockers
```

---

## 13. Change discipline

- Items move status only via their track PR; INF reconciles the **board (§2)** and **gate register (§10)** on merge.
- Keep doc / code / runtime-config commits **separate**; **secret-scan** first; **no Claude/AI attribution**.
- `BACKLOG.md` records *future work + operating model only* — current running state lives in
  `ONBOARDING.md` / `CHANGELOG.md`. Don't duplicate them here.
