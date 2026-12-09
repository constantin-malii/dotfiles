# HA-08 — Checkpoint Before Suspension (2026-12-08)

| | |
|---|---|
| **Item** | `HA-08` garage door (Meross MSG100), holder of the live gate since 2026-09-29 |
| **Purpose** | Record what is live, so `HA-08` can be suspended and the gate transferred temporarily to `INF-13` (definition §7.1, option A, selected by the owner 2026-12-07) |
| **Evidence** | Read-only inspection of the live Home Assistant on 2026-12-08, authorized by the owner: REST `GET` (`/api/config`, `/api/states`, `/api/config/automation/config/<id>`, `/api/config/script/config/<id>`) and the read-only WS lists `homeassistant/expose_entity/list` and `config/entity_registry/list`, run from the host with the resolver's existing token (never printed). No service was called, nothing was changed, no automation was triggered. A second read-only pass the same day, also authorized, looked into the unavailable door (§6) |
| **Three kinds of evidence, kept apart** | *Verified live* = read from HA or the host on 2026-12-08. *Repository history* = what a commit records (here `9541814`, pushed 2026-12-08, still on an unmerged branch). *Previously deployed* = what the operator applied on 2026-10-05 and 2026-10-10, known only through the commit and the live state matching it |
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

1. **The 2026-10-05 change is live, in its 2026-10-10 form.** The live configs match commit `9541814`
   (2026-10-10) on `homebrain/ha-08-garage-design`. Until 2026-12-08 that commit existed only on one
   machine; it was pushed that day (fast-forward, owner-approved) and is still unmerged. `CHANGELOG.md` has
   no entry for either deployment; one belongs with the merge of that branch.
2. **The garage door has been `unavailable` in HA since 2026-11-30 22:48 UTC** (about 8 days), two minutes
   after the host booted. The Meross does not answer on the LAN at its last address, and HA cannot reach it.
   See §6. **Effect:** the three notifications cannot fire, so garage open/close notifications have been
   silent since 2026-11-30.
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
| **Resume** | When `INF-13` releases the gate: re-claim it for `HA-08`, first get the door available again (§6), then continue with stage 2 |

## 5. Owner decisions

Taken 2026-12-08: findings accepted and suspension judged safe; `9541814` pushed; a read-only look at the
unavailable door authorized (§6); temporary transfer to `INF-13` accepted in principle, with formal A4 and
the transfer deferred until A2 and A3 are resolved, A5 is reviewed, recovery equipment is in hand and a
window is set. `HA-08` keeps the gate until then.

Still open: the corrective steps in §6.3.

## 6. Why the door is unavailable (read-only investigation, 2026-12-08)

Done while `HA-08` holds the gate, read-only: HA WS `config_entries/get`, `config/device_registry/list`,
`system_log/list`, `network`, REST `GET` of the door's state; on the host, `ip link`/`ip maddr`/`ip neigh`,
`virsh domiflist`/`dumpxml` (read), a search of `/etc` and the crontab for a multicast persistence step, the
journal, three `ping`s to the Meross's last address and an mDNS browse (`avahi-browse`). No door command, no
restart, no configuration or network change.

### 6.1 Verified

| Finding | Evidence |
|---|---|
| The host rebooted at 2026-11-30 15:46 MST (22:46 UTC); the HA entities went `unavailable` at 22:48 UTC | `who -b`, `journalctl --list-boots`; door `last_changed` with `restored: true` |
| Why the host rebooted is not on the host: its journal holds only the current boot | `journalctl --list-boots` shows one boot |
| HomeKit Controller's entry `MSG100-7982` has been in `setup_retry` since then: *"Timeout while waiting for connection to device ['192.168.1.64']:5010"*. All 18 other integration entries are loaded | WS `config_entries/get` |
| **Nothing answers at `192.168.1.64` on the LAN.** The host's ARP for it is `FAILED`; 3 of 3 pings lost | host `ip neigh`, `ping` (the host is on the same LAN segment) |
| **No Meross HomeKit announcement on the LAN.** A browse from the host's `eno1` found the ecobee's `_hap._tcp` record but nothing for the Meross; a 20-second browse of all services found nothing named Meross/MSG100/7982 | `avahi-browse` |
| **The interim IPv4 multicast fix did not survive the reboot.** `macvtap0` carries `01:00:5e:00:00:01` but not `01:00:5e:00:00:fb` (IPv4 mDNS) | `ip maddr show dev macvtap0` |
| Nothing re-applies it: the `haos` macvtap interface has no `trustGuestRxFilters`, `/etc/libvirt/hooks` is empty, and no file under `/etc/systemd`, `/etc/libvirt`, `/etc/network`, nor the crontab, mentions it | `virsh dumpxml`, `grep` |
| HA's network settings are as left on 2026-09-29: discovery listens on both `enp2s1` (LAN, `192.168.1.104`) and `enp2s4` (NAT) | WS `network` |
| HA's system log holds nothing about HomeKit, zeroconf or the Meross | WS `system_log/list` |

### 6.2 What follows, and what is still a hypothesis

- **The missing multicast entry is not, on its own, why the door is unavailable.** HA connects to the Meross
  by unicast to its last known address, and nothing answers at that address even from the host, which
  receives IPv4 multicast normally.
- **Hypothesis A (fits all the evidence): the Meross is off the network.** No power, a failed Wi-Fi rejoin
  after an outage, or a fault. A power cut could explain both the host reboot and the Meross dropping out, but
  neither the cause of the reboot nor the Meross's power supply is established.
- **Hypothesis B (fits less well): the Meross is online at another address.** It has no DHCP reservation.
  But a HomeKit device normally answers an mDNS browse, and none came. If it is at another address, HA
  could not learn it over IPv4 mDNS while the multicast entry is missing (IPv6 mDNS still reaches the VM).
- **Not checkable from here:** the router's client and lease list, the Meross app, the device's LED.

### 6.3 Proposed corrective steps (none taken; each needs separate approval)

| # | Step | Risk | Check | Rollback |
|---|---|---|---|---|
| C1 | **Owner looks at the device:** is the MSG100 powered and on Wi-Fi (LED, Meross app, router client list), and at what address | None; no HA or host change | Its current IP and MAC are known | — |
| C2 | If it is online at another address or comes back: **DHCP reservation on the router** for its MAC at `192.168.1.64` (already an open item), then power-cycle the MSG100 so it takes the address | Low; the router is shared but only one entry is added | Host `ip neigh` shows `192.168.1.64` reachable; the HomeKit Controller entry becomes `loaded`; door no longer `unavailable` | Delete the reservation |
| C3 | **Re-apply the interim multicast entry** (operator, on the host): `sudo ip maddr add 01:00:5e:00:00:fb dev macvtap0`. Lets HA hear IPv4 mDNS again, so it can follow the Meross to a new address. No restart. It was in place from 2026-09-29 to 2026-11-30 with no recorded side effect | Low | `ip maddr show dev macvtap0 \| grep 01:00:5e:00:00:fb` | `sudo ip maddr del 01:00:5e:00:00:fb dev macvtap0` |

C3 is lost again at the next VM restart, including the `INF-13` maintenance window (plan §8 accounts for
this). The permanent fix stays `INF-10`. C1 alone may be enough if hypothesis A is right and the device just
needs power; then HA reconnects on its own at `192.168.1.64`, provided the router gives it that address
again. None of this touches stages 2–4.
