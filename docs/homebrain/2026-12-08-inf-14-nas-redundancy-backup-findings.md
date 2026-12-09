# INF-14 — NAS Storage Redundancy and Backup Coverage: Findings

| | |
|---|---|
| **ID** | `INF-14` (P1) |
| **Date** | 2026-12-08 |
| **Method** | Owner-assisted DSM inspection (option A): DSM screenshots and owner confirmation. No DSM credentials were shared, nothing was changed, no backup, scrub or disk test was started |
| **Evidence label** | **[Owner DSM 2026-12-08]**: last-observed state on that date (the `INF-15` policy) |
| **Scope** | Metadata only: hardware, pools, volumes, drive status, share names, installed backup packages and tasks. No file listings or contents |

## 1. Findings

### 1.1 NAS hardware

| Item | Observed |
|---|---|
| Model | Synology DS224+ |
| DSM | 7.4.1-90080 |
| CPU | Intel Celeron J4125, 4 cores, 2 GHz |
| RAM | 2048 MB |
| Thermal status | Normal |
| Uptime | About 76 days |

### 1.2 Storage pools and volumes

| | Storage Pool 1 / Volume 1 | Storage Pool 2 / Volume 2 |
|---|---|---|
| Drive | Drive 1: Seagate ST8000VN004-3CP101, nominal 8 TB (DSM: 7.3 TB) | Drive 2: Hitachi HDS721010KLA330, nominal 1 TB (DSM: 931.5 GB) |
| Pool type | **Single-disk JBOD, without data protection** | **Single-disk JBOD, without data protection** |
| Drive status | Healthy | Healthy |
| Filesystem | Btrfs | Btrfs |
| Usable | 7 TB | 884.2 GB |
| Used | 6.6 TB | 637.4 GB |
| Free | **397.7 GB** | **246.7 GB** |
| Pool / volume status | **Warning**, which DSM attributes to insufficient free space, not to a drive failure | Healthy |
| Last data scrub | Completed 2026-03-30 | **Never performed** |

### 1.3 Shared folders (names and volume only)

- **Volume 1:** `Books`, `camera`, `costeadata`, `docker`, `homes`, `media`, `Photos`, `PlexMediaServer`,
  `sabnzbd-downloads`, `surveillance`, `torrents`, `Vio Data`.
- **Volume 2:** `media2`.

Folder names do not establish contents, importance or backup needs, and none is inferred here.

### 1.4 Backup coverage

| Package | Observed |
|---|---|
| Hyper Backup | Not installed |
| Snapshot Replication | Not installed |
| Cloud Sync | Not installed |
| Active Backup for Business | Not installed |
| USB Copy | Installed. Only task: "Copy Button", type Data Import, source USB, **no destination**, status Stopped / Task disabled, no last copy time |

The owner confirms that **no manual backups** are made.

### 1.5 Surveillance Station

Installed. Whether it is in use, and how it is configured, is **unverified**. The `surveillance` share
exists on Volume 1. This item does not extend into surveillance discovery.

## 2. Conclusions

1. **No working independent backup of NAS data was found.** No backup package is installed, the only
   USB Copy task is a disabled import with no destination, and no manual backups are made.
2. **Neither pool has disk redundancy.** Each volume sits on one drive. A failure of either drive loses
   that volume.
3. **Potentially unique personal data on the NAS is unprotected** unless other evidence shows an
   independent copy exists.
4. **Volume 1 is nearly full** (397.7 GB free of 7 TB, DSM warning).
5. The two volumes are on **separate physical drives** in one enclosure. They are independent of each
   other at the drive level, but not of the enclosure, its power supply or the site.

## 3. Risks recorded

| Risk | Basis |
|---|---|
| **Loss of any NAS-held personal data on a single drive failure** | §1.2 JBOD, §1.4 no backup |
| **No copy outside the enclosure**: theft, fire, power or enclosure failure, ransomware or accidental deletion would affect every copy | §1.4 |
| Volume 1 capacity pressure | §1.2 warning, 397.7 GB free |
| Volume 2 never scrubbed, so silent errors on it have never been checked for | §1.2 |

These are recorded as significant infrastructure risks. No remediation is approved by this item.

## 4. Implications for `INF-13`

- **Neither NAS volume can hold the full failing-disk image** (about 2.0 TB needed). The image's home
  stays the dedicated external drive (A2, not approved).
- **Volume 2 is the preferred candidate for copy 2 of the recovered personal files**, conditional on:
  the actual recovered file sizes, the free space at execution time, suitable destination permissions,
  and checksum verification of the copied files. The reported 83 GB fits the 246.7 GB observed free.
- This meets `INF-13` constraint 6: copy 1 on the external drive is outside the NAS enclosure, and copy 2
  is on a separate physical device. Copy 2 on a single-disk JBOD volume is one copy, not a protected one.
- This is **not** A2 approval.

## 5. Reconciliation with existing items

| Item | Effect |
|---|---|
| `INF-05` HAOS upgrade / host modernization (blocked on "backups") | No NAS backup mechanism exists, so the NAS is not currently a verified independent backup target for the HAOS VM or host. `INF-05`'s scope and blocker are unchanged |
| `INF-07` Companion (PCL) backup target, local-only | The NAS is not a protected target on its own (no redundancy, no backup). Scope unchanged |
| `INI-001` | Answers its open questions on NAS layout, disk models, free space and backup coverage (C7, §4, §10). Discovery stays deferred |
| `INF-15` | Last-observed NAS facts reconciled in the `INI-001` and `INF-13` docs (dated, labelled) |
| `INF-08` UPS + NUT resilience | Covers the host, router and network, not the NAS. The enclosure-power risk in §3 is not part of it; scope unchanged |

**Against the risks in §3** (checked 2026-12-08, no duplicates created):

| Risk | Existing item? | Outcome |
|---|---|---|
| No independent backup; no copy outside the enclosure | None. `INF-05` and `INF-07` *need* a backup target; neither backs up NAS data | **New item `INF-16`** |
| No disk redundancy; Volume 1 nearly full | `INI-001` §5.1 already lists the redundancy layout, free capacity and off-box backups of the NAS as open points of the storage layer | Stays under `INI-001`, after `INF-16`. No new item |
| Volume 2 never scrubbed | Same storage-layer scope | Stays under `INI-001`. No disk test is approved |

## 6. Proposals for the owner (not approved)

1. **Independent backup of irreplaceable NAS data comes before NAS storage modernization.** Protecting
   what exists is cheaper and more urgent than changing the layout, and it does not depend on `INI-001`.
2. **Keep two pieces of follow-up work separate:**
   - **Immediate data protection:** an independent backup of the irreplaceable NAS data, including at least
     one copy outside the enclosure. The owner identifies which data is irreplaceable; folder names are
     not enough. Candidate: **Hyper Backup to independent external storage** (Synology describes this in
     [How to back up your Synology NAS](https://kb.synology.com/en-ca/DSM/tutorial/How_to_back_up_your_Synology_NAS)).
     Candidate only: no package is installed and no setup is approved.
   - **NAS capacity and redundancy improvements** (Volume 1 nearly full, no RAID): storage modernization,
     after the backup exists, and coordinated with `INI-001` if discovery is authorized.
3. **Registered 2026-12-08:** the backup work is `INF-16`. Capacity and redundancy wait under `INI-001`
   (§5). No new initiative. Setting up a backup is not approved by either. The owner then set its scope
   (personal photos, videos and documents; app state evaluated separately; replaceable media excluded) and
   asked for discovery first: `2026-12-08-inf-16-personal-data-discovery-approach.md`.

## 7. Closure

`INF-14`'s question has been answered for 2026-12-08: redundancy, backup coverage and free capacity are
known. **`INF-14` can be closed**, and this record marks it done when the owner merges it. Remediation
is not part of it (§6). Surveillance Station's status is outside its scope.
