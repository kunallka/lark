# Testing Lark

Lark's configuration passes offline validation, but an ISO has not yet been
built and tested on the reference laptop in this project. This page is the test
plan that closes that gap. Work top to bottom; do not skip the live-session
checks and install over a working Windows install on the first try.

## Test status

| Area | Status |
|---|---|
| Offline configuration validation | Passing |
| ISO build on Debian 13 | Not yet run in this workspace |
| Live boot on the Latitude 3120 | Not yet run |
| Calamares erase-disk install | Not yet run |
| First boot and first-run setup | Not yet run |
| Secure Boot chain | Designed, not hardware-validated (firmware currently off) |
| S3 suspend, GuC/HuC media acceleration, AX201 stability | Not yet run |
| Wi-Fi, audio, Bluetooth | Not yet run |

Update this table as results come in. A green check means the exact row was
tested on the reference machine, not just on a virtual machine.

## 1. Offline validation

On any machine with Python 3:

```sh
python3 -m pip install --user pyyaml pillow
python3 tools/validate.py
```

Expected: `All Lark checks passed.` The script checks:

- Calamares YAML parses and required modules appear in the sequence;
- `efiBootLoader: grub`, `efiBootloaderId: debian`, and the signed shim/GRUB
  packages are present;
- disk swap is disabled and `noatime` is present;
- S3 deep suspend, GuC/HuC, and AX201 power-saving settings are present;
- JSON, desktop entries, and Plymouth files parse;
- package lists have no duplicates and every package exists in trixie (when
  the Debian package indices are present);
- images have the expected dimensions;
- shell scripts pass `bash -n`;
- the Makefile uses real tabs;
- required user-facing files exist.

If PyYAML or Pillow is missing, the script warns and skips those checks. Install
them before calling a build good.

## 2. Build test

Build in a Debian 13 environment, not on the Windows host:

```sh
cd lark
sudo ./build.sh
```

or:

```sh
make docker
```

Check:

- the build exits 0;
- `out/lark-1.0.0-amd64.iso` exists;
- `out/lark-1.0.0-amd64.iso.sha256` contains the bare filename;
- `sha256sum -c` passes in `out/`;
- the ISO is at least 1 GB and no larger than the USB stick;
- `build.log` has no `E:` errors from live-build or apt.

### Boot the ISO in a VM first

Use UEFI firmware and at least 4 GB RAM. Secure Boot OVMF is optional; test
both if you can.

```sh
cp /usr/share/OVMF/OVMF_VARS.fd /tmp/OVMF_VARS.fd
qemu-system-x86_64 -enable-kvm -m 4096 -smp 2 \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE.fd \
  -drive if=pflash,format=raw,file=/tmp/OVMF_VARS.fd \
  -cdrom out/lark-1.0.0-amd64.iso -boot d
```

VM checks are about boot, the live desktop, and the installer UI. They do not
prove Wi-Fi, audio, suspend, or Secure Boot on the real laptop.

## 3. Live-session checklist

Boot the USB stick on the Latitude 3120. Use a spare disk or back up first.

| # | Check | Expected | Result |
|---|---|---|---|
| 1 | Firmware boot menu sees the USB | `UEFI: ...` entry | |
| 2 | GRUB/Lark menu appears | First (live) entry boots by default | |
| 3 | Plymouth splash | Lark logo/background, no flicker | |
| 4 | SDDM or autologin | Live desktop appears within ~60 s | |
| 5 | Desktop | Wallpaper, panel, icons, no missing text | |
| 6 | Install icon | **Install Lark** visible or in menu | |
| 7 | Lark Center | Opens offline help, links scroll | |
| 8 | Wi-Fi | Networks listed, can join, gets address | |
| 9 | Firefox | Page loads, video plays, no crash | |
| 10 | Sound | Speaker test, volume keys, headphones | |
| 11 | Bluetooth | Adapter on, can scan/pair | |
| 12 | Touchpad | Move, tap, two-finger scroll | |
| 13 | Keyboard | All keys, brightness keys | |
| 14 | Display | 1366x768, no overscan, brightness works | |
| 15 | Suspend | Lid close; `cat /sys/power/mem_sleep` shows `[deep]`; resume and network return | |
| 16 | USB storage | Stick and a second USB drive mount | |
| 17 | Camera | `lsusb -d 0c45:6730`; apps can see the UVC camera | |
| 18 | Hardware video | `vainfo` shows VP9; a local video uses VA-API without GuC/HuC errors | |
| 19 | Wi-Fi stability | 10 minutes idle with no dropped pings; `power_save` reads 0 | |
| 20 | HDMI | External display mirrors/extends | |
| 21 | Shutdown/reboot | Clean, no hang | |

Note the exact Wi-Fi card (`lspci -nnk`), audio codec, and any firmware errors
from `dmesg`. Those details matter more than a pass/fail mark.

## 4. Installer checklist

Use a disposable disk or a full backup. Test the erase-disk path first.

| # | Check | Expected | Result |
|---|---|---|---|
| 1 | Installer starts from desktop | Calamares window, no auth loop | |
| 2 | Language/keyboard | Selection applies to installer | |
| 3 | Disk list | Internal NVMe visible, USB excluded | |
| 4 | Erase disk | Warning names the correct disk | |
| 5 | Encryption off | Install proceeds without LUKS prompt | |
| 6 | User creation | 8+ char password accepted; shorter rejected | |
| 7 | Summary | Disk, user, and bootloader correct | |
| 8 | Install | No module failure; progress reaches finish | |
| 9 | Bootloader | No GRUB/EFI error in the log | |
| 10 | Restart | Reboots, USB removable | |
| 11 | First boot | GRUB menu, Plymouth, SDDM | |
| 12 | Login | User password works; no root prompt | |

Repeat with encryption on a second disposable disk, and with manual
partitioning/dual boot on a third. Do not test dual boot by shrinking your only
Windows install until the erase-disk path is green.

## 5. Installed-system checklist

| # | Check | Expected | Result |
|---|---|---|---|
| 1 | First-run helper | Wallpaper/KWin settings applied, notification | |
| 2 | Reboot | No live-media dependency, no missing firmware | |
| 3 | Wi-Fi after reboot | Reconnects or can join | |
| 4 | Sound after reboot | Output and volume keys work | |
| 5 | Bluetooth after reboot | Adapter available | |
| 6 | Suspend/resume | Repeated 3 times, no corruption | |
| 7 | Battery | Percentage moves, power profile switches | |
| 8 | Thermals | Fan quiet at idle; no throttling in `top` | |
| 9 | Discover | Lists updates, installs one small package | |
| 10 | Firefox | Default browser, video, no telemetry prompt | |
| 11 | LibreOffice | Opens/saves .docx, .xlsx, .pptx | |
| 12 | Files | Dolphin opens home, USB, network shares | |
| 13 | Photos | Gwenview opens JPEG/PNG/WebP | |
| 14 | Video | Haruna opens MP4/MKV | |
| 15 | Archives | Ark opens zip/7z | |
| 16 | Suspend state | `/sys/power/mem_sleep` is `[deep]`; three suspend/resume cycles are clean | |
| 17 | Hardware video | `vainfo` shows VP9; GuC/HuC load without errors; Firefox video is smooth | |
| 18 | Secure Boot | Record the firmware state; if on, no shim/signature error; if off, do not treat it as a failure | |
| 19 | Updates | `sudo apt update && sudo apt full-upgrade` clean | |
| 20 | Shutdown | Powers off, no fsck errors next boot | |

### Secure Boot evidence

Collect:

```sh
ls /sys/firmware/efi
efibootmgr -v
journalctl -k --no-pager | grep -i -E 'secure boot|shim|lockdown'
dmesg | grep -i -E 'secure boot|shim|lockdown'
```

If Secure Boot was enabled for the live boot and install, expect a `debian`
boot entry pointing at `shimx64.efi`, and no signature or shim verification
failure in the kernel log. If the firmware was off, the installed chain may be
unsigned; record that state and do not enable Secure Boot until the bootloader
is repaired. See [SECUREBOOT.md](SECUREBOOT.md).

## 6. Regression checks after changes

Any change to packages, Calamares, or branding should rerun:

```sh
python3 tools/validate.py
sudo ./build.sh
```

Then repeat at least: live boot, installer start, erase-disk install, first
boot, Wi-Fi, sound, suspend, and Secure Boot. A package change can alter
firmware or a default application without touching a config file.

## 7. Known limitations to accept or fix

- Hibernation is absent by design. Do not file it as a bug unless the design
  changes.
- S3 suspend is the only supported sleep state on this firmware. Test
  `/sys/power/mem_sleep`, not s2idle.
- Printing and scanning are absent by design. There is no CUPS, SANE, Avahi,
  print manager, or scanner app to test.
- The installed system is UEFI-only. The live USB can boot in legacy mode, but
  `grub-pc` is not installed.
- The live installer requires the graphical session. A text fallback is not
  included.
- `shim-signed` in trixie does not ship `mmx64.efi.signed`; there is no MOK
  Manager in the default install. Out-of-tree signed modules are unsupported.
- The ISO is large because it includes KDE, Firefox, LibreOffice, fonts, and
  firmware. Measure the final size before promising a small download.
- The artwork is generated; check text legibility at 1366x768 and in Calamares
  at 800x580 before shipping.

## 8. Reporting results

Record the date, ISO checksum, laptop model, firmware version, and the exact
step. Attach `build.log` for build failures and the relevant `journalctl -b`
lines for runtime failures. Remove serial numbers, Wi-Fi names, and personal
paths before sharing.