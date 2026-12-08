# INF-13 — Recommendation for A2 (destinations) and A3 (access method)

| Field | Value |
|---|---|
| **For** | `INF-13` approvals A2 and A3 (`2026-12-07-inf-13-media-disk-data-preservation.md` §7) |
| **Status** | **Recommendation only. Not approved.** A2, A3, A5, A6 and A7 remain open |
| **Evidence used** | Repo docs and the 2026-09-27 probe. The `INF-14` NAS findings are **not yet available**; the parts that depend on them are marked |
| **Disk accessed** | No. Nothing here reads, mounts or touches the failing disk |

> ⛔ This document authorizes nothing. It compares options so the owner can decide A2 and A3. The
> execution plan (A5) turns the chosen option into exact steps, and it must meet `INF-13` §12, including
> identifying the disk by serial number and persistent path (§12 item 11).

---

## 1. Facts this rests on

| Fact | Evidence |
|---|---|
| The disk is a **WDC WD2002FAEX**, partition `sda1`, ext3, formerly mounted at `/media/MediaServerData`, 94 % full | [Repo] `homebrain-architecture.md` §3 |
| That model is a 3.5-inch SATA drive with a nominal 2 TB. The repo's "1.8 TB" is the binary figure. The exact byte count comes from device metadata in the plan | [Repo] model name; [Unverified] form factor and exact size |
| A 3.5-inch drive needs 12 V, so any USB adapter for it must be a **separately powered** dock or adapter | [Unverified] general hardware knowledge |
| The host is a Dell OptiPlex 9020 running the HAOS VM, `mass-resolver` and the ceiling-zone Squeezelite. It has one NIC, `eno1`, shared with the VM's LAN traffic | [Repo] `homebrain-architecture.md` §2–§5, INI-001 §4.1 |
| Whether the 9020's rear ports are USB 3.0, and whether it boots from USB | [Unverified]. Affects imaging time and option O |
| Whether `/etc/fstab` still lists `sda1`, and whether that entry has `nofail` | [Unverified]. If it is listed without `nofail`, a boot with the disk **removed** may stop at an emergency shell and leave HA down until someone fixes it at the console |
| `sudo` on the host needs a password and a TTY, so privileged steps run by the owner interactively | [Repo] `ONBOARDING.md` §2 |
| NAS free capacity, redundancy and disk health | **Unknown until `INF-14`** |

## 2. A3 — access method

Three options. The host is offline for some or all of each one except I, so every option needs the live
gate (`INF-13` §7.1, option A selected, transfer pending approval).

| | **O. Offline, in the Dell** (recommended) | **R. Removed, imaged on another machine** | **I. In place, host live** |
|---|---|---|---|
| **How** | Shut the Dell down, boot it from a Linux live USB stick, image the internal disk to an external drive on the Dell's USB | Shut the Dell down, take the disk out, connect it to a separate machine running a Linux live environment through a powered SATA dock, image to a local drive | Leave the host running; install an imaging tool on the host and image to the NAS or to a USB drive |
| **Equipment** | Live USB stick with an imaging tool; external destination drive; monitor and keyboard for the Dell | Powered SATA-to-USB dock (or a free internal SATA port); a second machine that boots Linux live; destination drive; screwdriver | Destination drive or NAS share; no extra hardware |
| **Disruption** | HA, voice, ceiling audio and live `HA-08` pieces are **offline for the whole imaging run**: hours for the readable areas, longer for bad areas. Can be split into sessions: the map file lets a run stop, the host boot normally in between, and the run resume later | Offline only while the disk is removed (minutes), **provided the host boots without it** (fstab, §1) | No planned outage. Sustained disk and network load on the live host for the whole run |
| **Host changes** | None. The installed OS is not booted during imaging | None, if the host boots cleanly without the disk. Otherwise an fstab change first, which is a host change | Package install on an end-of-life OS, and possibly a NAS mount. Both are host changes |
| **Interface and speed** | Direct internal SATA read. Destination speed depends on USB 3 vs 2 ([Unverified]) | Speed of the dock's USB link | Over `eno1` to the NAS (also carrying the VM), or USB |
| **Risk to the data** | Lowest handling risk: the disk is not moved | The disk is handled and moved while failing. Shock can make a failing disk worse | A failing disk can cause repeated bus resets, which on kernel 4.4 can stall the host that runs HA |
| **Risk to the live system** | Planned outage only. No change to the host install | Boot failure if fstab lists the disk without `nofail` | Live-host instability during a long run; competes with the VM |
| **Other risks** | The live environment must not auto-mount disks. Some desktop live images mount partitions on click; the plan must use one that does not, or block it | Same auto-mount caution on the second machine. If that machine runs Windows, it must be booted from the live USB: a Windows prompt to "initialize" an unrecognised disk would write to it | Needs the owner present for `sudo` anyway |
| **Professional fallback (A6)** | Disk stays in place, untouched since imaging | Disk is already out and portable | Disk stays in place |

**Recommendation: O.** It reads the disk over its own SATA link without moving it, changes nothing on
the host install, avoids the network, and keeps the live host out of the read path. Its cost is a
planned outage, which can be split into sessions and scheduled. **Fall back to R** if the Dell cannot
boot from USB or has only USB 2 ports, and only after a read-only check of `/etc/fstab` shows the host
will boot without the disk. **Do not use I** unless both O and R are impossible.

The fstab check, the USB 3 check and boot-from-USB support are read-only facts the plan establishes
first. None of them is authorized yet.

## 3. A2 — destinations

### 3.1 Capacity arithmetic

The preserved image takes the full device size: about 2.0 TB decimal, 1.82 TiB, to be confirmed in
bytes. The map file is small. Extracted unique files are about 6 GB of photos plus about 77 GB of
video, if the reported findings hold (V4). A full working copy of the image, needed only if a
filesystem repair has to run (`INF-13` constraint 4), takes the same size again.

| Destination drive (nominal) | Usable (about) | Holds |
|---|---|---|
| 4 TB | 3.64 TiB | The image, the map file and the extracted files. A full working copy as well would fill it, so it does **not** reliably hold all four |
| 6 TB or more | 5.46 TiB or more | The image, a full working copy, the map file and the extracted files, with margin |

### 3.2 Recommended destinations

| Role | Recommendation | Depends on |
|---|---|---|
| **Preserved image + map file** | A **new external drive dedicated to `INF-13`**, at least 4 TB nominal, **6 TB or more if a working copy may be needed on the same drive**. It is kept read-only after imaging and is not used for anything else until A7 | A **data-protection purchase** (owner decision, separate from `INI-001`) |
| **Recovered unique files, copy 1** | The same external drive, in a separate folder | — |
| **Recovered unique files, copy 2** | A NAS volume, on a different physical device from copy 1 (`INF-13` constraint 6) | `INF-14`: the volume's free capacity, redundancy and disk health |
| **Second copy of the image** (optional, recommended if space allows) | A NAS volume | `INF-14` free capacity: about 2.0 TB needed. If it is the image's only second home and the NAS proves non-redundant, it is still better than one copy |

This gives two physical devices for the recovered files, one of them outside the NAS enclosure, as
constraint 6 requires.

**What `INF-14` can change:** if the NAS has too little free space or a degraded or non-redundant
volume, copy 2 needs a different device (for example a second external drive kept elsewhere), and the
optional image copy is dropped.

## 4. Decisions this asks of the owner

1. **A3:** approve option O, with R as the fallback under the conditions in §2, or choose otherwise.
2. **A2:** approve the destination roles in §3.2, including buying a dedicated external drive and its
   size (4 TB, or 6 TB or more).
3. Then **A5**: commission the execution plan, which starts with the read-only checks named in §2.

## 5. Sources

- `2026-12-07-inf-13-media-disk-data-preservation.md` (constraints 3–7 and 11, §6.1, §7, §12)
- `homebrain-architecture.md` §2–§5 · `ONBOARDING.md` §2 · `2026-12-06-ini-001-modular-home-platform-initiative.md` §4.1
