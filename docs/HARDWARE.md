# Hardware and tuning

Lark is not a generic distribution with a hardware compatibility list. It is a
single-machine build for the laptop described here. Every setting below was
chosen from that machine's actual firmware and devices, not from a family spec
sheet.

## The exact machine

| Part | This unit |
|---|---|
| Model | Dell Latitude 3120 (11-inch education/business laptop) |
| Firmware | Dell BIOS 1.36.1, dated 2025-07-02; UEFI, Secure Boot currently **off** |
| CPU | Intel Pentium Silver N6000, 4 cores / 4 threads, 1.10 GHz base, Jasper Lake |
| Graphics | Intel UHD Graphics Gen11, driver 30.0.101.1692 under Windows |
| Memory | 8 GB LPDDR4X-4267, soldered: 2 x Samsung U6E3S4AA-MGCR 4 GB; 7.82 GiB usable |
| Display | 1366 x 768, 60 Hz; BOE panel 09C3, 2020 |
| Storage | 128 GB SK hynix BC711 NVMe, firmware 41002131, GPT |
| Wi-Fi | Intel Wi-Fi 6 AX201, PCI 8086:4df0 |
| Bluetooth | Intel AX201 Bluetooth, USB 8087:0026 |
| Audio | Realtek ALC256 codec; Intel HDA controller 8086:4dc8; Dell HDAUDIO FUNC_01 VEN_10EC DEV_0256 |
| Camera | Integrated USB webcam 0C45:6730; standard UVC, not an Intel IPU camera |
| Touchpad | I2C HID DELL0A33; ITE8353 sensor/EC device |
| Battery | DELL 9077G26, LiP; design 53,010 mWh, full charge 42,420 mWh (~80% health) |
| Suspend | S3 only; firmware does not expose S0ix, and hibernation is not usable |
| Missing by design | No Ethernet, fingerprint reader, optical drive, printer, scanner, or WWAN |

The machine currently runs Windows 11 Pro Education build 26200. Its GPT has a
1 GB EFI partition, 128 MB MSR, a 125.8 GB C: partition with about 30.9 GB free,
and a 1 GB recovery partition. There is **no unallocated space**. A clean Lark
install must erase the disk, or Windows must be shrunk first for manual
partitioning. Back up files and the BitLocker key before either path.

## What was tuned, and why

| Area | Setting | Why | Trade-off |
|---|---|---|---|
| Suspend | `mem_sleep_default=deep`, `SuspendMode=deep`, `SuspendState=mem` | This firmware exposes S3 only. Leaving systemd on `s2idle` can look suspended while never reaching low power. | S3 resume is slightly slower than s2idle on machines that support both |
| Hibernation | `AllowHibernation=no` | There is no disk swap; zram cannot hold a hibernation image. | No hibernate; suspend only |
| Memory | zram swap, zstd, `min(ram/2, 4096)` MB, priority 100 | Keeps the 128 GB SSD out of swap and adds up to 4 GB of compressed swap capacity under browser pressure | Compressed pages cost CPU; no hibernation |
| Memory | `vm.swappiness=180`, `page-cluster=0` | Prefer zram over dropping page cache | Reclaim is more aggressive |
| Disk | `noatime` on ext4 | Avoids a write for every file read | File access times are not recorded |
| Disk | `fstrim.timer` weekly | Keeps NVMe write performance without continuous discard | Trim is deferred |
| Disk | 200 MB journal, weekly apt cache clean | Bounds logs and the package cache on 128 GB | Shorter journal history |
| Graphics | `i915.enable_guc=2` | Jasper Lake is Gen11; i915 does not enable GuC/HuC by default. HuC enables low-power hardware video encode and other media-engine features; Intel recommends the setting for Jasper Lake VA-API. | Very small firmware load at boot |
| Graphics | KWin blur, contrast, slide, wobbly, magic lamp off; 60 FPS cap; low latency | Keeps the compositor light on 16-EU UHD graphics | Less decorative motion |
| Graphics | Animation duration factor 0.5 | Snappier feel without removing feedback | Animations are quicker |
| Display | Native 1366 x 768 wallpaper and Plymouth background | No scaling work or wasted decoded pixels on the only panel this build targets | Assets are not useful on a larger display |
| Wi-Fi | `iwlwifi.power_save=0`, NetworkManager `wifi.powersave=2` | The AX201 on this platform drops packets and stalls scans with runtime power saving on. | A small battery cost for a stable link |
| Wi-Fi | Random scan MAC | Reduces passive tracking by nearby access points | Some captive portals may behave differently |
| Firmware | `firmware-iwlwifi`, `firmware-intel-graphics`, `firmware-intel-sound`, `firmware-sof-signed`, `intel-microcode` | Exact AX201, UHD/GuC/HuC, ALC256/SOF, and CPU microcode files | No Realtek NIC, IPU, or generic non-free firmware |
| Services | No CUPS, SANE, Avahi, print manager, or scanner app | This laptop has no printer or scanner. Removing them drops idle services and packages. | Add them later if a printer appears |
| Services | `NetworkManager-wait-online` disabled | Boot does not wait for a network that may not exist | Services that require network must order themselves after it |
| CPU | `thermald` | Uses Intel thermal guidance on Jasper Lake | Small background service |
| Power | `power-profiles-daemon`, balanced profile | Good default between battery and speed | Not the lowest-power profile |
| Power | Lid suspend, 15 min AC / 10 min battery suspend | Protects battery and data | Long downloads need the lid open or an inhibitor |
| Search | Baloo file-name indexing only | Avoids content-index churn | File contents are not searchable |
| Browser | Firefox ESR, VA-API, WebRender, tab unload | Hardware video decode and lower memory | Some sites still use CPU decode |
| Boot | Plymouth two-step, quiet splash, gzip initramfs | Short, calm boot; gzip is the compatibility choice for the live-build and initramfs-tools versions in Debian 13 | Boot messages hidden; add `loglevel=7` to debug |
| Updates | Unattended security upgrades | Small, regular security fixes | Occasional restart prompt; no automatic reboot |

The memory choice is zram, not the proposed CRAM kernel feature; see
[CRAM.md](CRAM.md) for the hardware reason.

## Boot and sleep checks

After installation, confirm the two settings that matter most on this firmware:

```sh
cat /sys/power/mem_sleep
# Expect [deep], or "s2idle [deep]" if both states are advertised.

cat /sys/module/iwlwifi/parameters/power_save
# Expect 0.

sudo dmesg | grep -iE 'guc|huc|firmware'
# Expect GuC/HuC firmware to load without errors.

vainfo
# Expect VAProfileVP9Profile0 (and other supported profiles).
```

Also check that the camera is the USB UVC device, not an Intel IPU camera:

```sh
lsusb -d 0c45:6730
lspci -nnk | grep -A3 -i '8086:4e19'
```

The IPU PCI device may appear but has no Linux driver. The webcam still works
through `uvcvideo` because it is wired as USB.

## Battery

The battery reports about **80% of design capacity**: 42,420 mWh full charge
against 53,010 mWh design. That is normal wear for this age, not a tuning bug.
Lark therefore favours suspend, dimming, and a stable Wi-Fi link over aggressive
performance. If you want to reduce charge stress further, the firmware's Dell
battery settings or a charge-threshold utility can cap charging; Lark does not
force a cap because it would surprise a user who needs a full battery.

## What is not tuned

- Fan curves; Lark relies on `thermald` and the Dell firmware.
- Stylus or touchscreen behaviour beyond generic libinput defaults. Test the
  panel and any stylus in the live session before relying on them.
- Fingerprint, WWAN/LTE, Ethernet, printer, or scanner; those devices are absent.
- Camera privacy or image quality. The UVC camera works, but Lark does not
  change its exposure or white balance.
- Undervolting, overclocking, or fan-curve modification. Those are firmware and
  safety risks on a machine with one cooling path.

Test the live session before installing if you depend on any of these.
