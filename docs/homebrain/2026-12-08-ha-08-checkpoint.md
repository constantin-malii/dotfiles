# HA-08 — Checkpoint Before Suspension (2026-12-08)

| | |
|---|---|
| **Item** | `HA-08` garage door (Meross MSG100), holder of the live gate since 2026-09-29 |
| **Purpose** | Record what is live, so `HA-08` can be suspended and the gate transferred temporarily to `INF-13` (definition §7.1, option A, selected by the owner 2026-12-07) |
| **Evidence** | Read-only inspection of the live Home Assistant on 2026-12-08, authorized by the owner: REST `GET` (`/api/config`, `/api/states`, `/api/config/automation/config/<id>`, `/api/config/script/config/<id>`) and the read-only WS lists `homeassistant/expose_entity/list` and `config/entity_registry/list`, run from the host with the resolver's existing token (never printed). No service was called, nothing was changed, no automation was triggered |
| **Not a transfer** | The gate still belongs to `HA-08`. The transfer is a separate PR that needs owner approval (A4) |

## 1. What is live

HA 2026.6.4. Garage-related objects (entity id, state):

| Object | State | Matches the repo? |
|---|---|---|
| `timer.garage_snooze` (1 h, restore) | idle | Stage 1 record (2026-09-30) |
| `counter.garage_reminders` (0–10, restore) | 0 | Stage 1 record |
| `script.garage_notify` | off, last run 2026-10-09 02:20 UTC | **Identical** to the repo file |
| `script.garage_status` (read-only) | off | **Identical** to the repo file |
| `automation.garage_opened_notify` | **on**, last triggered 2026-10-09 02:20 UTC | **Identical** to commit `9541814` (see §3) |
| `automation.garage_event_log` | **on**, last triggered 2026-10-09 04:57 UTC | **Identical** to commit `9541814` |
| `automation.garage_closed_notify` | **on**, never triggered | **Identical** to commit `9541814` |
| `cover.msg100_7982_garage_door` (HomeKit Controller) | **unavailable** since 2026-11-30 22:48 UTC | — |
| `button.msg100_7982_identify` | unavailable since the same time | — |

The three automations only notify both phones or write to the logbook. The services the garage-related
configs call are `script.garage_notify`, `notify.mobile_app_*` (two phones), `persistent_notification.create`
and `logbook.log`; none calls a `cover` service. Every stored automation and script was read, and no other
one references the garage. `garage_event_log` also writes both household members'
presence state into the logbook (operator request 2026-10-10).

**Voice exposure:** 14 entities exposed to `conversation`, **none garage-related**. Unchanged since stage 1.

## 2. Against the plan's stages

| Stage | State |
|---|---|
| 1: helpers, `garage_notify`, `garage_status`, measurement | **Done** (recorded 2026-09-30). The open-state replies of `garage_status` were never checked; carried to stage 2 |
| Operator additions, outside the four stages | **Live:** door-opened notification and cause log (operator request 2026-10-05), closed-door notification and richer log (2026-10-10) |
| 2: alerts with Snooze (`garage_left_open`, `garage_opened_while_away`, `garage_status_lost`, `garage_notification_action`) | **Not started.** None of these exists live |
| 3: checked close script and *Close* buttons | **Not started; on hold** since 2026-09-30 because the Meross command path fails about half the time. `garage_close_checked` is not live |
| 4: expose `garage_status`, docs, release the gate | **Not started.** Nothing garage-related exposed |

**Nothing is half-applied.** Every live object matches a committed file, and no stage is part-way.

## 3. Discrepancies and open dependencies

1. **The 2026-10-05 change is live, in its 2026-10-10 form, and was never recorded in a pushed commit.**
   The live configs match commit `9541814` (2026-10-10) on the local branch `homebrain/ha-08-garage-design`.
   That commit exists only on one machine: it has not been pushed. `CHANGELOG.md` has no entry for either
   deployment.
2. **The garage door has been `unavailable` in HA since 2026-11-30 22:48 UTC** (about 8 days). Every
   garage-related entity changed state at 22:48 that day, which fits an HA restart then. The host had been up
   7 days on 2026-12-07, so the restart probably came with a host reboot. **Cause not established.** A
   candidate on the record: after a VM restart the host loses the IPv4 mDNS multicast entry on `macvtap0`
   (2026-09-29 entry on `homebrain/ha-08-meross-pairing`; permanent fix is `INF-10`, unmerged). The
   Meross also has no DHCP reservation. Not investigated further: that would be live work.
   **Effect:** the three notifications cannot fire, so garage open/close notifications have been silent
   since 2026-11-30.
3. **Open dependencies already on record:** `INF-10` (persist IPv4 multicast into the HA VM), `INF-11` (Music
   Assistant self-heal after an HA core restart), the Meross DHCP reservation, the unreliable command path
   (before stage 3), and the unchecked `garage_status` open-state replies.
4. **Two `HA-08` branches are unmerged**, `ha-08-garage-design` and `ha-08-meross-pairing` (the gate
   claim merged as PR #68). Their `BACKLOG.md`, `CHANGELOG.md` and `ONBOARDING.md` edits may
   conflict with later changes at merge.

## 4. Can HA-08 be suspended safely?

**Yes.** Nothing is in progress or half-applied, nothing garage-related is exposed, and nothing in HA can move
the door. What stays live is three notification/log automations, two scripts and two helpers. They
need no attention while suspended. With the door unavailable they currently do nothing.

**While suspended:** no `HA-08` live changes. The live pieces stay in place.

| | |
|---|---|
| **Stop the live pieces** (owner, if ever wanted) | Disable `automation.garage_opened_notify`, `automation.garage_closed_notify` and `automation.garage_event_log` in Settings → Automations. Nothing else acts on its own |
| **Rollback** | Design §6.4 (on `homebrain/ha-08-garage-design`), in reverse: delete the three automations, then the two scripts and two helpers. These are all new objects, so removing them cannot disturb media or voice. (The HA network-adapter change made during pairing on 2026-09-29 is separate; its rollback is in that entry on `homebrain/ha-08-meross-pairing`) |
| **Resume** | When `INF-13` releases the gate: re-claim it for `HA-08`, first establish why the door is unavailable (§3.2), then continue with stage 2 |

## 5. Owner decisions

1. **Push `9541814`** to `origin/homebrain/ha-08-garage-design`, so the deployed garage configuration is
   recorded outside this machine. It is an existing commit; nothing in it changes.
2. **Approve the temporary gate transfer to `INF-13`** (A4): a separate PR edits the §10 register.
3. **Optional:** whether to look at why the door is unavailable now (live HA work that needs the gate) or
   accept silent garage notifications until `HA-08` resumes.
