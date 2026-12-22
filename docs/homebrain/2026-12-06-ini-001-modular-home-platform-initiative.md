# INI-001 — Modular Self-Hosted Home Application Platform

| Field | Value |
|---|---|
| **ID** | `INI-001` (initiative, umbrella; spans several backlog items, see §8) |
| **Created** | 2026-12-06 (intake) · **Reviewed and registered:** 2026-12-07 |
| **Stage** | Initiative intake. **Discovery deferred until the owner explicitly authorizes it** |
| **Status** | Registered in `BACKLOG.md` as `later`. A **strategic architectural direction**, not an approved migration or implementation plan |
| **Backlog track** | `INF`, Infrastructure / Operating Model (§3 of `BACKLOG.md`); confirmed by the owner 2026-12-07 |
| **Category** | Home infrastructure / platform engineering |
| **Priority** | `later`, confirmed by the owner 2026-12-07 |
| **Live gate** | None held or requested. Nothing in this document authorizes a live change |

> ⛔ **Decision status.** This initiative does not authorize any hardware purchase, application
> migration, operating-system replacement, service restart or final architecture selection. Existing
> services stay as they are until discovery is complete and the owner explicitly approves
> implementation. Every live step remains under `CLAUDE.md` and the single live gate in
> `BACKLOG.md` §10.

> ⭐ **Owner decisions, 2026-12-07** (detail in §15). INF classification and `later` status accepted.
> INI-001 is kept as a strategic direction; detailed discovery stays deferred until explicitly
> authorized. **Urgent operational work is split out so the initiative cannot delay it:**
> `INF-13` preserves the data on the failing host disk (P0), `INF-14` verifies NAS redundancy and
> backup coverage, and `INF-15` carries the documentation debt. The Dell's physical audio and planned
> Z-Wave couplings are recorded as architectural constraints (§6.1). Plex, Jellyfin, Tailscale,
> WireGuard and application placement remain discovery candidates.

**How to read this document.** Every statement about the current environment carries one of three
evidence labels:

| Label | Meaning |
|---|---|
| **[Repo]** | Recorded in a committed `docs/homebrain/` document (named in the row). |
| **[Probe]** | Seen by a read-only check (HTTP probe or read-only SSH) between 2026-09-27 and 2026-10-12. It is **not yet reflected in the repo docs**, and in places it contradicts them (§4.3). |
| **[Unverified]** | Stated by the intake or assumed. Discovery must confirm it. |
| **[Owner DSM 2026-12-08]** | Read from DSM screenshots by the owner for `INF-14` (`2026-12-08-inf-14-nas-redundancy-backup-findings.md`). Last-observed state on that date. |

Architectural directions are labelled **candidate**. Nothing is selected.

---

## 0. Review summary

The intake was checked against `ONBOARDING.md`, `homebrain-architecture.md`, `haos-vm-deployment.md`,
`music-assistant-audio-architecture.md`, `local-music-architecture.md`,
`2026-07-06-rq-03-music-source-decision.md`, `device-integration-architecture-roadmap.md`,
`migration-inventory.md`, `BACKLOG.md`, and the read-only probes of 2026-09-27 to 2026-10-12.

### 0.1 Factual corrections to the intake

| # | Intake said | Correction | Evidence |
|---|---|---|---|
| C1 | "Dell OptiPlex 9020 SFF" and "Existing Ubuntu-based home server environment" are listed as two components | **They are the same machine:** host `homebrain`, `192.168.1.68`. It runs **Ubuntu 16.04.7 (end of life)**, kernel 4.4, QEMU 2.5, libvirt 1.3.1. CPU i7-4770 (4 cores / 8 threads), 7.7 GiB RAM, 119 GB SSD. The SFF form factor is unconfirmed | [Repo] `homebrain-architecture.md` §2–§6; [Probe] host = OptiPlex 9020 |
| C2 | "Plex Media Server" (one instance) | **Two Plex instances exist.** The NAS Plex (1.41.5, claimed) is the live one. The host Plex (1.18.8) is **unclaimed** and has served no media since about 2026-06-30, when its media disk began failing (C6) | [Probe] 2026-09-27 |
| C3 | Radarr and Lidarr are candidate workloads for the Dell, alongside "Usenet download services" | **Radarr, Sonarr, Lidarr, SABnzbd, Prowlarr and Transmission all run on the Synology NAS today.** The host runs **no** *arr apps and has **no Docker**. Moving them to the Dell would therefore be a **migration of working services**, not a consolidation | [Repo] `local-music-architecture.md` *Implementation log*, `2026-07-06-rq-03` §1; [Probe] 2026-09-27, 2026-10-06 |
| C4 | Inventory omits Sonarr, Prowlarr and Transmission | Add them. Prowlarr carries **torrent indexers only**; the Usenet indexer (NZBGeek, Newznab) is configured **in Lidarr**. Whether Radarr and Sonarr also use Usenet is unverified | [Probe] 2026-10-06; [Unverified] Radarr/Sonarr indexers |
| C5 | "Whisper and Piper voice components", "Music Assistant", "custom natural-language control" (location unstated) | Whisper, Piper and Music Assistant run as **add-ons inside the HAOS VM** (the VM is on the Dell). The custom control layer is the **`mass-resolver`** service on the **host itself** (Python 3.5). **The ceiling speakers are driven by Squeezelite on the host through its analog output (ALSA `hw:1,0`)**, so the ceiling zone is physically tied to the Dell | [Repo] `ONBOARDING.md` current-state section and §4–§6, `music-assistant-audio-architecture.md` §13, §15 |
| C6 | No known infrastructure issues | **The host's 1.8 TB media HDD (`sda`, ext3) is failing and has been unmounted since about 2026-06-30.** Kernel logs show unrecoverable read errors in the filesystem metadata area. Some personal content (about 480 photos, about 6 GB, and one 77 GB personal video library) appears to exist **only** on that disk. Everything else checked has a NAS copy | [Probe] 2026-09-27 |
| C7 | NAS storage layout unstated | The NAS exposes **two volumes**: `/volume1` (holding `media`, `torrents`, `sabnzbd-downloads`) and `/volume2` (`media2`: photos, recordings, training video). The DS224+ is a 2-bay unit, so two volumes *may* mean **two single-disk volumes with no redundancy**. **This is a hypothesis, not a finding:** check the RAID/SHR layout first. **Confirmed by `INF-14` (2026-12-08):** two single-disk JBOD pools without data protection (8 TB Seagate, 397.7 GB free; 1 TB Hitachi, 246.7 GB free) | [Probe] volume paths; [Owner DSM 2026-12-08] layout |
| C8 | "Reolink and Synology surveillance infrastructure" | Two Reolink cameras are confirmed (RLC-820A PoE, garage; 2K wired doorbell). The RLC-820A's own storage reads "Not Formatted", and the repo's chosen path is the **local `reolink` HA integration**. **Synology Surveillance Station is installed (`INF-14`, 2026-12-08); whether it is in use is unverified** | [Repo] `device-integration-architecture-roadmap.md` §3, §6; [Owner DSM 2026-12-08] installed; [Unverified] in use |
| C9 | Home Assistant OS VM (host unstated) | The HAOS VM `haos` (HAOS 18.0, HA Core 2026.6.4, 4 GiB / 3 vCPU) runs **on the Dell** under libvirt, with a macvtap LAN NIC (`192.168.1.104`) and a NAT NIC (`192.168.122.10`) for host-to-VM audio. A **legacy HA Core 0.57.2** venv also still runs on the host | [Repo] `ONBOARDING.md` §1, `migration-inventory.md` |
| C10 | Music library location unstated | The music library is on the **NAS** (`/volume1/media/music`), indexed by MA over SMB (`filesystem_smb--kd66vco4`). `local-music-architecture.md` §1–§6 still describes a host-local library; it was superseded by the NAS pivot recorded in its own *Implementation log* | [Repo] `local-music-architecture.md` *Implementation log* |

### 0.2 What the review changes about the opportunity

The intake frames storage and compute as *to be separated*. In practice **the storage layer and most
media automation already live on the NAS**, while the Dell holds the latency-sensitive and
physically coupled workloads (HAOS VM, resolver, ceiling audio output). The real questions are:

1. **Can the NAS continue as storage *and* app host**, given its limits (kernel 4.4: FlareSolverr's
   Chromium will not start on it; 2-bay capacity; unknown redundancy)?
2. **What replaces the end-of-life Dell substrate**, and how does the ceiling-audio coupling move
   with it?
3. **Which workloads, if any, should leave the NAS.**

The strategic objective — independently replaceable compute and storage — is unchanged.

---

## 1. Problem statement

The home infrastructure has grown incrementally across network storage, media streaming, Usenet and
torrent media management, home automation, music distribution and custom AI-assisted applications.

Application placement, hardware use, remote connectivity, configuration management and recovery have
never been assessed as one architecture. Known consequences already visible:

- the compute host is an end-of-life OS with a 2016 hypervisor stack, and its media disk is failing;
- media automation landed on the NAS through per-component decisions (Lidarr in
  `local-music-architecture.md` §7, Soulseek in `RQ-03`), never through one platform-level placement
  decision;
- repo documentation trails reality (§4.3);
- no off-box backup or restore of the NAS-hosted application state is documented.

Commercial dependencies, aging hardware, fragmented deployment and coupled application lifecycles may
limit future capability and raise maintenance overhead.

## 2. Strategic opportunity

Establish a modular, independently controlled home application platform that separates persistent
storage from application compute, standardizes service deployment and enables secure remote access.

The platform should support existing household services and provide a sustainable foundation for
future applications, integrations and experimentation.

The initiative is **not** limited to replacing Plex with Jellyfin.

## 3. Objectives

- Enable secure remote media access without a mandatory new recurring subscription.
- Reduce unnecessary vendor dependencies.
- Establish independently replaceable storage and compute components.
- Preserve existing application functionality and household workflows.
- Standardize application deployment, configuration and recovery.
- Support incremental infrastructure modernization.
- Improve operational visibility and maintainability.
- Provide a foundation for future self-hosted and AI-assisted applications.
- Reuse existing hardware where technically and economically justified.

---

## 4. Current environment

### 4.1 Hardware

| Component | Facts | Evidence |
|---|---|---|
| **Dell OptiPlex 9020** (`homebrain`, `192.168.1.68`) | i7-4770 (Haswell, 4C/8T, VT-x), 7.7 GiB RAM. SSD `sdb` 119 GB holds root and VM images; about 15 GB free (87 % used) at the last check. Failing HDD `sda` 1.8 TB (C6). Single NIC `eno1`, static. Ubuntu 16.04.7 (EOL), kernel 4.4.0, QEMU 2.5, libvirt 1.3.1, no Docker. Ceiling speakers attached to its analog output `hw:1,0` | [Repo] `homebrain-architecture.md` §2–§5; `music-assistant-audio-architecture.md` §3, §13 (audio output); [Probe] free space, disk failure |
| **Synology DS224+** (`192.168.1.83`) | Celeron J4125 (Quick Sync with HEVC: [Unverified], confirm from Intel's specifications), DSM 7.x, Container Manager present; kernel 4.4.302+. Volumes `/volume1`, `/volume2`. DSM 7.4.1-90080, 2048 MB RAM, two single-disk JBOD pools without redundancy (detail: C7, `INF-14`) | [Probe] SSDP descriptor 2026-09-27, Container Manager 2026-10-06; [Owner DSM 2026-12-08] DSM, RAM, disks, layout |
| **Network** | Fiber ONT plus TELUS Wi-Fi Hub; gateway `192.168.1.254`; LAN `192.168.1.0/24`. Public IP or CGNAT status, port-forwarding and VPN capability of the hub are **unknown** | [Repo] `homebrain-architecture.md` §4, `device-integration-architecture-roadmap.md` §9; [Unverified] CGNAT, router features |
| **UPS** | Ownership unknown | [Repo] roadmap §9 (`INF-08`) |
| **Energy use** | Not measured for either machine | [Unverified] |

### 4.2 Applications and services

| Service | Runs on | Version / state | Evidence |
|---|---|---|---|
| Plex (live) | NAS | 1.41.5, claimed | [Probe] |
| Plex (orphaned) | Dell host | 1.18.8, unclaimed, no media since about 2026-06-30; its libraries point at `/mnt/nas/...`, which was never in fstab | [Probe] |
| Radarr | NAS, port 8310 (SynoCommunity) | running | [Probe] |
| Sonarr | NAS, 8989 | running | [Probe] |
| Lidarr | NAS, 8686 | running; Usenet via NZBGeek | [Repo] `2026-07-06-rq-03` §1; [Probe] |
| SABnzbd | NAS, 8080 | running | [Repo] `local-music-architecture.md` §7; [Probe] |
| Prowlarr | NAS, 9696 | torrent indexers only; synced to Radarr | [Probe] 2026-10-06 |
| Transmission | NAS, 9091 | running; **cannot write to the music share** (permission denied), so manual grabs need an operator copy | [Probe] 2026-10-12 |
| Home Assistant OS | Dell, KVM VM `haos` | HAOS 18.0 / Core 2026.6.4 | [Repo] `ONBOARDING.md` §1 |
| Legacy HA Core | Dell host venv | 0.57.2, still running, decommission pending | [Repo] `migration-inventory.md` |
| Music Assistant | HAOS add-on | 2.9.3 at last record | [Repo] `ONBOARDING.md` §1 |
| Whisper / Piper (Wyoming) | HAOS add-ons | in use by the satellite pipeline | [Repo] `ONBOARDING.md` §4–§6, `music-assistant-audio-architecture.md` §15 |
| `mass-resolver` (custom NL control) | Dell host, systemd | Python 3.5; `/command` on `192.168.122.1:8770` | [Repo] `ONBOARDING.md` |
| Squeezelite (ceiling zone) | Dell host, systemd | ALSA `hw:1,0` | [Repo] `music-assistant-audio-architecture.md` §13 |
| Voice satellite | reSpeaker XVF3800, Wi-Fi | ESPHome | [Repo] `ONBOARDING.md` §1 |
| Reolink cameras | LAN | local `reolink` integration is the planned path | [Repo] roadmap §6 |
| Synology Surveillance Station | NAS | **installed**; use and configuration unverified | [Owner DSM 2026-12-08]; [Unverified] use |
| SMB shares | NAS (`media`, `media2`, `torrents`, `sabnzbd-downloads`); Samba on the host, now unused | | [Repo] `local-music-architecture.md` *Implementation log*; [Probe] |

### 4.3 Known infrastructure issues and documentation drift

| Issue | Impact on this initiative | Evidence |
|---|---|---|
| **Failing host media disk** (`sda`) | Possibly unrecoverable data that exists nowhere else (C6). Any repair must start by **imaging the disk** to other storage and working on the copy. This is a data-safety item, independent of the platform direction. **Now tracked as `INF-13`** (P0, `2026-12-07-inf-13-media-disk-data-preservation.md`) | [Probe] 2026-09-27 |
| **EOL compute substrate** | Ubuntu 16.04, QEMU 2.5 and OVMF 2016 may eventually fail to boot a newer HAOS. Already tracked as `INF-05` (blocked on backups) | [Repo] `homebrain-architecture.md` §12, `music-assistant-audio-architecture.md` §15 |
| **Host SSD nearly full** | About 15 GB free: no room for a Plex metadata store or VM growth | [Probe] |
| **NAS kernel 4.4** | Some containers fail on it: FlareSolverr's Chromium crashes, and Byparr and rutracker-cf-proxy fail the same way. This is a concrete limit on NAS-native hosting | [Probe] 2026-10-06 |
| **Inconsistent share permissions** | Transmission cannot write where Lidarr can. A live example of principle 7 (§6) | [Probe] 2026-10-12 |
| **Doc drift** | `ONBOARDING.md` §1, `homebrain-architecture.md` §3 and §5, `music-assistant-audio-architecture.md` and `local-music-architecture.md` §1–§6 still describe `sda` as mounted, the host Plex as the media server, a host-local music library, and about 39 GB free on the host SSD (about 15 GB at the last probe). **Not corrected here** (`ONBOARDING.md` is a locked file, `BACKLOG.md` §9). **Now tracked as `INF-15`** (D7, §15) | [Repo] vs [Probe] |
| **No recorded backup of NAS-hosted app state** | *arr databases and configuration, the NAS Plex metadata, and Container Manager definitions have no documented backup or restore. The off-host encrypted HA backups that the `INF-09` exporter plan names as its prerequisite are recorded there as "in progress"; their current state is not recorded. **`INF-14` (2026-12-08): no backup package installed, no working backup task, no manual backups; no independent NAS backup found. The off-host HA backups were not part of the DSM check** | [Owner DSM 2026-12-08] NAS; [Unverified] HA backups; [Repo] `plans/2026-09-06-inf-09-ha-managed-state-exporter-plan.md` (header) |
| **Secrets** | *arr and SABnzbd API keys exist and must stay out of the repo and of any configuration-as-code | [Repo] `2026-07-06-rq-03` §7 (Lidarr key, 0600, never in repo); repo-root `CLAUDE.md` secrets rule |

---

## 5. Candidate architectural directions

**All candidates. None is selected.** Each lists what the review found that discovery must weigh.
The owner confirmed on 2026-12-07 that **Plex, Jellyfin, Tailscale, WireGuard and application
placement remain discovery candidates**, not approved decisions. Every candidate must satisfy the
constraints in §6.1.

### 5.1 Storage layer — candidate: keep the Synology NAS as primary persistent storage

Possible responsibilities: media libraries, download staging and completed downloads, personal and
shared files, surveillance storage, application backup storage, and NAS-native services where
appropriate.

*Review notes:* this is largely **already true** for media (C3, C10). Open points: the redundancy
layout (C7); free capacity; whether the NAS should also stay an **app host** given the kernel limit
(§4.3); and where off-box backups of the NAS itself go.

### 5.2 Compute and application layer — candidate: a general-purpose application host

Candidate workloads: Plex, Jellyfin, the *arr suite, the download clients, supporting media services,
custom application services, AI and home-automation integrations.

*Review notes:*
- **Which host is open.** The Dell is the obvious reuse candidate, but its OS is EOL, its SSD is
  nearly full, and its Haswell iGPU **may lack hardware HEVC decode** ([Unverified]: the Jellyfin
  hardware-selection page does not name Haswell; confirm from Intel's specifications and by benchmark). The NAS J4125 is generally listed with HEVC Quick Sync ([Unverified], same check).
- **Moving the *arr suite off the NAS is a migration, not a preservation** (C3). `MR-Inc3`
  (guarded acquire) is designed against Lidarr's current API address. Lidarr's import webhook
  posts to HA (`local-music-architecture.md` Phase 2), so its configuration travels with Lidarr.
- **The ceiling audio output is physical.** Replacing or reinstalling the compute host moves the
  speaker connection, Squeezelite and the NAT-NIC audio path with it. This coupling has to be part of
  the placement decision.
- Placement must rest on **measured** suitability, dependencies and availability needs.
- ⭐ **Owner's preferred direction (2026-12-22), not an approved plan:** the NAS for storage only; a
  separate host for processing and serving (Plex, Jellyfin, possibly the download clients). This
  answers the "NAS as app host" question in §5.1 in favour of moving apps off it. **Which host is
  still open**, and nothing is bought or moved. The evidence behind it is in §7.4 (2026-12-19 to
  2026-12-22).
  - **The Dell as it is today is not the preferred host for media.** It has 2.8 GB of memory
    available and an idle CPU, so it would be faster than the NAS. But it would put media work
    next to HAOS and the ceiling audio (K1), on an end-of-life OS without Docker, with 13 GB free
    on its SSD, and with no hardware HEVC decode (see above).
  - **Candidates to weigh:** a small dedicated media PC, kept separate from the HA and audio host;
    a modernised Dell (after `INF-13` and with K1 resolved); or more memory in the NAS as an interim
    step. The 4 GB module is the supported maximum per Synology ([Unverified]). The modern
    low-power Intel PCs (N100/N150 class) are listed with H.264/HEVC/AV1 hardware decode
    ([Unverified], same check as above).
  - **Not yet measured:** how much of the NAS load during downloads comes from SABnzbd's repair and
    unpack versus the media servers. If SABnzbd dominates, moving it gives the larger relief.

### 5.3 Home-automation layer — candidate: preserve HAOS and its isolation

Preserve the HAOS environment and its operational isolation. Assess whether it stays on its current
host, runs as an isolated VM on consolidated compute, or eventually moves to dedicated hardware.
Preserve Music Assistant, device integrations, voice and the custom control architecture.

*Review notes:* the Z-Wave coordinator (ZWA-2, on order, `RQ-06`) is planned as **USB passthrough
into this VM** (`runbooks/zwave-coordinator-enablement-path-a.md`). It is a second physical coupling
for the same reason as the audio output. The existing approval and live-gate rules
(`BACKLOG.md` §8 and §10) and HA's own backup practice (`haos-vm-deployment.md` §9) continue to
apply.

### 5.4 Connectivity layer — candidates

Tailscale; self-hosted WireGuard; the existing LAN; internal DNS and service discovery where useful;
fine-grained remote-access policy. **Prefer private connectivity over public exposure.**

*Review notes:* CGNAT status (§4.1) decides whether self-hosted WireGuard is reachable at all without
a relay. Tailscale's pricing page lists a free Personal plan (up to 6 users, non-commercial use; read
2026-12-07). Terms can change, so they are re-checked against the "no mandatory new subscription"
objective at discovery.

### 5.5 Application runtime — candidates

Linux LTS with Docker Compose and KVM; Proxmox; NAS-native hosting (Container Manager or Synology
packages); hybrid placement. **No runtime or hypervisor is selected.**

*Review notes:* today's runtime is already hybrid: libvirt on the Dell, SynoCommunity packages plus
Container Manager on the NAS. A runtime choice for the Dell also decides how HAOS, the USB
coordinator and the audio device are passed through.

### 5.6 Media server — candidate: Jellyfin alongside Plex

Jellyfin is a **discovery candidate**, evaluated alongside the live NAS Plex, not as its
replacement. Retiring Plex immediately is a non-goal (§12). The intake's motivation, remote playback without a
new subscription, rests on Plex's remote-streaming terms; those changed in 2025 per public reporting (**[Unverified]**: no source was checked in this review)
and must be **re-verified** during discovery rather than assumed.

**Implemented 2026-12-09 and validated by the owner:**
- Jellyfin runs on the Synology as the native SynoCommunity package, alongside Plex.
- Remote access is over Tailscale on the NAS; the tailnet policy allows only TCP 8096.
- Remote playback works on an Android phone; DSM and Plex are not reachable over Tailscale.
- No new hardware or subscription.

Plex stays until Jellyfin has proven itself in household use. Details are in `CHANGELOG.md` (2026-12-09).

---

## 6. Architectural principles

Unchanged from the intake.

1. Separate compute, storage and connectivity responsibilities.
2. Prefer independently replaceable components.
3. Prefer open standards and open-source software.
4. Preserve working services until replacements are validated.
5. Treat infrastructure changes as incremental and reversible.
6. Keep application databases and latency-sensitive state local where appropriate.
7. Standardize media paths, identities and filesystem permissions.
8. Protect essential home automation from experimental workloads.
9. Adopt configuration as code where it improves reproducibility.
10. Protect credentials, API keys and other secrets.
11. Design for backup and verified recovery.
12. Minimize operational complexity and unnecessary dependencies.
13. Measure performance and energy consumption before purchasing hardware.
14. Avoid infrastructure technologies without demonstrated value.

### 6.1 Architectural constraints (owner-confirmed 2026-12-07)

These are **constraints on every candidate**, not a decision to keep the Dell. A candidate that cannot
meet them is not viable until the constraint is re-decided by the owner.

| # | Constraint | What any candidate must provide | Evidence |
|---|---|---|---|
| K1 | **Ceiling-zone audio is physically wired to the Dell.** Squeezelite on the host drives the ceiling speakers through the host's analog output (ALSA `hw:1,0`); MA reaches it over the host↔VM NAT NIC | Before the Dell is replaced, reinstalled or retired, an equivalent physical audio path to the ceiling speakers, with the playback, ducking and announcement behaviour validated, or an owner-approved alternative | [Repo] `music-assistant-audio-architecture.md` §13, `ONBOARDING.md` |
| K2 | **The planned Z-Wave coordinator (ZWA-2, on order per `BACKLOG.md` `RQ-06`) attaches to the Dell by USB.** Path A (USB passthrough into the HAOS VM) is preferred; Path B (host-side Z-Wave JS reached over the network) is the fallback; the path is finalized at the gated install. Smoke/CO alerting (`SA-03`) depends on it | Whichever host runs HA must support Path A or Path B reliably, or the coordinator's placement must be re-decided under `RQ-06`. A move must not weaken `SA-03` | [Repo] `2026-07-01-rq-06-z-wave-coordinator-decision.md` §12, `runbooks/zwave-coordinator-enablement-path-a.md`, `BACKLOG.md` `RQ-06` row |

---

## 7. Preliminary research

These findings support further discovery. **They do not authorize an architectural selection.**

### 7.1 Official and vendor guidance (listed in §16; pages read 2026-12-07, results per item)

- **Jellyfin storage guidance** (verified): keep the Jellyfin database on local storage, not a network
  share; network media shares are supported when mounted directly in the OS.
- **Jellyfin hardware selection** (partly verified): HEVC 10-bit decode is the key capability to look
  for, and Intel 10th-gen and older iGPUs are losing QSV support on Linux. The page does **not** say
  which older generations lack HEVC; the Haswell point in §5.2 is unverified.
- **Servarr wiki, Docker guide** (**not verified**: the page returned no content on 2026-12-07): one
  consistent root path across the download client and the *arr apps, so imports can be hardlinks or
  atomic moves instead of copies. TRaSH's home page describes hardlink guidance (§7.2); its subpages were not read.
- **Home Assistant installation** (verified): HAOS in a VM is a documented install method. Keeping it
  isolated from other workloads is this review's reasoning, not the page's.
- **Home Assistant backups** (verified): backups restore onto a new device or the current system;
  storing a copy on another system, ideally off-site, and on network storage is documented.
- **Tailscale / WireGuard** (verified): a mesh overlay with identity-based access control; WireGuard is
  a VPN.
- **Proxmox** (verified): manages VMs and containers. USB and PCI passthrough wiki pages exist (the USB
  page was last edited in 2016 and may be dated).

### 7.2 Community guidance (widely used, not official)

- **TRaSH Guides** (site read; subpages not read): a community-maintained reference for *arr folder structure, hardlinks and
  quality profiles. It aligns with the Servarr path guidance, but it is not vendor documentation.

### 7.3 Anecdotal community experience (not evidence for this environment)

- Two r/selfhosted threads (§16) discuss running Jellyfin and the *arr stack on Proxmox versus a NAS,
  and services on the NAS versus a dedicated server. **They were not opened during this review.**
  Treat them as idea sources only.

### 7.4 Local evidence (this environment)

- The NAS **already** runs the *arr suite, the download clients and the live Plex. Separating
  storage from compute is not hypothetical here; it partly happened, one component decision at a time.
- The NAS kernel blocks some containers (§4.3).
- The music library was planned on the host and then pivoted to the NAS before the host copy held
  any content (`local-music-architecture.md` *Implementation log*): Lidarr wrote straight to the NAS,
  and MA only needed a new SMB provider. A real migration of populated state has not been exercised.
- Host↔VM networking on the Dell needed a NAT-NIC workaround, because macvtap isolates the host from
  the guest (`music-assistant-audio-architecture.md`). Host modernization would allow a clean bridge
  (`music-assistant-audio-architecture.md` §15).
- **Jellyfin on the 2 GB NAS (2026-12-19 to 2026-12-22, [Probe]; detail in `CHANGELOG.md`):**
  - Memory is the limit. A warm Jellyfin answers home-screen requests in 0.05–0.7 s; the first
    request after idle takes 1.3–3 s, and clients have timed out on it.
  - Jellyfin's database size matters on this hardware. With a 106,159-photo library, the
    first *Continue Watching* request took 20.7 s and nightly scans were cancelled at their limit.
    With the photo library removed it took 1.3 s, and the scan finished in 37 minutes.
  - Plex on the same NAS loads and plays fine (owner, 2026-12-22). That Jellyfin's .NET runtime
    needs more memory than Plex is the likely reason, but it is not measured ([Unverified]).
  - The Dell (read-only, 2026-12-22): 2.8 GB available, load 0.1 on 8 threads, 13 GB free on the
    root SSD, Ubuntu 16.04.

### 7.5 Risks named in the intake (retained)

NAS mount failures and wrong permissions; excessive network and disk I/O; incompatible media paths;
hardware transcoding limits; a compute-host failure taking down several services; higher electricity
use; configuration or metadata loss during migration; complexity out of proportion to household
needs. See §9 for repo-specific additions.

---

## 8. Overlaps, dependencies and existing commitments

| Backlog item | Relationship to INI-001 |
|---|---|
| `INF-05` HAOS upgrade / host modernization (blocked: backups) | **Direct overlap.** Host modernization is the compute-layer question. INI-001 discovery should **feed** `INF-05` rather than duplicate it |
| `INF-06` Lidarr auto-sync · Beets · Plex Music add | **Partly done, partly stale.** Lidarr auto-sync shipped 2026-06-27 (`local-music-architecture.md` Phase 2); the row's `host-live` framing predates the NAS pivot. Beets and the Plex Music library remain open. Reconcile during discovery |
| `INF-07` Companion (PCL) backup target (local-only) | Overlaps on backup target selection. INI-001 widens the scope to NAS app state and HA backups |
| `INF-08` UPS + NUT resilience | Dependency: power resilience for whichever host is chosen, plus the ONT and hub |
| `MR-07` Provider / metadata / Plex cleanup | Overlap: Plex instance consolidation and the orphaned host Plex |
| `MR-Inc3` Acquire via Lidarr (guarded) | **Constraint:** binds to Lidarr's location and API. Any *arr move must carry it |
| `RQ-03` Music-source decision (decided) | **Existing commitment:** local-first; Soulseek (Soularr + slskd) on the Synology Container Manager |
| `RQ-06` Z-Wave coordinator (ZWA-2 on order) | Physical coupling to the HA host (USB passthrough, Path A) |
| `HA-04` cameras / `SA-05` camera detection | Overlap on surveillance storage and camera placement |
| `SA-03` / `SA-04` safety alerting | Constraint: once these ship, the HA host's availability matters for life-safety (`SA-03`, smoke/CO) and property (`SA-04`, water/leak). Platform changes must not weaken them |
| Gate register (`BACKLOG.md` §10) | INI-001 neither holds nor requests the live gate |
| `INF-13` data preservation, failing host disk (P0, new 2026-12-07) | **Split out, and not dependent on INI-001.** Since `INF-13` A1 was approved (2026-12-07), no other work (INI-001 discovery, platform work, `INF-05`) may use, wipe or repurpose `sda` until `INF-13` is done or closed by the owner (`INF-13` §8.1) |
| `INF-14` NAS redundancy + backup coverage (new 2026-12-07) | **Carved out of §10.1 and §10.6** so it can run before INI-001 discovery is authorized. Its findings answer §10.7 Q1 and feed `INF-13`, `INF-05` and `INF-07` without taking over their scope |
| `INF-15` documentation debt (new 2026-12-07) | Carries the doc drift in §4.3 (D7) |
| `INF-09` HA managed-state exporter (exists, no backlog row) | Change control for HA, explicitly **not** disaster recovery; its plan names off-host HA backups as a prerequisite. Relevant to §10.6 |

---

## 9. Risks (additions to §7.5)

| Risk | Note |
|---|---|
| Irrecoverable personal data on the failing disk | Highest time-sensitivity of anything here. Image the disk before any repair or re-use. Tracked as `INF-13`, outside this initiative, so it is not delayed by it |
| NAS is a single point of failure for storage **and** media apps | Worse: both volumes are non-redundant and no backup exists (`INF-14`, 2026-12-08) |
| Physical I/O couplings (ceiling audio, USB coordinator) | Limit where HA, the resolver and Squeezelite can run |
| Breaking the voice and media path | The resolver, MA, Squeezelite and the HA scripts are live and tightly integrated (`ONBOARDING.md`). Any move needs the gate |
| Doc drift misleading future work | Readers of `ONBOARDING.md` will assume the host Plex and library still work |
| Over-engineering | One household administrator (§11); avoid platforms whose upkeep exceeds their value (principle 14) |

---

## 10. Discovery scope

Unresolved questions stay here and are **not** answered by this document. **Discovery is deferred
until the owner explicitly authorizes it (2026-12-07).** Once authorized, it is read-only until the
owner approves otherwise, and any SSH or host access needs separate, explicit approval. The NAS
redundancy and backup-coverage questions in §10.1 and §10.6 are carved out into `INF-14`, which may
run first.

### 10.1 Hardware and network inventory
- Confirm CPU, RAM, GPU and storage specifications for both machines (Dell form factor; NAS RAM).
- ~~Confirm NAS disk models, capacity, **RAID/SHR layout** and free space (C7).~~ Answered by `INF-14` (2026-12-08).
- Document the physical and logical network topology.
- Identify public IP vs **CGNAT**, and router and hub capabilities.
- Measure resource use and **energy consumption** of both machines.

### 10.2 Application and dependency inventory
- Identify every running application, version and deployment mechanism (SynoCommunity package vs
  Container Manager vs host systemd vs HAOS add-on).
- Document dependencies, ports and addresses.
- Identify persistent state, configuration and backup locations for each service.
- Document NZBGeek, Usenet, torrent and *arr integrations, including which apps use which indexers
  (C4).
- Document Home Assistant, Music Assistant and custom application dependencies, including the
  physical couplings (§9).
- Identify unsupported or outdated components (host OS, legacy HA Core, host Plex, MA version).
- Confirm whether **Synology Surveillance Station** is in use (C8).

### 10.3 Media architecture
- Evaluate Jellyfin alongside Plex.
- Benchmark direct playback and transcoding on candidate hardware (Haswell vs J4125).
- Verify television, smartphone and tablet compatibility.
- Assess Plex consolidation (two instances today), migration options and metadata preservation.
- Evaluate the download, extraction and import paths, including hardlink feasibility across the
  current share and volume layout.
- Evaluate NFS vs SMB. `local-music-architecture.md` §4 recommended SMB for a Windows plus MA consumer
  set; re-check that under a new compute host.
- Preserve the existing music library and metadata workflows (FLAC with embedded tags).
- Re-verify Plex's remote-streaming terms (§5.6).

### 10.4 Platform architecture
- Compare Linux-based hosting, Proxmox and NAS-native hosting, including the NAS kernel limit.
- Evaluate containers vs virtual machines.
- Define workload isolation and resource allocation.
- Assess configuration portability (and how secrets stay out of configuration as code).
- Evaluate startup ordering and network-storage availability. Prior art: the resolver's cold-boot
  bind race (`plans/2026-07-01-command-bind-retry-bugfix.md`) and the never-in-fstab NAS mount.
- Set minimum monitoring requirements.

### 10.5 Security and remote access
- Compare Tailscale and WireGuard, including CGNAT and plan terms.
- Define per-service access permissions.
- Assess authentication, secrets management and network segmentation (the roadmap's VLAN intent).
- Validate remote client compatibility.
- Define secure administrative access.

### 10.6 Reliability and recovery
- Classify services by household criticality (safety alerting > voice and HA > media > experiments).
- Define acceptable recovery time and data loss for each class.
- Map failure domains and service dependencies.
- Set configuration and application backup requirements, including NAS app state.
- Validate restore procedures independently.

### 10.7 Questions carried open
1. Is the NAS volume layout redundant? (`INF-14`) **No** (2026-12-08).
2. Is the home connection behind CGNAT?
3. Which host should carry the ceiling audio output in the long run?
4. Should the NAS stay an app host, or become storage only?
5. Is Synology Surveillance Station part of the camera plan?
6. Does the household need remote streaming beyond what the NAS Plex offers today, and on what terms?
7. What does each machine draw at idle and under load?

---

## 11. Success criteria

- Authorized household users can stream media securely, locally and remotely.
- Core platform operation needs no mandatory new software subscription.
- Existing media libraries stay intact without unnecessary duplication.
- Existing Home Assistant and Music Assistant functionality is preserved.
- Media automation workflows keep working.
- Application configuration and persistent state can be restored.
- Compute hardware can be replaced without rebuilding media storage.
- Storage maintenance does not needlessly disrupt unrelated services.
- Essential home automation is isolated from experimental services.
- Infrastructure changes are documented and reproducible.
- Performance and power consumption are acceptable.
- One household administrator can manage the platform.

Quantitative thresholds will be set during discovery.

## 12. Non-goals

- Migrating every service indiscriminately.
- Retiring Plex immediately.
- Buying hardware before the feasibility assessment.
- Replacing the NAS without a demonstrated need.
- Introducing Kubernetes or distributed infrastructure without justification.
- Rebuilding the existing Home Assistant environment unnecessarily.
- Providing public or commercial hosting.
- Expanding into enterprise-grade infrastructure for its own sake.

## 13. Possible future extensions

Subject to separate prioritization: private family cloud services; document management; photo
management; local DNS and network services; password management; centralized monitoring; local AI
inference; more home-automation capabilities; development and experimental environments;
infrastructure automation and disaster recovery.

## 14. Lifecycle and governance

1. Initiative intake and preliminary benchmarking. **(This document covers the intake; no benchmarking has been done.)**
2. Current-state inventory.
3. Technical discovery and feasibility assessment.
4. Requirements definition.
5. Target architecture and architecture decisions (ADRs in `docs/homebrain/`, following the
   existing `*-adr.md` / `*-decision.md` convention).
6. Implementation and migration planning (`docs/homebrain/plans/`).
7. Incremental implementation, one backlog item at a time, each claiming the live gate
   (`BACKLOG.md` §10) when it touches a live system.
8. Validation and operational handover (`CHANGELOG.md`, `ONBOARDING.md` updated at merge).
9. Continuous improvement.

Steps 2–3 are read-only. Any SSH or host access during them needs separate, explicit approval.
Implementation work is split into ordinary backlog items in the track that owns it (`INF`, `MR`,
`HA`); INI-001 stays the umbrella that records the target and the decisions.

## 15. Decisions requiring owner approval

| # | Decision | Why it is the owner's | Outcome, 2026-12-07 |
|---|---|---|---|
| D1 | **Priority** for INI-001 (intake: TBD; backlog: `later`) | Competes with `SA-03` and the other live work | **Decided:** INF classification accepted; status and priority stay `later` |
| D2 | **Start discovery** (stages 2–3), and whether read-only SSH and NAS inspection are allowed for it | Access to live systems needs approval | **Deferred** until explicitly authorized. The NAS redundancy and backup questions were split out as `INF-14`, which needs its own read-only approval |
| D3 | **Fold `INF-05` into INI-001** or keep them separate and cross-linked | Changes backlog ownership | **Kept separate and cross-referenced.** `INF-05`'s scope and governance are unchanged |
| D4 | **Reconcile `INF-06`** (superseded host framing) | Backlog change | **Open.** `INF-06`'s scope is preserved as is; reconciling it stays a candidate for discovery, or for `INF-15` if the owner chooses |
| D5 | **Remote-access requirement:** who needs remote streaming, from which devices | Household policy | **Open**, in discovery scope (Tailscale and WireGuard stay candidates) |
| D6 | **Register a data-recovery item** for the failing host disk (image first, then decide) | Personal data at risk; independent of this initiative and more urgent | **Decided:** registered as `INF-13`, P0. Definition only; no disk access or recovery until its own approvals (A1–A5) |
| D7 | **Correct the documentation drift** in `ONBOARDING.md` and the architecture docs (§4.3) | `ONBOARDING.md` is a locked file | **Decided:** registered as documentation debt `INF-15`. The corrections themselves are not made yet |
| D8 | Any **purchase**, **migration**, **OS replacement** or **architecture selection** | Explicitly out of scope until discovery completes (decision status, top of this document) | **Unchanged:** still out of scope. A destination drive for `INF-13`, if one is needed, is a separate data-protection decision (`INF-13` §7 A2) |

New decisions created by the split, owned by those items rather than by INI-001: `INF-13` A1–A7
(including how it relates to the live gate held by `HA-08`), `INF-14` read-only NAS inspection, and
`INF-15` whether to write the probe facts as they stand or re-check them first.

---

## 16. References

Verification status of each page is given in §7.1 and §7.2. Pages were read on 2026-12-07.

**Official / vendor documentation**
- Jellyfin: https://jellyfin.org/
- Jellyfin storage: https://jellyfin.org/docs/general/administration/storage/
- Jellyfin hardware selection: https://jellyfin.org/docs/general/administration/hardware-selection/
- Home Assistant installation: https://www.home-assistant.io/installation/
- Home Assistant backups: https://www.home-assistant.io/common-tasks/general/backups/
- Servarr wiki, Docker guide: https://wiki.servarr.com/docker-guide (**not verified**: no content returned)
- Tailscale: https://tailscale.com/ · pricing: https://tailscale.com/pricing
- WireGuard: https://www.wireguard.com/
- Proxmox: https://www.proxmox.com/ · USB passthrough: https://pve.proxmox.com/wiki/USB_Devices_in_Virtual_Machines · PCI passthrough: https://pve.proxmox.com/wiki/PCI_Passthrough

**Community guidance (not official)**
- TRaSH Guides: https://trash-guides.info/

**Anecdotal community discussion (not opened; unverified, idea sources only)**
- Jellyfin and *arr stack on Proxmox or NAS: https://www.reddit.com/r/selfhosted/comments/1uoogix/jellyfin_arr_stack_run_on_proxmox_or_nas/
- Services on the NAS or a dedicated server: https://www.reddit.com/r/selfhosted/comments/1r7xe8b/run_services_on_nas_or_dedicated_server/

**Repository sources**
- `ONBOARDING.md` · `homebrain-architecture.md` · `haos-vm-deployment.md` · `migration-inventory.md`
- `music-assistant-audio-architecture.md` · `local-music-architecture.md`
- `2026-07-06-rq-03-music-source-decision.md` · `2026-07-01-rq-06-z-wave-coordinator-decision.md`
- `device-integration-architecture-roadmap.md` · `BACKLOG.md`
- `2026-12-07-inf-13-media-disk-data-preservation.md` · `plans/2026-09-06-inf-09-ha-managed-state-exporter-plan.md`
