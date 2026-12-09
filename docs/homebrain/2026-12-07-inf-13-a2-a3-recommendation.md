# INF-13 — Recommendation for A2 (destinations) and A3 (access method)

| Field | Value |
|---|---|
| **For** | `INF-13` approvals A2 and A3 (`2026-12-07-inf-13-media-disk-data-preservation.md` §7) |
| **Status** | A3: the owner accepted **offline imaging inside the Dell** as the preferred candidate on 2026-12-07, conditional on the execution plan; removal is the fallback. **A2 is not approved and no purchase is authorized.** A5, A6 and A7 remain open |
| **Evidence used** | Repo docs; the 2026-09-27 probe; an owner-authorized read-only host check on 2026-12-07 (fstab, USB controllers, firmware info; the failing disk was not touched). The `INF-14` NAS findings are **not yet available** |
| **Disk accessed** | No |

> ⛔ This document authorizes nothing. The execution plan (`plans/2026-12-07-inf-13-disk-imaging-plan.md`)
> turns the chosen option into exact steps.

---

## 1. Facts this rests on

| Fact | Evidence |
|---|---|
| The disk is a **WDC WD2002FAEX** (nominal 2 TB, 3.5-inch SATA), partition `sda1`, ext3, formerly mounted at `/media/MediaServerData` | [Repo] `homebrain-architecture.md` §3; form factor [Unverified] |
| **Exact size not yet read.** Drives of this nominal size commonly report 3,907,029,168 sectors = 2,000,398,934,016 bytes (1.82 TiB). The plan reads the real value from the kernel's device metadata before imaging. A 6 TB destination has ample margin either way | [Unverified] for this unit |
| **`/etc/fstab` does not mount the disk.** Its line is commented out (`# /dev/sda1 /media/MediaServerData ext3 ...`); `/` and swap mount by UUID. So the host boots with the disk present or absent | [Host check] 2026-12-07 |
| The host was last rebooted about 7 days before 2026-12-07 and came up normally with the disk present | [Host check] 2026-12-07 (`uptime`) |
| **USB 3 is present:** Intel 8 Series xHCI controller with a 5000M (SuperSpeed) root hub, plus two EHCI (USB 2) controllers. Which physical ports are USB 3 is checked at the machine (usually the blue ones) | [Host check] 2026-12-07 (`lspci`, `lsusb -t`); port mapping [Unverified] |
| Firmware: Dell BIOS **A05** (2013); the host boots in **legacy BIOS** mode; SMBIOS chassis type 15, consistent with the small-form-factor model | [Host check] 2026-12-07 |
| **Booting from USB:** not verified. Dell's 9020 manual page could not be fetched. Confirmed at the start of the window from the F12 one-time boot menu or BIOS setup, without changing the permanent boot order | [Unverified] |
| SystemRescue includes GNU ddrescue (1.30) and has both a BIOS (syslinux) and a UEFI (grub) boot path. Its documentation does not say whether it auto-mounts disks, so the plan does not rely on it | [Verified] system-rescue.org 2026-12-07; automount [Unverified] |
| `sudo` on the installed host needs a password and TTY. This does not matter for option O, which does not boot the installed system | [Repo] `ONBOARDING.md` §2 |

## 2. A3 — access method

| | **O. Offline, in the Dell** (preferred) | **R. Removed** (fallback) | **I. In place, host live** |
|---|---|---|---|
| **How** | Boot the Dell from a SystemRescue USB stick; image the internal disk to an external USB 3 drive | Take the disk out; image it on another machine booted from the same stick, through a powered SATA dock | Install a tool on the live host; image to NAS or USB |
| **Equipment** | USB stick (2 GB+); destination drive; monitor and keyboard at the Dell | The above plus a powered SATA-to-USB dock and a screwdriver | Destination only |
| **Host changes** | None | None (fstab is already safe) | Package install on an end-of-life OS |
| **Disruption** | HA, voice, ceiling audio and live `HA-08` pieces offline for the window | Minutes offline for the removal | Load on the live host for the whole run |
| **Data risk** | Lowest: disk not moved | Disk handled while failing | Bus resets can stall the live host |

**Option O stands, conditional on:** the Dell booting from USB (checked at the window start), and a USB 3
port for the destination. **If the Dell will not boot from USB**, use R: the fstab check shows removal is
safe. **Option I is not recommended.**

### 2.1 One maintenance window, not repeated power cycles

One window is the plan. A second window is decided on the map-file evidence, not scheduled in advance.

- **Time for the readable areas:** about 2.0 TB at a sustained 100–140 MB/s for a 7200 rpm 2 TB drive
  ([Unverified] typical figure) is **about 4–6 hours** if most of the disk reads cleanly. USB 3 writing
  to a desktop external drive is not the bottleneck. Over USB 2 it would be roughly 15–18 hours, which is
  why the destination goes on a USB 3 port.
- **Bad areas** can take far longer than the rest, which is why the plan runs the fast copy first and
  then a **time-boxed** pass over the skipped areas (plan §5).
- **Power cycles:** one reboot into the live stick and one back. The disk has been powered continuously
  in the running host, so the window adds no unusual spin-up stress.
- **Recommended window: 12 hours**, for example overnight, with HA and voice offline throughout. The
  fast copy should finish well inside it. The rest of the window goes to the bad areas, within the plan's
  budget.
- Extraction and verification afterwards **work from the image, not the disk**, so they need no outage.

## 3. A2 — destinations

### 3.1 Requirements

| Item | Size |
|---|---|
| Preserved image | about 2.0 TB (exact bytes from the plan's preflight) |
| Map file | under 1 MB |
| Working copy of the image (only if a filesystem repair is needed) | about 2.0 TB |
| Extracted unique files | about 83 GB if the reported findings hold (6 GB photos + 77 GB video) |
| **Total on one drive, worst case** | about 4.1 TB, so a **6 TB drive** (5.46 TiB) has margin. 4 TB would not hold a working copy as well |

The second copy of the recovered unique files must sit on a **different physical device**, and at least
one copy outside the NAS enclosure (`INF-13` constraint 6).

### 3.2 Existing storage to check before buying

| Candidate | Suitable? |
|---|---|
| Host SSD | No: about 15 GB free |
| The failing disk | No |
| **NAS** | **`INF-14` (2026-12-08):** both volumes are single-disk JBOD without redundancy. **Volume 2** (246.7 GB free) is the conditional candidate for copy 2 of the unique files (about 83 GB). Neither volume can hold the image (about 2.0 TB; Volume 1 has 397.7 GB free) |
| **Any spare external drive of 6 TB or more** that the owner already has | **Owner to say.** Usable as the primary destination if it can be wiped and is healthy; the plan reformats it. A drive holding other data is not suitable |

### 3.3 Options and estimated costs

Prices are rough **USD** ranges from US retailer listings seen on 2026-12-07; listings disagree and change
often, so check live prices (and Canadian pricing) before buying.

| Option | Approximate cost | Notes |
|---|---|---|
| **A. New 6 TB desktop external drive** (e.g. Seagate Expansion Desktop or WD Elements Desktop, USB 3) | about $170–$320 | **Recommended** if no suitable spare exists. Own power supply, USB 3 |
| B. New 8 TB desktop external drive | about $300–$360 | Only if the extra space has another planned use afterwards |
| C. An existing spare drive of 6 TB or more | $0 | Only if it can be wiped and is healthy |
| D. NAS only, no new drive | $0 | **Not possible:** no NAS volume has room for the image (`INF-14`), and constraint 6 needs a second physical device for the unique files anyway |

Copy 2 of the unique files goes to NAS Volume 2 if the conditions in the plan (§10) hold at execution
time or, failing that, to any second device the owner has, even a small one: about 83 GB is needed.

## 4. Decisions this asks of the owner

1. **A2:** approve option A (or C, if a suitable spare exists), and the NAS as copy 2 subject to `INF-14`.
2. **A5:** approve the execution plan after review.
3. **A4:** approve the gate transfer from `HA-08` once its checkpoint is ready.

## 5. Sources

- `2026-12-07-inf-13-media-disk-data-preservation.md` (constraints 3–7 and 11, §6.1, §7, §12)
- `homebrain-architecture.md` §2–§5 · `ONBOARDING.md` §2 · `2026-12-06-ini-001-modular-home-platform-initiative.md` §4.1
- SystemRescue: https://www.system-rescue.org/ and https://www.system-rescue.org/Detailed-packages-list/ (read 2026-12-07)
- Price listings (2026-12-07): https://www.techradar.com/pro/the-wd-elements-6tb-desktop-hdd-is-the-no-fuss-backup-drive-id-plug-into-a-home-pc · https://www.tomshardware.com/pc-components/hdds/best-hard-drive-hdd-deals-2026-wd-seagate-toshiba · https://www.walmart.com/ip/Seagate-Expansion-6-TB-Desktop-Hard-Drive-3-5-External-Black/307688983 · https://listofdisks.com/products/western-digital-elements-8tb-wdbwlg0080hbk-nesn-81f095?range=90
