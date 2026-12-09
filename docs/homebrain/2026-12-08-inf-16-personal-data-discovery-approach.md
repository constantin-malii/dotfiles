# INF-16 — Personal Data Discovery (2026-12-08)

| | |
|---|---|
| **Item** | `INF-16` phase 1: read-only discovery. Also answers `INF-13` V5 (are the failing disk's files copied elsewhere?) before any recovery or purchase decision |
| **Infrastructure** | Two machines only: the Synology DS224+ and the Dell OptiPlex 9020 host. No other desktop exists (owner, 2026-12-08) |
| **Authorized** | AP1 (owner, 2026-12-08): preserve and analyze the host Plex database. Done, §2. Everything else here is read-only |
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

## 3. Remaining steps

| # | Step | How | Needs |
|---|---|---|---|
| D1 | **Size the personal folders on both volumes** | `smbclient` from the Dell (installed; no mount, no install): directory sizes and file counts per folder | **NAS read access** (§5) |
| D2 | **Validate the Plex hash** | For several NAS files of different sizes that the host Plex indexed under `/mnt/nas`, compute the sampled hash (reads 128 KiB per file) and compare | NAS read access |
| D3 | **Find copies of the failing-disk photos and videos** | Match the Plex records against the NAS by exact size; for those candidates only, compute the sampled hash and compare (if D2 validates it) | NAS read access |
| D4 | **App-state sizes** | Sizes of HA backups, *arr backup folders, custom app config | NAS read access |

No exhaustive checksum scan; checksums only for candidates. Results carry counts and sizes; file names
stay on the Dell under `~/inf16-evidence/`, never in the repo.

## 4. Classification of the failing-disk data

| Class | Rule | Now |
|---|---|---|
| **Verified copy** | Whole-file identity proven. Not reachable without reading the failing disk; the Plex hash samples only 128 KiB | 0 |
| **Probable copy (strong)** | Same exact size and the validated sampled Plex hash matches | 0 (NAS not yet read) |
| **Probable copy (weak)** | Same exact size and type, hash not matched or not validated | 0 (NAS not yet read) |
| **Potentially unique** | In the Plex records, no healthy-storage match | Pending D3; the 2026-09-27 report puts about 480 photos and about 77 GB of video here |
| **Unresolved** | Not in any record | About 1.5 TB of the disk that Plex never indexed, plus everything above until D3 runs |

The absence of a record never proves the absence of unique data.

## 5. Access needed (owner)

**Read access to the NAS shares that hold personal data.** Existing access does not reach files: there is
no NAS credential on the host, and the *arr API keys are excluded and would not expose files anyway. The
owner either provides credentials of an existing account that can read those shares, preferably read-only,
or creates a read-only one. It is used only from the Dell with `smbclient` (reads), supplied at run time,
and not stored in the repo or on the NAS.

The owner also confirms which Plex libraries in §2.2 are personal, and which NAS folders to include.
