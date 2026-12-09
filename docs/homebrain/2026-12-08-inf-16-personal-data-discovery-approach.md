# INF-16 — Personal Data Discovery (2026-12-08)

| | |
|---|---|
| **Item** | `INF-16` phase 1: read-only discovery. Also answers `INF-13` V5 (are the failing disk's files copied elsewhere?) before any recovery or purchase decision |
| **Infrastructure** | Two machines only: the Synology DS224+ and the Dell OptiPlex 9020 host. No other desktop exists (owner, 2026-12-08) |
| **Authorized** | AP1 (Plex evidence, done §2), AP2/AP4 (read-only NAS discovery from the Dell, done §3), owner 2026-12-08 |
| **Not authorized** | Purchases, backup setup, moving/renaming/deleting/deduplicating files, account or permission changes, disk recovery, any access to the failing disk, live configuration changes |

## 1. Scope (owner, 2026-12-08)

| Tier | Content |
|---|---|
| **Protect** | Personal and family photos; personal videos; documents where present |
| **Evaluate separately** | Small, valuable application state: HA configuration and backups, *arr and custom app configuration |
| **Excluded** | Replaceable movies, TV, music, download caches. No full NAS replication |

Owner estimate, unmeasured: about 600 GB of personal data across both NAS volumes; some photos were moved
from Volume 1 to Volume 2, and what was moved, copied or duplicated is unknown.

## 2. Evidence

### 2.1 Healthy storage (verified 2026-12-08)

| Device | Capacity | Free | Notes |
|---|---|---|---|
| NAS Volume 1 (ST8000VN004, JBOD) | 7 TB | 397.7 GB (DSM warning) | `INF-14` |
| NAS Volume 2 (HDS721010KLA330, JBOD) | 884 GB | 246.7 GB | `INF-14`; never scrubbed |
| Dell SSD (Samsung SM841, 128 GB, `/`) | 110 GB | about 13.5 GB | Host check; OS, HAOS VM, Plex DB copies |
| Dell `sda` (WD2002FAEX, 2.0 TB) | — | — | The failing disk. Excluded from everything |

The owner's recollection of "a 1 TB HDD and an SSD" matches no device: the Dell has only the SSD and the
failing 2 TB disk, and the NAS's smaller drive is a 1 TB Hitachi (Volume 2).

### 2.2 Host Plex database (AP1, done 2026-12-08)

- **Preserved:** the four completed rolling backups (2026-11-27, -11-30, -12-03, -12-06), copied to
  `~/inf16-evidence/plex-db-2026-12-08/` on the SSD, read-only, with `SHA256SUMS`.
- **Live database not copied.** No consistent-copy tool is installed (Python 3.5 has no backup API; no
  `sqlite3` shell). The SQLite online backup API, called read-only through the system library (SQLite
  3.11), could not open the live WAL database (`SQLITE_CANTOPEN`), because this SQLite version needs
  write access to Plex's `-shm` file. Nothing was left behind. The 2026-12-06 backup is the newest copy.
- **Integrity:** `quick_check` ok on all four copies. `integrity_check` reports only entries in an index
  that uses Plex's own `naturalsort` collation, which is not available outside Plex (a placeholder was
  used), so those entries are expected.
- **No erosion:** all four copies hold the same 13,429 failing-disk entries (206 GB).

What it records under the failing disk's path (counts and sizes only):

| Plex library | Files | Size | Types | Plex dates |
|---|---|---|---|---|
| Photos | 13,399 | 42.7 GB | 13,106 JPEG, 126 CR2 raw, about 160 video clips | 2016–2022 |
| Other Videos | 10 | 86.7 GB | MP4, AVI | 2016–2021 |
| Library 10 | 20 | 76.8 GB | MKV, MP4, AVI | 2024 |

- Every entry has a 40-hex-character hash. Community analysis (Plex forum, 2025, not Plex documentation)
  describes it as a SHA-1 over the file size plus SHA-1s of the first and last 64 KiB, **not** the whole
  file. Not yet validated for this Plex version (1.18.8); no file it indexed is readable on healthy storage
  without NAS access (§3, D2). Even when validated, a match is a strong candidate, not proof of identity.
- Movies, TV and Training were indexed from `/mnt/nas/...`, not from the failing disk.
- The disk was recorded as 94 % full (about 1.7 TB). **About 1.5 TB of it is not in Plex** and cannot be
  assessed from this evidence.
- The 2026-09-27 report ("about 480 photos / 6 GB" and "a 77 GB personal video library" unique) is
  consistent in scale with a subset of the Photos library and with library 10 (76.8 GB). Which library the
  77 GB meant is for the owner to confirm.

## 3. NAS discovery results (2026-12-08, read-only, account `inf16-ro`)

Access:
- **Readable:** `Books`, `costeadata`, `docker`, `media`, `media2`, `Photos`, `sabnzbd-downloads`,
  `torrents`, `Vio Data`.
  - In `docker` and `Photos`, the top level was listable but no files were visible below it.
  - **`docker` was meant to be denied.** The share-level permission in effect grants this account at least
    list access, probably through a group. The owner sets `docker` to *No access* for `inf16-ro`, and a
    listing check confirms the denial.
- **Denied:** `camera`, `homes`, `PlexMediaServer`, `surveillance`.
- **Unknown, not empty:** a denied share or one with no visible files is not evidence of no personal data.
  Their contents are unknown.

No write test was made. Listings and per-file results stay on the Dell under `~/inf16-evidence/nas-2026-12-08/`
(mode 600). Figures here are decimal GB.

| Share (volume) | Size | Content by type |
|---|---|---|
| `media2` (V2), folder A | 459.0 GB | 108,796 photos (355.9 GB), 2,563 videos (91.8 GB) |
| `media2` (V2), folder B | 137.7 GB | 2,023 videos; size and count close to the host Plex "Training" library |
| `media2` (V2), folder C | 86.7 GB | 10 videos: the failing disk's "Other Videos" (below) |
| `Vio Data` (V1) | 17.0 GB | 298 videos (14.1 GB), other files |
| `costeadata` (V1) | 12.5 GB | about 50,000 small files, mostly non-media |
| `Books` (V1) | 26.1 GB | documents (20.5 GB), some audio and video |
| `media` (V1) | 6,934 GB | movies 4,512 GB, TV 2,324 GB, a private movies folder 86.2 GB (11 files), music 11.6 GB |
| `torrents` (V1) | 198.3 GB | completed 187.6 GB, incomplete 10.7 GB |
| `sabnzbd-downloads` (V1) | 13.8 GB | completed 4.8 GB, incomplete 9.0 GB |

Within the personal shares, files sharing a name and size add up to about 23.6 GB, mostly inside `media2`.
They are **not verified duplicates**, and no storage is assumed reclaimable from them.

**Plex hash validated.** The algorithm is SHA-1 over the decimal size plus the SHA-1s of the first and
last 64 KiB. It equals the stored hash for 8 of 8 files indexed by the host Plex 1.18.8 (13 MB to 8 GB,
from three libraries).

**Failing-disk entries against the NAS:**

| Plex library | Strong probable (size + sampled hash) | Weak probable (same size, hash differs) | No exact match on the readable shares |
|---|---|---|---|
| Photos, 13,399 files | 12,915 have an exact-size match. 1,088 were hash-checked and **1,030 matched (94.7 %)**: 498 of a random 500 (99.6 %), and 532 of the first 588 in library order (90.5 %) | 58 of the 1,088 checked (56 confirmed by reading the file whole). Across all 12,915 the count is unknown: the two subsets disagree, so no extrapolation is made | **484 files, 6.16 GB** (358 JPEG, **126 RAW**) |
| Other Videos, 10 files, 86.7 GB | **10 of 10** (`media2` folder C) | — | — |
| Library 10, 20 files, 76.8 GB | — | — | **20 of 20** |

**The 484 photos are potentially missing originals, not confirmed missing photographs:**
- **141** have a same-name file of another size on the NAS, probably an edited or resized version. The
  original may be missing while a derivative exists.
- **343** have no same-name file on the readable shares.
- **126 are RAW camera files** (the rest are JPEG). A RAW original cannot be recreated from a JPEG.
- None can be confirmed missing: `camera`, `homes` and `Photos` could not be fully read.

How these compare with what was already known:
- The 484 photos reproduce the 2026-09-27 figure ("about 480 / 6 GB").
- Library 10's 76.8 GB matches the reported "77 GB". Whether it is personal is the owner's call.
- About 1.5 TB of the failing disk was never indexed and stays unresolved.
- A full hash pass over all 12,915 size-matched photos was stopped as disproportionate: about 6 hours at the
  observed read rate.

## 4. Capacity for cross-volume backup

| Direction | Source (owner to confirm) | Needed, with about 15 % for versions and growth | Destination free | Fits? |
|---|---|---|---|---|
| V1 to V2 | `Vio Data` + `costeadata` (+ `Books`) = 30–56 GB | 35–65 GB | about 265 GB | **Yes** |
| V2 to V1 | `media2` folders A + C = 545.7 GB (folder B excluded unless personal; no duplicate saving assumed) | about 630 GB | about 427 GB, already under a DSM space warning | **No** |

DSM's free figures are binary units (397.7 GiB and 246.7 GiB); this table converts them to decimal GB.

**To reclaim on V1 before the V2 to V1 backup** (Volume 1 is 7 TB):

| Headroom left on V1 after the backup | Reclaim needed |
|---|---|
| None (fits, not acceptable to operate) | about 200 GB |
| 350 GB (about 5 %; room for active downloads) | **about 550 GB** (recommended minimum) |
| 700 GB (about 10 %; comfortable for Btrfs and growth) | about 900 GB |

Where space could come from (owner decision; nothing deleted):
- Incomplete downloads: about 19.7 GB.
- Completed torrents: 187.6 GB. Of that, 146 GB have a same-size file in `media`, so they free space only if
  they are copies, not hard links.
- Replaceable movies and TV: 6.8 TB in total. 550 GB is about 8 % of it.

## 5. Classification rules

| Class | Rule | Now |
|---|---|---|
| **Verified copy** | Whole-file identity proven. Not reachable without reading the failing disk; the Plex hash samples only 128 KiB | 0 |
| **Probable copy (strong)** | Same exact size and the validated sampled Plex hash matches | Photos: 1,030 confirmed of 1,088 checked; the other 11,827 size-matched photos are unchecked. Other Videos: 10 of 10 |
| **Probable copy (weak)** | Same exact size and type; hash differs or unchecked | Photos: 58 with a differing hash, plus the 11,827 unchecked |
| **Potentially missing** | In the Plex records, no exact match on the readable shares | Photos: 484 (6.16 GB, 126 RAW); library 10: 20 files (76.8 GB) |
| **Unresolved** | Not in any record | About 1.5 TB of the disk that Plex never indexed |

Neither the absence of a record nor an empty or denied listing proves the absence of unique data.

## 6. Access (done)

Read-only account `inf16-ro`, created by the owner 2026-12-08. Its credentials are in a mode-600 file on the
Dell, used only by `smbclient`, and never printed or committed. When discovery is closed, disable the
account and delete the file.

## 7. Volume 1 to Volume 2 backup, prepared for approval

| | |
|---|---|
| **Tool** | Hyper Backup (Synology package; not installed today), task type *Local folder & USB*, multi-version backup (the default format) |
| **Destination** | A new shared folder on Volume 2, for example `backup-v1` (owner creates it at execution) |
| **Sources** | `Vio Data`, `costeadata`; `Books` if the owner wants it. Excluded: `media`, `torrents`, `sabnzbd-downloads`, `PlexMediaServer`, `docker` |
| **Size** | 30–56 GB now, about 65 GB at most with versions; Volume 2 keeps about 200 GB free |
| **Schedule** | Daily, at night |
| **Retention** | Smart Recycle, at most 30 versions; integrity check monthly |
| **Encryption** | Off (same enclosure, simpler restore). Compression on |
| **Notifications** | DSM notification on failure |
| **Validation** | First run completes; one file restored to a temporary folder and compared; first integrity check passes |
| **Rollback** | Delete the task and the `backup-v1` folder. Sources are only read |
| **Not covered** | Theft, fire, power or enclosure failure, or an admin-level mistake: this protects against one disk failing |

The V2 to V1 task uses the same settings, with destination `backup-v2` on Volume 1, sources `media2`
folders A and C, and `backup-v1` excluded. It waits for the reclaim in §4. Snapshots are optional.
