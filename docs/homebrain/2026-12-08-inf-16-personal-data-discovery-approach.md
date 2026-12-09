# INF-16 — Personal Data Discovery Approach (2026-12-08)

| | |
|---|---|
| **Item** | `INF-16` independent backup of the irreplaceable data, phase 1: read-only discovery. Also answers `INF-13` V5 (are the failing disk's files copied elsewhere?) before any recovery or purchase decision |
| **Status** | Approach only. **Nothing here is approved to run.** Each step names the access it needs (§7) |
| **Owner clarification** | 2026-12-08, recorded in §1 |
| **Not authorized** | Purchases, backup setup or execution, moving/renaming/deleting/deduplicating files, changes to shared folders or application paths, disk recovery, any access to the failing disk, live configuration changes. `INI-001` stays deferred |

## 1. What must be protected (owner, 2026-12-08)

| Tier | Content | Treatment |
|---|---|---|
| **T1 — protect** | Personal and family photos; personal and family videos; personal documents where present | Discovery and backup in `INF-16` |
| **T2 — evaluate separately** | Home Assistant configuration and backups; custom application configuration; media-automation (*arr) configuration; other hard-to-rebuild application state | Small; sized and assessed in discovery, decided separately |
| **Excluded** | Downloaded movies and TV, replaceable music, download caches, other reproducible entertainment | Not backed up. Full NAS replication is not a requirement |

Owner's current understanding, **not measured**: about 600 GB of T1 data, spread over NAS Volume 1 and
Volume 2; some photos were moved from Volume 1 to Volume 2, and which files were moved, copied or
duplicated is unknown. A second desktop (planned future media/app host) reportedly has a 1 TB HDD and an
SSD; whether it holds copies is unknown. No spare 6 TB drive exists. No verified independent backup exists.

## 2. Evidence available now

| Evidence | What it gives | Label |
|---|---|---|
| NAS layout (`INF-14`): Volume 1 = 7 TB single disk, 397.7 GB free; Volume 2 = 884 GB single disk, 246.7 GB free; share names per volume | Where T1 data *can* be. Names alone say nothing about content | [Owner DSM 2026-12-08] |
| Reported failing-disk content: about 480 photos / about 6 GB and one personal video library of about 77 GB "only on this disk"; "everything else checked has a NAS copy" | A spot check, not hash-level. **How the 2026-09-27 probe reached these figures is not recorded in the repo** | [Probe] 2026-09-27 (`INF-13` definition §2) |
| **The orphaned host Plex's library database**, on the host's healthy SSD (`/dev/sdb1`), not on the failing disk: `com.plexapp.plugins.library.db`, 284 MB, plus four rolling Plex backups (2026-11-27 to 2026-12-06). The repo records the failing disk (`/media/MediaServerData`) as holding Plex's Movies, TV and Photo media; a later probe recorded the libraries as pointing at `/mnt/nas/...` | Possibly the best historical inventory of what was on the failing disk (paths, sizes, dates per media file), obtainable **without touching the failing disk**. Unverified: whether it still lists items under `/media/MediaServerData`, whether personal videos were ever in a Plex library, and whether it stores content hashes. D2 answers these first | [Host check 2026-12-08] file presence, size and filesystem only; content not read |
| Plex is still running on the host and writes this database daily | Plex can drop entries for missing media when it empties its trash; the evidence may erode | [Host check 2026-12-08]; erosion risk [Unverified] |
| HA backups: the `INF-09` exporter plan names off-host encrypted HA backups as a prerequisite, recorded as "in progress"; their current state is not recorded | T2 input | [Repo] `INI-001` §4; [Unverified] current state |

## 3. Discovery steps (read-only, in this order)

Every step reads metadata or file contents and writes reports **only to locations outside the scanned
storage**. Reports carry counts, sizes and checksums. File names stay in local manifests with the owner
and are never pasted into the repo, PRs or chat (`INF-13` privacy rule).

| # | Step | How | Output | Access (§7) |
|---|---|---|---|---|
| D0 | **Preserve the Plex evidence** | Copy the Plex database and its newest backup to a read-only folder on the host SSD (not the failing disk). Plex keeps running | A frozen copy dated 2026-12-xx | AP1 |
| D1 | **Size the candidate T1 locations** | Owner, in DSM File Station: *Properties* on each folder they consider personal (any share, both volumes). Size and file count only. Nothing installed | Table: volume, folder (owner's label), size, file count | none (owner) |
| D2 | **Historical failing-disk inventory** | Read the frozen Plex copy (Python `sqlite3`, read-only). First: which path roots it holds, and whether a usable content hash exists. Then: count and total size of photo and video items under the failing disk's path; per-item size and date. If it holds nothing under that path, D6 falls back to the reported figures and everything stays "unresolved" | Count/size totals; local manifest of (size, date, extension, Plex hash) | AP1 |
| D3 | **Healthy-storage inventory** | A read-only scan of the D1 folders over SMB with a read-only account: per file size, modified time, extension, and SHA-256 for photo/video/document extensions only. Excluded tiers are skipped | Local manifest; totals by tier and volume | AP2 |
| D4 | **Desktop inventory** | Owner runs a short read-only script on the desktop: drives, capacity, free space, health status, and the same scan as D3 on its folders | Capacity/health table; local manifest | AP3 |
| D5 | **Duplicates across healthy storage** | Compare D3 and D4 manifests by SHA-256 (identical content), never by name | Duplicate sets with sizes; true unique T1 total (estimate replaced by a measurement) | — (offline) |
| D6 | **Classify the failing-disk items** | Match D2 against D3/D4 by size, date and extension, and by Plex hash where present (§4) | Counts and sizes per class | — (offline) |
| D7 | **T2 sizing** | List T2 sources and sizes (HA backups on the NAS or elsewhere, *arr config folders, `docker`, custom app config). Sizes only; no credentials read | T2 size table | AP2 (same account, extra folders if the owner agrees) |

Everything after D4 runs on the manifests, offline, with no further access.

## 4. Classification of the reported failing-disk data

| Class | Rule |
|---|---|
| **Verified copy elsewhere** | Content proven identical: a content hash recorded for the failing-disk file (D2) equals one computed on healthy storage (D3/D4). Only possible where Plex stored a usable hash, and Plex's hash scheme must be confirmed first; otherwise needs the failing disk read (`INF-13`) |
| **Probable copy** | Same exact byte size **and** same date (EXIF or file date) and extension on healthy storage. Not proof |
| **Potentially unique** | In the historical inventory, no healthy-storage file of the same size and date |
| **Unresolved** | Not in any historical inventory (for example never indexed by Plex), or the inventory is ambiguous |

Matching file names never counts as identity. **Limit:** without reading the failing disk, most items can
reach "probable" at best. Discovery shrinks and sizes the problem; it cannot by itself prove the disk holds
nothing unique.

## 5. Backup candidates (for T1; T2 decided separately)

| Candidate | Fit | Notes |
|---|---|---|
| **Hyper Backup** (Synology, on the NAS) | Strong. Scheduled, versioned, deduplicated, integrity check, restore by file. Runs where the data is | Needs a package install (NAS change). Destinations include a local USB drive, another Synology, rsync servers and several clouds; confirm the DSM 7.4 list (an rsync or SMB target on the desktop, if supported) before design |
| **Restic** (open source, on the desktop) | Strong. Pulls from the NAS over SMB with a read-only account, writes an encrypted, deduplicated, versioned repository on the desktop HDD; `restic check --read-data` verifies | Needs a scheduler on the desktop; the desktop must be on at run time. Same tool can later add an off-site copy (object storage) |
| USB Copy, Synology Drive, Cloud Sync, plain file copies | **Not a backup on their own.** Mirroring or sync propagates deletions and corruption | USB Copy is installed (one disabled task); not recommended as the primary mechanism |

**Recommendation for design:** one automated, versioned backup of T1 to the desktop HDD (Restic, or
Hyper Backup if a desktop target is supported), plus an off-site copy later (3-2-1). Choose after D1/D4,
because both candidates need the same thing first: the measured T1 size and a healthy target disk.

## 6. Is the 1 TB HDD enough, and is anything to be bought?

| Condition | Answer |
|---|---|
| D4 shows the HDD healthy, and measured unique T1 (D5) **≤ about 600 GB** with that much free | Enough for an initial versioned backup with room for some history and growth. **No purchase** for `INF-16` phase 1 |
| Unique T1 is **600–850 GB**, or the HDD holds data that must stay | Fits only briefly; plan a larger target within months |
| Unique T1 **> about 850 GB**, or the HDD is unhealthy | Buy: a 2 TB external drive is the practical minimum for T1 with history |
| Off-site copy | Separate decision (cloud quota or a drive kept elsewhere); not needed to start |

`INF-13` is sized separately: a whole-disk image needs a destination larger than the failing disk
(about 2.0 TB decimal), so the 1 TB HDD cannot hold it. A 6 TB drive was sized for image plus work copy
(`2026-12-07-inf-13-a2-a3-recommendation.md`); whether a smaller drive is acceptable is an `INF-13`
decision after D6.

## 7. Access approvals needed

| # | Approval | Why | Least-privilege form |
|---|---|---|---|
| **AP1** | Read-only host step, plus one copy on the host SSD | D0 freeze and D2 read of the Plex database. The copy is a small write on the SSD; the failing disk is not touched (Plex data is on `/dev/sdb1`) | Existing SSH access; no `sudo` needed (the files are world-readable). Commands never reference the failing disk |
| **AP2** | A **read-only DSM account** for the T1 folders (and optionally the T2 folders) | D3, D7: hash files over SMB | Owner creates a dedicated user with read-only permission on the named folders only; no admin rights, no SSH on the NAS. The account is a NAS change made by the owner; its password is entered by the owner at run time and never stored in the repo |
| **AP3** | Owner runs the desktop script | D4 | No remote access to the desktop is requested |
| AP4 | Where scans run | D3 needs a machine on the LAN with the SMB share mounted read-only | Owner's choice: the desktop (preferred, no change to the live host) or this workstation |

No *arr, Plex or NAS admin credentials are needed or requested.

## 8. `INF-13` implications

- `INF-13` stays **P0** and the protective rule stays in force: no access to the failing disk.
- Discovery is the uniqueness check (V5) **moved before** recovery. If D6 shows the reported photos and
  video as probable copies, the case for urgency and for a large destination weakens. Proof still needs the
  disk read.
- **Current recommendation, unchanged:** if the failing disk is read at all, read it once, as a whole-disk
  image (metadata damage makes a file-by-file read riskier). Discovery may change *whether* and *when*
  that happens and how large the destination must be, not the method. Any change to the approved
  safeguards needs a written recommendation and explicit owner approval.

## 9. Recommended next actions

1. **Approve AP1 and run D0 soon**: the Plex database may be the only historical inventory of the failing
   disk, and it may erode while Plex runs.
2. Owner does **D1** (File Station sizes, no access needed) and **D4** (desktop script).
3. Approve **AP2** (read-only account) and **AP4** (where the scan runs); then D2, D3, D5–D7.
4. Decide from the measured numbers (§6): 1 TB HDD for the first backup or a purchase; `INF-13` destination
   size and timing.
5. Then design `INF-16`'s backup (§5).
