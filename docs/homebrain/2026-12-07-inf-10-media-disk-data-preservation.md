# INF-10 — Data Preservation for the Failing Host Media Disk (definition)

| Field | Value |
|---|---|
| **ID** | `INF-10` |
| **Created** | 2026-12-07, by owner decision during the `INI-001` review (`INI-001` §15, D6) |
| **Track** | `INF`, Infrastructure / Operating Model |
| **Status** | `ready`: the definition is written. **Execution is not authorized** |
| **Priority** | `P0`. Time-sensitive: a failing disk can get worse every time it is read or powered on |
| **Type** | design now, then `host-live` when it is executed (in place, or by physically removing the disk) |
| **Live gate** | None held or requested. Execution needs the approvals in §7, including how the live gate is handled |
| **Depends on** | Nothing in `INI-001`. This item must **not** wait for platform discovery, a platform decision, or `INF-11` |

> ⛔ **Decision status.** This document defines the job. It does not authorize SSH, mounting,
> imaging, repair, reboot, physical removal, purchase, or any other action on the live host or the
> disk. Nobody touches `sda` until the owner has approved §7 A1–A5.

---

## 1. Objective

Create a **verified, independent copy** of every file on the host media disk that has no other copy,
before the disk degrades further. Do it **without writing to the original disk**, so the original stays
available for a second attempt or for professional recovery.

Success is a recovered set of the unique files, present as **two checksum-verified copies on two
different physical devices**, with the gaps known and recorded. "Recovered" means verified as in §5.
Having copied the files is not enough.

## 2. What is known, and how reliably

| Fact | Status | Evidence |
|---|---|---|
| The disk is `sda` on the Dell host `homebrain`: 1.8 TB, ext3, used as the media HDD | Recorded, but the repo still describes it as mounted (doc drift, `INF-12`) | [Repo] `homebrain-architecture.md` §3; [Probe] 2026-09-27 |
| Per the repo, it held the Plex Movies, TV and Photo libraries, and `Music/` and `MusicStaging/` folders were created on it around 2026-06-25 | Recorded. Shapes the uniqueness check (V5) and the question of writes since then | [Repo] `local-music-architecture.md` (current state; *Implementation log*), `research-playback-lock.md` |
| It is presumably still installed, powered and spinning in the live host | **Unverified.** Matters because time powered on adds wear (constraint 3) | [Unverified] |
| It has been **unmounted since about 2026-06-30** | Probe finding | [Probe] 2026-09-27 |
| Kernel logs showed **unrecoverable read errors in the filesystem metadata area** | Probe finding. How far the damage extends is unknown | [Probe] 2026-09-27 |
| **About 480 photos (about 6 GB)** appear to exist only on this disk | **Reported finding, to be verified** | [Probe] 2026-09-27 |
| **One personal video library of about 77 GB** appears to exist only on this disk | **Reported finding, to be verified** | [Probe] 2026-09-27 |
| "Everything else checked has a NAS copy" | **Not proven complete.** The comparison was a spot check, not a hash-level reconciliation | [Probe] 2026-09-27 |
| VM or HA image backups may have been stored on this disk at some point | **Unknown.** `haos-vm-deployment.md` names "the media HDD" as a place for image backups if there was room. `homebrain-architecture.md` records the disk as 94 % full and intentionally not used for VMs, which makes this less likely but does not rule it out | [Repo] `haos-vm-deployment.md` §9 (B, note); `homebrain-architecture.md` §3, §12 |
| Whether anything has been written to the disk since 2026-06-30 | Unknown | [Unverified] |
| Whether other copies exist off the home network (phones, old PCs, cloud accounts) | Unknown. Only the owner can answer this | [Unverified] |

Labels are the same as in `INI-001`: **[Repo]** = recorded in a committed doc; **[Probe]** = seen by a
read-only check and not yet in the repo docs; **[Unverified]** = assumed or unknown.

## 3. Scope

**In scope**
- The whole `sda` device, imaged whole rather than file by file. The metadata damage means a
  file-level copy could miss files or stall on the bad areas.
- Recovering files from that image, then reconciling them against the reported findings (§2) and the
  existing NAS copies.
- Writing the recovered unique files to two independent destinations.

**Out of scope** (each needs its own item or decision)
- Repairing, reformatting, reusing or disposing of the original disk (§7 A7).
- Choosing the long-term home of the recovered files beyond a safe destination: photo management and
  similar are `INI-001` future extensions.
- Cleaning up the orphaned host Plex (`MR-07`) or modernizing the host (`INF-05`).
- Any platform or architecture decision (`INI-001`).

## 4. Constraints

1. **No writes to the original disk.** No `fsck`, no repair tools, no read-write mount. Even a
   read-only mount is not safe here: `mount(8)` documents that ext3 and ext4 **replay the journal on a
   dirty filesystem even when mounted read-only**, and names `ro,noload`, or a read-only block device,
   as the way to prevent that. The method should not mount the original at all.
2. **Image first, then work on the copy.** Take a whole-device image with a tool built for failing
   media, one that copies the readable areas first, records the unreadable ones in a map, and can
   resume. GNU `ddrescue` with a mapfile is the reference example (§9). It is a **candidate method**:
   the execution plan (§7 A5) chooses the method.
3. **Limit stress on the disk.** Keep the time it is powered on and the number of passes low. Do not
   run a full-surface scan or long self-test before the image exists: that reads the whole disk and
   keeps none of the data.
4. **Never repair the only copy.** Any `fsck` or file carving runs on a **copy of the image**, never on
   the original and never on the single image.
5. **Destination capacity.** The image needs the full device size: the repo's "1.8 TB" is binary (TiB), and a 2 TB drive is about 2.0 TB decimal. Confirm the exact byte count before choosing a destination, and add room for the extracted files. The
   host SSD (about 15 GB free at the last probe) cannot hold it, and neither can the source disk. The
   NAS's free capacity and redundancy are **unknown** (`INI-001` C7; `INF-11` measures them). If the
   NAS is used, checking its free capacity is part of this item and does not wait for `INF-11`. That check
   is read-only NAS access, so it needs owner approval or is done by the owner (A2).
6. **Two independent copies before "done".** A single copy on a volume whose redundancy is unverified
   does not count as preserved. The two copies must sit on different physical devices.
7. **Live-system impact.** The host runs the HAOS VM, `mass-resolver` and the ceiling-zone Squeezelite.
   Imaging in place adds sustained disk I/O to a live host. Removing the disk and imaging it elsewhere
   means shutting the host down, so voice, HA and ceiling audio are offline for that time. **Neither
   option is chosen here** (§7 A3). Imaging in place to the NAS also sends about 2 TB over the host's
   single NIC (`eno1`), which carries the HAOS VM's LAN traffic too, and may need an imaging tool
   installed on the host, which is itself a host change.
8. **Privacy.** The files are personal photos and video. Nobody may view, list by filename, transcribe
   or copy their content into the repo, logs, tickets, PR text or an agent session. Reports carry
   **counts, sizes, checksums and percentages only**. Only the owner opens files to check them (§5 V6),
   and any per-file list stays in a private location outside the repo.
9. **Secrets.** If the disk turns out to hold credentials or configuration with keys, they are not
   printed or committed (`CLAUDE.md`).
10. **Independent of `INI-001`.** This item does not depend on platform discovery, and platform work
    must not use, wipe or repurpose `sda` before this item is done (§8).

## 5. Recovery verification requirements

The item is done only when every check below passes **and** the owner signs off.

| # | Check | Pass condition |
|---|---|---|
| V1 | **Image completeness** | The imaging tool's map reports the share of the device rescued and the size and location of unreadable areas. These figures are recorded |
| V2 | **Image integrity** | A checksum of the image is recorded when it is made and re-verified after every copy or move |
| V3 | **Filesystem readable from the image** | The image's filesystem opens through a read-only loop device with `ro,noload`, or from a copy of the image. A plain read-only mount would replay the journal **into the image** and break V2. A `noload` view of a dirty filesystem may be inconsistent; record that limitation in V4. Any repair runs on a copy of the image (constraint 4) |
| V4 | **Reconciliation with the reported findings** | Counts and total sizes of the recovered photos and the video library are compared with "about 480 photos, about 6 GB" and "about 77 GB". Any difference is explained, not glossed over |
| V5 | **Uniqueness, by content** | Recovered files are compared with the NAS **by hash, not by name**, to establish which files truly have no other copy. Recorded as counts and sizes |
| V6 | **Usability** | The owner opens a sample of the recovered files. Files that are damaged or unreadable are counted, and their list kept privately |
| V7 | **Two independent copies** | The unique set exists on two different physical devices, and both copies match the recorded checksums |
| V8 | **Record** | A `CHANGELOG.md` entry at merge states what was done, the V1 and V4–V7 figures, and where the copies are by device, with no personal content |

## 6. Done definition

V1–V7 pass, V8 is written, and the owner has signed off. Only then may the original disk be considered
for wiping, reuse or disposal, and that is a separate owner decision (§7 A7).

## 7. Approvals required before execution

| # | Approval | Notes |
|---|---|---|
| A1 | **This definition**: objective, constraints, verification | Approving it does not authorize access |
| A2 | **Destinations** for the image and for both copies of the unique files | After a capacity check. The capacity check is read-only NAS access and needs owner approval, or is done by the owner. If nothing has room, buying a destination drive is an owner decision. It is a **data-protection purchase**, separate from `INI-001`, whose non-goals rule out platform purchases |
| A3 | **Access method**: imaging in place on the live host, or removing the disk and imaging it on another machine | In place needs SSH and host access. Removal needs a host shutdown and the outage that comes with it |
| A4 | **Live-gate handling** | Execution is a host-live action, and `BACKLOG.md` §10 allows one live gate at a time. The gate is currently held by `HA-08` (HA-live and exposure, no host change). The owner decides whether `INF-10` waits for the gate, or explicitly overrides the §8 one-gate rule for this item, recorded in the §10 gate register by the claiming PR. This document does not change the gate rule |
| A5 | **An execution plan** under `docs/homebrain/plans/`, written and reviewed before anything runs | Names the tool, the exact read-only steps, the stop conditions and the fallback (§10). The V5 hash comparison reads NAS personal shares: the plan names that access and applies constraint 8 |
| A6 | **Fallback to professional recovery**, if the image comes back too incomplete | A cost decision |
| A7 | **What happens to the original disk** after done | Keep, wipe, or dispose |

## 8. Relationship to other work

| Item | Relationship |
|---|---|
| `INI-001` modular home platform | **Separate, and not a dependency.** `INI-001` recorded the problem (C6, §4.3, §9). This item carries it. Platform discovery must not delay it |
| `INF-11` NAS redundancy and backup coverage | Informs where the copies can safely go. **Not a prerequisite.** The capacity check needed for A2 is done here |
| `INF-05` HAOS upgrade / host modernization | Proposed protective constraint, effective once the owner approves A1: must not reuse, wipe or reinstall over `sda` until this item is done. Scope otherwise unchanged |
| `INF-06` Lidarr auto-sync / Beets / Plex Music | Its older host-library framing pointed at this disk. No action on `sda` comes from it. Scope unchanged |
| `INF-07` companion backup target | Its target choice may reuse a destination chosen here. Scope unchanged |
| `INF-09` HA managed-state exporter | Change control, not a backup. Not a destination for this item |
| `HA-08` (gate holder) / `SA-03` | Removing the disk means a host shutdown: HA, voice and ceiling audio go offline for that time (A3, A4). `SA-03` is not live yet, but would be affected once it is |
| `MR-07` provider / metadata / Plex cleanup | Removing the orphaned host Plex is work on the same host. Proposed protective constraint, effective once the owner approves A1: it must not touch `sda` until this item is done. Scope otherwise unchanged |
| `INF-12` documentation debt | The repo still describes `sda` as mounted. Correcting that is `INF-12`'s job, not this item's |

## 9. References

**Official documentation**
- GNU `ddrescue` manual: https://www.gnu.org/software/ddrescue/manual/ddrescue_manual.html
- `mount(8)`, the note on read-only mounts and journal replay: https://man7.org/linux/man-pages/man8/mount.8.html
- Linux kernel ext4 documentation, the `noload` option: https://docs.kernel.org/admin-guide/ext4.html

**Repository sources**
- `2026-12-06-ini-001-modular-home-platform-initiative.md` (C6, §4.3, §9, §15)
- `homebrain-architecture.md` §3, §5, §12 · `haos-vm-deployment.md` §9 · `local-music-architecture.md` · `BACKLOG.md` §8, §10

## 10. Open questions (for the execution plan, not answered here)

1. How much of the disk is readable at all? This is unknown until imaging starts.
2. Has anything been written to the disk since 2026-06-30?
3. Do copies of the photos or videos exist outside the home network?
4. Does the disk hold anything besides media, such as old VM images, HA backups or configuration?
5. If the image is badly incomplete, at what point does professional recovery become worth its cost?
6. Should the disk be spun down or disconnected until imaging starts? That is a host action and an owner decision (A3).
