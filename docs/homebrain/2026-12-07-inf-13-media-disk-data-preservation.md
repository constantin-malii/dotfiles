# INF-13 — Data Preservation for the Failing Host Media Disk (definition)

| Field | Value |
|---|---|
| **ID** | `INF-13` (`INF-10`–`INF-12` are already claimed on unmerged HA-08 branches; see `BACKLOG.md` INF note) |
| **Created** | 2026-12-07, by owner decision during the `INI-001` review (`INI-001` §15, D6) |
| **Track** | `INF`, Infrastructure / Operating Model |
| **Status** | `ready`. **A1 approved by the owner 2026-12-07** (§11); the protective rule (§8.1) is in effect. **Execution is not authorized**: A2, A3, A5, A6 and A7 are open, and the gate transfer (A4) awaits approval |
| **Priority** | `P0`, confirmed by the owner 2026-12-07. Execution planning is prioritized **independently of `INI-001`**. Time-sensitive: a failing disk can get worse every time it is read or powered on |
| **Type** | design now, then `host-live` when it is executed (in place, or by physically removing the disk) |
| **Live gate** | None held or requested. Execution needs the approvals in §7, including how the live gate is handled (§7.1) |
| **Depends on** | Nothing in `INI-001`. This item must **not** wait for platform discovery, a platform decision, or `INF-14` |

> ⛔ **Decision status.** This document defines the job. It does not authorize SSH, mounting,
> imaging, repair, reboot, physical removal, purchase, a gate transfer, or any other action on the live
> host, the NAS or the disk. **Approving this definition (A1) is not execution authorization.** Nobody
> touches `sda` until the owner has approved §7 A2–A5 (A1 was approved 2026-12-07).

---

## 1. Objective

Create a **verified, independent copy** of every file on the host media disk that has no other copy,
before the disk degrades further. Do it **without writing to the original disk**, so the original stays
available for a second attempt or for professional recovery.

Success is a recovered set of the unique files, present as **two checksum-verified copies on two
different physical devices**, with the gaps known and recorded. "Recovered" means verified as in §5.
Having copied the files is not enough, and identical copies do not prove the files were recovered
intact (§5.1).

## 2. What is known, and how reliably

| Fact | Status | Evidence |
|---|---|---|
| The disk is `sda` on the Dell host `homebrain`: 1.8 TB, ext3, used as the media HDD | Recorded, but the repo still describes it as mounted (doc drift, `INF-15`) | [Repo] `homebrain-architecture.md` §3; [Probe] 2026-09-27 |
| Per the repo, it held the Plex Movies, TV and Photo libraries, and `Music/` and `MusicStaging/` folders were created on it around 2026-06-25 | Recorded. Shapes the uniqueness check (V5) and the question of writes since then | [Repo] `local-music-architecture.md` (current state; *Implementation log*), `research-playback-lock.md` |
| It is presumably still installed, powered and spinning in the live host | **Unverified.** Matters because time powered on adds wear (constraint 3) | [Unverified] |
| It has been **unmounted since about 2026-06-30** | Probe finding | [Probe] 2026-09-27 |
| Kernel logs showed **unrecoverable read errors in the filesystem metadata area** | Probe finding. How far the damage extends is unknown | [Probe] 2026-09-27 |
| **About 480 photos (about 6 GB)** appear to exist only on this disk | **Reported finding, to be verified** | [Probe] 2026-09-27 |
| **One personal video library of about 77 GB** appears to exist only on this disk | **Reported finding, to be verified** | [Probe] 2026-09-27 |
| "Everything else checked has a NAS copy" | **Not proven complete.** The comparison was a spot check, not a hash-level reconciliation | [Probe] 2026-09-27 |
| VM or HA image backups may have been stored on this disk at some point | **Unknown.** `haos-vm-deployment.md` names "the media HDD" as a place for image backups if there was room. `homebrain-architecture.md` records the disk as 94 % full and intentionally not used for VMs, which makes this less likely but does not rule it out | [Repo] `haos-vm-deployment.md` §9 (B, note); `homebrain-architecture.md` §3, §12 |
| The exact device size in bytes | **Unknown.** "1.8 TB" in the repo is a binary figure (TiB); a nominal 2 TB drive is about 2.0 TB decimal | [Repo] `homebrain-architecture.md` §3; [Unverified] exact size |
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
   read-only mount is not safe here: `mount(8)` and the kernel ext4 documentation both state that
   ext3/ext4 **replay the journal on a dirty filesystem even when mounted read-only**, and name
   `ro,noload`, or a read-only block device, as the way to prevent that. The method should not mount
   the original at all.
2. **Image first, then work on the copy.** Take a whole-device image with a tool built for failing
   media, one that copies the readable areas first, records the unreadable ones in a map file, and can
   resume from that map. GNU `ddrescue` with a mapfile is the usual example: its manual (1.30, read
   2026-12-07) confirms an interrupted rescue resumes from the mapfile. The execution plan chooses the
   method (§7 A5, §12).
3. **No unnecessary reads of the source disk.** Every read is wear on a failing disk.
   - Take the exact size from device metadata, not by reading the disk.
   - No browsing, listing, mounting or file-level copying from the original, before or after imaging.
   - No full-surface scan or long self-test before the image exists: it reads the whole disk and keeps
     none of the data.
   - Plan one imaging session with a bounded number of passes, resumable from the map file, rather
     than repeated attempts.
   - Once the image exists, every later step (inventory, repair, hashing, carving) uses the image, never
     the disk.
4. **No filesystem repair except on a working copy.** Any `fsck` or file carving runs on a **copy of
   the image**, never on the original and never on the preserved image (constraint 11).
5. **Destination capacity from the exact source size.** Each destination for the image must hold the
   full device size in bytes as reported by the device (§2), plus the map file, plus room for a working
   copy and the extracted files where those go to the same place. Do not size from "1.8 TB" or "2 TB".
   The host SSD (about 15 GB free at the last probe) cannot hold the image, and neither can the source
   disk. **`INF-14` (2026-12-08):** neither NAS volume can hold the image (Volume 1 397.7 GB free,
   Volume 2 246.7 GB free), and both are single-disk volumes without redundancy.
   If the NAS is used, checking its free capacity is part of this item and does not wait for `INF-14`.
   That check is read-only NAS access, so it needs owner approval or is done by the owner (A2).
6. **Two independent physical destinations.** A single copy on a volume whose redundancy is unverified
   does not count as preserved. The two copies of the recovered unique files must be on **different
   physical devices**: two folders, two volumes or two disks inside one NAS enclosure do not count as
   independent unless `INF-14` shows they are on separate disks, and even then they share the enclosure's
   failure modes. At least one copy should be outside the NAS enclosure.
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
10. **Independent of `INI-001`.** This item does not depend on platform discovery. The protective rule
    on `sda` (§8.1) applies to other work, never to this item's own approved steps.
11. **Preserve the image and its map file.** The map file is part of the deliverable, not a by-product:
    it records which areas were read and which were not, and it is what makes a later resumed or
    professional attempt possible.
    - Keep the image and its final map file together. Record a checksum of each when imaging ends.
    - Keep the preserved image read-only. All repair and carving uses a separate working copy.
    - Never delete or overwrite the image or map file to make room for extraction.
    - Keep both at least until the owner decides A7, and in any case until V7 has passed.

## 5. Recovery verification requirements

The item is done only when every check below passes **and** the owner signs off.

| # | Check | Pass condition |
|---|---|---|
| V1 | **Image completeness** | The map file reports the share of the device rescued and the size and location of unreadable areas. These figures are recorded |
| V2 | **Image integrity** | Checksums of the image and the map file are recorded when imaging ends and re-verified after every copy or move |
| V3 | **Filesystem readable from the image** | The image's filesystem opens through a read-only loop device with `ro,noload`, or from a working copy of the image. A plain read-only mount would replay the journal **into the image** and break V2. The kernel ext4 documentation warns that skipping journal replay can leave inconsistencies; record that limitation in V4. Any repair runs on a working copy (constraint 4) |
| V4 | **Reconciliation with the reported findings** | Counts and total sizes of the recovered photos and the video library are compared with "about 480 photos, about 6 GB" and "about 77 GB". Any difference is explained, not glossed over |
| V5 | **Uniqueness, by content** | Recovered files are compared with the NAS **by hash, not by name**, to establish which files truly have no other copy. Recorded as counts and sizes |
| V6 | **Files intact** | Files whose data overlaps the unreadable areas in the map are identified and counted. The owner opens a sample of the remaining recovered files. Damaged or unreadable files are counted, and their list kept privately |
| V7 | **Two independent copies** | The unique set exists on two different physical devices (constraint 6), and both copies match the recorded checksums |
| V8 | **Record** | A `CHANGELOG.md` entry at merge states what was done, the V1 and V4–V7 figures, and where the copies are by device, with no personal content |

### 5.1 Copy integrity is not recovery success

Two different things are being proved, and passing one says nothing about the other.

- **Copy integrity** (V2, V7): checksums prove each copy is identical to what was read from the disk.
  A file that was read damaged is copied damaged, with matching checksums on every device.
- **Recovery success** (V1, V4, V5, V6): evidence that the files read are the original files, intact.
  For the unique files there is no reference copy to compare against, so the evidence is indirect: the
  share of the device rescued, whether a file's data falls in an unreadable area, reconciliation with
  the reported counts, and the owner opening files.

Reports must state both, separately. "All copies verified" must never be presented as "all files
recovered".

## 6. Done definition

V1–V7 pass, V8 is written, and the owner has signed off. Only then may the original disk be considered
for wiping, reuse or disposal, and that is a separate owner decision (§7 A7).

The item can also be **closed without success** by an explicit owner decision, for example after
professional recovery is declined (§6.1). That closure is recorded the same way as V8.

### 6.1 Stopping conditions and professional-recovery escalation

The execution plan sets the exact thresholds (§12). These conditions apply whatever the thresholds are.
On any of them, **stop reading the disk, leave it powered down if it was being imaged off-host, keep the
partial image and map file, and report to the owner.** Do not retry, reseat, freeze, open or "try one
more pass" without a new owner decision.

| # | Stop when | Why |
|---|---|---|
| S1 | The disk stops responding, drops off the bus, resets repeatedly, or makes mechanical noises such as clicking | Signs of physical failure, where more power-on time can destroy what is left |
| S2 | The read-error rate rises from one pass to the next, or the drive's own error counters grow during imaging | The disk is degrading under the read load |
| S3 | The pass or time budget in the plan is used up | Bounded reads (constraint 3) |
| S4 | Any step would write to the original, or repair the preserved image | Constraints 1, 4 and 11 |
| S5 | The destination reports errors or runs short of space | Do not switch to an improvised destination mid-run |
| S6 | The live-system impact exceeds what was approved (in-place imaging degrading HA, voice or the VM) | A3/A4 approved a bounded impact |

**Escalation to professional recovery (A6)** is considered when S1 occurs, when the disk is not
detected at all, or when the plan's first pass leaves the areas holding the target data substantially
unreadable. Professional recovery works best on a disk that has not been stressed further, which is why
the stop is immediate. The partial image and map file go with the disk if they are useful to the
provider. The decision is the owner's, on cost.

## 7. Approvals required before execution

| # | Approval | Notes |
|---|---|---|
| A1 | **This definition**: objective, constraints, verification, stopping conditions, plan requirements, and the protective rule in §8.1 | **Approved 2026-12-07** (§11). **It does not authorize any access or action** |
| A2 | **Destinations** for the image and for both copies of the unique files | After a capacity check against the exact source size (constraint 5). The capacity check is read-only NAS access and needs owner approval, or is done by the owner. If nothing has room, buying a destination drive is an owner decision. It is a **data-protection purchase**, separate from `INI-001`, whose non-goals rule out platform purchases |
| A3 | **Access method**: imaging in place on the live host, or removing the disk and imaging it on another machine | In place needs SSH and host access. Removal needs a host shutdown and the outage that comes with it |
| A4 | **Live-gate handling** | See §7.1. **Owner selected option A, a temporary transfer from `HA-08`, on 2026-12-07.** A read-only check of the live HA garage state is authorized to prepare it. The transfer itself still needs explicit approval |
| A5 | **An execution plan** under `docs/homebrain/plans/`, written and reviewed before anything runs | Must meet §12. The V5 hash comparison reads NAS personal shares: the plan names that access and applies constraint 8 |
| A6 | **Professional recovery**, if a stop condition or the first pass calls for it (§6.1) | A cost decision |
| A7 | **What happens to the original disk** after done or closure | Keep, wipe, or dispose |

### 7.1 Live-gate handling: assessment (no transfer made)

Executing this item is a host-live action. `BACKLOG.md` §8 allows **one** live gate at a time, as a hard
rule, and §10 records `HA-08` as the holder since 2026-09-29 (HA-live and exposure, no host change).

**What the repo shows about `HA-08`'s state** (from its unmerged branch
`homebrain/ha-08-garage-design` and its plan; not checked against the live HA instance):
- Stage 1 of 4 is recorded as done on 2026-09-30: garage helpers and notify/status scripts live, nothing
  exposed. The door command path was recorded as unreliable.
- Stage 2 (alerts) is the recorded next step. Before stage 3 (remote close), the operator is to
  re-decide remote close using the reliability data.
- The last commit on the branch, 2026-10-05, adds a door-opened notification and a cause log. **Whether
  that change was applied to the live HA is not recorded.**
- No later activity is recorded, and the branch is not merged, so the gate has been held for about two
  months.

**Option A — temporary gate transfer (preferred, as the owner asked).** Feasible on the repo evidence,
because `HA-08` appears to be paused at a stage boundary, and a transfer keeps the one-gate rule
intact. It needs, in order:
1. A **read-only** check of the live HA garage state, to confirm that no `HA-08` change is half-applied
   and to settle whether the 2026-10-05 change is live. This is live-system access and needs owner
   approval.
2. A **checkpoint record** for `HA-08`: what is live, its kill switch, its rollback, and the next stage.
   Its live pieces stay in place; they are configuration, not an operation in progress.
3. A PR updating the §10 register: holder `INF-13`, with `HA-08` recorded as **suspended at that
   checkpoint** and resuming when `INF-13` releases the gate.
4. Owner approval of that PR before any `INF-13` live step.

Risks of A:
- Whatever `HA-08` pieces are live (the stage-1 helpers and scripts; possibly the 2026-10-05 door-opened
  notification) are offline whenever HA is down. That happens
  during a host shutdown, if A3 chooses disk removal.
- Between them, `HA-08`'s unmerged branches edit `BACKLOG.md`, `CHANGELOG.md` and `ONBOARDING.md`, so the
  register edit may conflict with them at merge.
- If step 1 finds a half-applied change, `HA-08` first has to be brought to a clean stage boundary,
  which delays the transfer.

**Option B — wait for `HA-08` to finish and release.** No governance change. But `HA-08` has an open
operator decision (remote close) and no recorded activity since 2026-10-05, so the wait is
open-ended, and the disk keeps ageing in the meantime.

**Option C — an explicit owner override of the one-gate rule for `INF-13`.** Fastest. It breaks a rule
the backlog calls hard, and two live holders at once is the situation the rule exists to prevent. The
blast radii differ (HA configuration vs a host disk), but a host shutdown takes HA down regardless. If
chosen, record it in the §10 register by the claiming PR. Least preferred.

**Option D — `HA-08` releases the gate outright** and re-claims it later. Cleaner than C, heavier than A:
`HA-08` loses its place and has to re-claim through a new PR.

## 8. Relationship to other work

| Item | Relationship |
|---|---|
| `INI-001` modular home platform | **Separate, and not a dependency.** `INI-001` recorded the problem (C6, §4.3, §9). This item carries it. Platform discovery must not delay it |
| `INF-14` NAS redundancy and backup coverage | Informs where the copies can safely go and whether NAS disks count as independent (constraint 6). **Not a prerequisite.** The capacity check needed for A2 is done here. **Done 2026-12-08:** Volume 2 (its own drive) is the conditional copy-2 candidate; no volume holds the image (`2026-12-08-inf-14-nas-redundancy-backup-findings.md` §4) |
| `INF-05` HAOS upgrade / host modernization | Bound by the protective rule (§8.1). Scope otherwise unchanged |
| `INF-06` Lidarr auto-sync / Beets / Plex Music | Its older host-library framing pointed at this disk. No action on `sda` comes from it. Scope unchanged |
| `INF-07` companion backup target | Its target choice may reuse a destination chosen here. Scope unchanged |
| `INF-09` HA managed-state exporter | Change control, not a backup. Not a destination for this item |
| `HA-08` (gate holder) / `SA-03` | Gate handling in §7.1. Removing the disk means a host shutdown: HA, voice and ceiling audio go offline for that time. `SA-03` is not live yet, but would be affected once it is |
| `MR-07` provider / metadata / Plex cleanup | Removing the orphaned host Plex is work on the same host. Bound by the protective rule (§8.1). Scope otherwise unchanged |
| `INF-15` documentation debt | The repo still describes `sda` as mounted. Correcting that is `INF-15`'s job, not this item's |

### 8.1 Protective rule

**In effect since 2026-12-07**, when the owner approved A1:

> No item other than `INF-13` may use, wipe, reformat, repair or repurpose `sda` until `INF-13` is
> done (§6) or closed by the owner. `INF-13`'s own steps are governed by its approvals (A2–A7), not by
> this rule.

**Checked for circularity:**
- `INF-13` depends on no other item, and nothing it needs depends on `INF-13` finishing. In particular,
  the gate it needs (§7.1) is held by `HA-08`, which does not depend on `INF-13`.
- The rule restricts other items only. It cannot block an authorized recovery step: imaging, removing
  the disk for imaging, or handing it to a professional service.
- It cannot block forever. It lifts on done, or on an explicit owner closure (§6), after which A7
  decides the disk's fate.
- `INF-05` is blocked on backups, not on `INF-13`. The rule only adds that its work must leave `sda`
  alone. The same applies to `MR-07`.

## 9. References

**Official documentation** (checked 2026-12-07)
- `mount(8)`, the note under `-r` on journal replay and `ro,noload`: https://man7.org/linux/man-pages/man8/mount.8.html (**verified**: "ext3 and ext4 will replay the journal if the filesystem is dirty")
- Linux kernel ext4 documentation, `ro` and `norecovery`/`noload`: https://docs.kernel.org/admin-guide/ext4.html (**verified**: replay happens even when mounted read-only; skipping replay can leave inconsistencies)
- GNU `ddrescue` manual: https://www.gnu.org/software/ddrescue/manual/ddrescue_manual.html (**verified** on a later read, 2026-12-07: options `-d`, `-n`, `-r`, `-f`, and resuming from the mapfile)

**Repository sources**
- `2026-12-06-ini-001-modular-home-platform-initiative.md` (C6, §4.3, §9, §15)
- `2026-12-07-inf-13-a2-a3-recommendation.md` (recommendations for A2 and A3; not approved)
- `homebrain-architecture.md` §3, §5, §12 · `haos-vm-deployment.md` §9 · `local-music-architecture.md` · `BACKLOG.md` §8, §10
- `HA-08` state: branch `homebrain/ha-08-garage-design` (unmerged), `plans/2026-09-29-ha-08-garage-door-alerts-plan.md` on that branch

## 10. Open questions (for the execution plan, not answered here)

1. How much of the disk is readable at all? This is unknown until imaging starts.
2. Has anything been written to the disk since 2026-06-30?
3. Do copies of the photos or videos exist outside the home network?
4. Does the disk hold anything besides media, such as old VM images, HA backups or configuration?
5. If the image is badly incomplete, at what point does professional recovery become worth its cost?
6. Should the disk be spun down or disconnected until imaging starts? That is a host action and an owner decision (A3).

## 11. A1 approval request (for the owner)

**Approving A1 approves this document as the definition of the job:** §1 objective, §4 constraints,
§5 verification (including §5.1), §6 done and closure, §6.1 stopping conditions and escalation, §12
plan requirements, and the protective rule in §8.1.

**Approving A1 does not approve:** any access to the host, the NAS or the disk (SSH, DSM, physical);
destinations (A2); the access method (A3); any gate transfer, release or override (A4); the execution
plan (A5); professional recovery (A6); the disk's fate (A7); or any purchase.

**How it is recorded:** the owner states the approval. A follow-up PR changes `INF-13`'s next action
in `BACKLOG.md` to "A1 approved <date>; next A2–A5" and adds a dated line under this section. That PR
claims no gate.

> ✅ **A1 approved by the owner, 2026-12-07.** The protective rule (§8.1) takes effect. The owner
> restated that A1 does not authorize disk access, imaging, recovery, filesystem repair or any other
> execution, and added a requirement that the disk be identified by stable identifiers (§12 item 11).
> The approval and the protective rule apply from the owner's decision; this record registers them on
> `main` when its PR merges.

## 12. Requirements for the execution plan (A5)

The plan under `docs/homebrain/plans/` must, before it can be approved:
1. Name the imaging tool and confirm, against its own documentation, how it handles bad areas, the map
   file and resuming (constraint 2).
2. State how the exact source size is obtained from device metadata, and show each destination's free
   space against it (constraint 5).
3. Name the two physical destinations for the recovered files and why they are independent
   (constraint 6).
4. Give the exact read-only steps, in order, with the bounded pass and time budget (constraint 3).
5. Set numeric thresholds for S2, S3 and the escalation trigger in §6.1, and say who stops the run and
   how.
6. Describe how the image and map file are preserved and kept read-only, where working copies live, and
   when checksums are taken (constraint 11, V2).
7. Describe how V6 identifies the files whose data overlaps unreadable areas, using the image, not the
   disk.
8. Describe the live-system impact of the chosen access method and the gate handling (A3, A4, §7.1).
9. Apply the privacy rule to every report, log and command output (constraint 8).
10. Be reviewed before approval, as the repo's other plans are.
11. Identify the physical disk by **stable identifiers**: model, **serial number** and a persistent
    device path (for example `/dev/disk/by-id/...`), never by `/dev/sda` alone. Kernel device names
    can change between boots and when another disk is attached, which matters most if the disk is
    moved to another machine. Every step that reads the disk confirms the serial first, and the
    serial is recorded with the V1 figures. (Added by the owner with A1, 2026-12-07.)
