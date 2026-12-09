# INF-13 — Disk Imaging Execution Plan (A5) — DRAFT

> ⛔ **Draft for review. Not approved, and nothing in it may be run.** It needs A2 (destinations),
> A4 (gate transfer from `HA-08`) and A5 (this plan) approved first. The `INF-14` NAS findings
> (2026-12-08) set the conditional copy-2 destination in §10. Definition: `2026-12-07-inf-13-media-disk-data-preservation.md`. Option choice and sizing:
> `2026-12-07-inf-13-a2-a3-recommendation.md`.

**Shape:** one planned maintenance window of about 12 hours. The Dell boots from a SystemRescue USB stick
and images its internal failing disk to a new external drive. The installed system is not booted or
changed. Everything after imaging works from the image on another machine and needs no outage.

**Who runs it:** the owner, at the Dell's console, from this checklist. No agent has access to the live
environment.

---

## 1. Prerequisites (all before the window)

| # | Item | Done when |
|---|---|---|
| P1 | A2, A4 and A5 approved | Recorded in `BACKLOG.md` / the definition |
| P2 | Gate transferred from `HA-08` to `INF-13` | §10 register PR merged |
| P3 | Destination drive (6 TB or more, USB 3, own power supply), new or an approved spare that can be wiped | In hand |
| P4 | SystemRescue USB stick written from the official ISO, checksum verified | Stick boots on another machine |
| P5 | Monitor and keyboard at the Dell | Connected |
| P6 | A window of about 12 hours when HA, voice and ceiling audio can be down, and the household told | Agreed |
| P7 | This checklist printed or on another screen | — |
| P8 | **Baseline recorded** just before §3 step 1: the health check in `runbooks/quick-connect-and-health-check.md`, plus the state of `cover.msg100_7982_garage_door`, the HomeKit Controller entry `MSG100-7982`, and whether `ip maddr show dev macvtap0` lists `01:00:5e:00:00:fb` | Written down with the time |

## 2. Identifiers (filled in during preflight, §4)

Never use `/dev/sdX` names in commands; they can change between boots. Use these:

| Role | Expected | Recorded |
|---|---|---|
| **Source** | model `WDC WD2002FAEX`, internal SATA, about 2.0 TB | `SRC=/dev/disk/by-id/ata-WDC_WD2002FAEX-...` · serial: ________ · bytes: ________ |
| **Destination** | the new external drive's model, USB, about 6 TB | `DST=/dev/disk/by-id/usb-...` · serial: ________ |
| **Installed system** | the 119 GB SSD | **not touched**; identified only to exclude it |

## 3. Boot into the live environment (start of window)

1. Shut the host down cleanly: `sudo poweroff` from an SSH session, or the power button (short press).
   HA, voice, resolver and ceiling audio stop here.
2. Plug the SystemRescue stick into any port and the destination drive into a **USB 3 port** (usually
   blue).
3. Power on and press **F12** for the one-time boot menu. Pick the USB stick (legacy/BIOS entry). This
   does not change the permanent boot order.
   - **If the Dell will not boot from USB:** stop here, power off, unplug the stick, boot normally
     (§8), and switch to fallback R (disk removal) under a revised plan.
4. At the SystemRescue prompt, do **not** mount anything.

## 4. Preflight (live environment, about 15 minutes)

```sh
# 4.1 Identify disks. Reads kernel/udev metadata only, not disk data.
lsblk -d -o NAME,MODEL,SERIAL,SIZE,TRAN,RO
ls -l /dev/disk/by-id/ | grep -v -- -part

# 4.2 Set the names; check them against the lsblk output before going on
SRC=/dev/disk/by-id/ata-WDC_WD2002FAEX-<serial-from-above>
DST=/dev/disk/by-id/usb-<new-drive-from-above>

# 4.3 Make the source read-only at the kernel level, and confirm
blockdev --setro "$SRC"; blockdev --getro "$SRC"     # must print 1
for p in "$SRC"-part*; do blockdev --setro "$p"; done

# 4.4 Confirm nothing from the source is mounted (expect no output)
findmnt -rn -o SOURCE | grep -F "$(readlink -f "$SRC")"

# 4.5 Record the exact source size in bytes (kernel metadata)
blockdev --getsize64 "$SRC"

# 4.6 Optional: drive health attributes (no test is started). Keep the output
smartctl -H -A "$SRC" > /root/smart-before.txt   # if smartctl is present on the stick
```

**Go / no-go:** the source serial and model match §2; `--getro` prints 1; nothing is mounted from it;
the destination is the new drive. Any doubt: stop.

## 5. Imaging (the only step that reads the failing disk)

```sh
# 5.1 Prepare the destination. THIS ERASES $DST ONLY. Re-check $DST is the new drive first.
wipefs -a "$DST"
parted -s "$DST" mklabel gpt mkpart inf13 ext4 1MiB 100%
mkfs.ext4 -L INF13 "$DST"-part1
mkdir -p /mnt/inf13 && mount "$DST"-part1 /mnt/inf13 && mkdir /mnt/inf13/image
IMG=/mnt/inf13/image/source.img; MAP=/mnt/inf13/image/source.map

# 5.2 Pass 1: copy everything readable, skip the hardest areas (-n = no scraping)
ddrescue -d -n "$SRC" "$IMG" "$MAP"

# 5.3 Pass 2, time-boxed: scrape the skipped areas, one retry pass, stop at the budget
timeout --signal=INT 4h ddrescue -d -r1 "$SRC" "$IMG" "$MAP"
```

- `-d` reads directly, bypassing the cache; `-n` skips scraping; `-r1` makes one retry pass. ddrescue
  can be interrupted at any time and resumed later from the map file (GNU ddrescue manual 1.30, read
  2026-12-07). Confirm the options against the version on the stick (`ddrescue --help`).
- Pass 1 is expected to take about 4–6 hours if most of the disk reads cleanly.
- Pass 2's 4-hour budget keeps the window at about 12 hours. Shorten it if pass 1 ran long.

## 6. Stopping conditions (from definition §6.1)

Watch ddrescue's screen: rescued percentage, read errors, current rate. **Stop with Ctrl-C** (the map
file is saved) and go to §7 if:

| # | Stop when |
|---|---|
| S1 | The disk disappears, resets repeatedly (kernel messages on another console, `dmesg -w`), or clicks or grinds |
| S2 | The error count climbs steadily in areas pass 1 read cleanly, or the rate collapses and stays near zero for a long stretch outside known bad areas |
| S3 | The pass 2 budget or the window runs out |
| S4 | Any step would write to the source |
| S5 | The destination reports errors or runs out of space |

After S1, do **not** retry or power-cycle the disk again: report to the owner for the A6 decision
(professional recovery). The partial image and map file are kept.

## 7. Close the window

```sh
# 7.1 Record the result and checksums of the preserved image and map file
cp "$MAP" /mnt/inf13/image/source.map.final
sha256sum "$IMG" /mnt/inf13/image/source.map.final > /mnt/inf13/image/SHA256SUMS
smartctl -H -A "$SRC" > /root/smart-after.txt 2>/dev/null; cp /root/smart-*.txt /mnt/inf13/image/ 2>/dev/null
# Note the rescued % and the error size from ddrescue's final screen in /mnt/inf13/image/RESULT.txt

# 7.2 Make the image read-only and unmount
chmod a-w "$IMG" /mnt/inf13/image/source.map.final /mnt/inf13/image/SHA256SUMS
sync; umount /mnt/inf13
poweroff
```

Hashing a 2 TB file takes a while (roughly as long as reading it from the destination). If the window is
short, take the checksum afterwards on the other machine (§10) before anything else touches the image.

## 8. Service restoration

1. Unplug the SystemRescue stick (leave the destination drive unplugged too, and put it somewhere safe).
2. Power on. The Dell boots its installed Ubuntu as usual. `/etc/fstab` does not mount the failing disk
   (checked 2026-12-07), so its state does not affect booting.
3. The HAOS VM autostarts with libvirtd (`haos-vm-deployment.md`); the resolver and Squeezelite start
   under systemd.
4. Run the health check in `runbooks/quick-connect-and-health-check.md`: HA reachable, MA up, resolver
   `/command` answering, ceiling audio plays, satellite responds. The resolver's cold-boot bind race was
   fixed (`plans/2026-07-01-command-bind-retry-bugfix.md`); if `/command` is not up, the runbook covers it.
5. Check that the `HA-08` garage pieces that were live before are back (state check).
6. **Compare with the P8 baseline, not with an ideal state.** The window is closed when everything is back
   to its baseline state. Fixing what was already degraded before the window is not part of it.
   - The garage door has been `unavailable` since 2026-11-30, when the Meross dropped off the network
     (`2026-12-08-ha-08-checkpoint.md` §6). If it is still unavailable at baseline, it being unavailable
     afterwards is not a restoration failure; fixing it stays with `HA-08` and `INF-10`.
   - If the door was available at baseline **and** `macvtap0` listed `01:00:5e:00:00:fb`, the reboot has
     removed that entry (it is not persistent until `INF-10`). Re-adding it is then part of restoration:
     `sudo ip maddr add 01:00:5e:00:00:fb dev macvtap0`, then check that the HomeKit Controller entry is
     loaded and the door is no longer `unavailable`.
7. Release the gate back to `HA-08` (register PR).

## 9. Rollback

Nothing on the installed system changes, so rollback is **booting normally** (§8). If the Dell boots into
the stick again, remove it; F12 does not change the permanent boot order. If HA does not come back, follow
the health-check runbook as for any reboot.

## 10. After the window (no outage; work from the image only)

On any PC booted from the same SystemRescue stick, with the destination drive attached:

```sh
mount "$DST"-part1 /mnt/inf13
cd /mnt/inf13/image && sha256sum -c SHA256SUMS                           # V2
LOOP=$(losetup -r -f --show source.img)                                   # read-only loop
mkdir -p /mnt/img && mount -o ro,noload "${LOOP}" /mnt/img || mount -o ro,noload "${LOOP}p1" /mnt/img   # V3
```

- **V3 fails** (filesystem will not open): make a working copy of the image on the destination
  (`cp source.img work.img`) and run `e2fsck` **on `work.img` only**; or carve files from the working
  copy with PhotoRec. Never on `source.img`.
- **Extract** the photo and personal video folders to `/mnt/inf13/recovered/`, and write a checksum
  manifest: `find recovered -type f -print0 | xargs -0 sha256sum > recovered.sha256`.
- **V4:** count and size the photos and videos; compare with about 480 / 6 GB and about 77 GB.
- **V6:** list the files whose blocks fall in the map's unreadable areas (e.g. `ddrescuelog` bad-block
  list → `debugfs` `icheck`/`ncheck` on the image), keep that list on the destination drive only, and
  the owner opens a sample of the rest.
- **V5:** hash-compare against NAS copies, reporting counts only.
- **Copy 2 / V7:** copy `recovered/` and `recovered.sha256` to the second device, then
  `sha256sum -c recovered.sha256` there. **Candidate destination: NAS Volume 2** (`INF-14`, 2026-12-08:
  its own physical drive, single-disk JBOD, 246.7 GB free then). Use it only if all of these hold:
  - the recovered set's actual size (V4) fits Volume 2's free space **measured at execution time**,
    with margin (about 83 GB reported);
  - a destination folder with suitable permissions exists. Creating one is a NAS change for the owner;
    this plan does not make it;
  - every file passes `sha256sum -c` on the NAS copy.

  If any fails, copy 2 goes to another physical device the owner provides; no fallback is chosen yet.
  Neither NAS volume can hold the image (about 2.0 TB): the image stays on the external drive only.
  Volume 2 has no redundancy, so copy 2 there is one copy, not a protected one (definition
  constraint 6 is met because copy 1 is outside the NAS).
- **V8:** `CHANGELOG.md` entry with figures only, no file names.

**Privacy throughout:** file names and contents stay on the destination drive and with the owner. Reports
carry counts, sizes, percentages and checksums only.

## 11. Open items before approval

- Copy-2 destination: NAS Volume 2 is the conditional candidate (`INF-14`, 2026-12-08, §10). Owner to
  confirm the destination folder and its permissions; free space is re-measured at execution time.
- A2 → which destination drive.
- Confirm on the stick that `ddrescue`, `smartctl`, `debugfs` and PhotoRec are present (`which ...`), and
  re-read the ddrescue options in `ddrescue --help`.
- Review of this plan before A5.
