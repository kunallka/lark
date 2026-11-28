# Lark

**A lightweight KDE desktop, tuned for the Dell Latitude 3120.**

*Light by nature.*

![Lark wallpaper](config/includes.chroot/usr/share/wallpapers/Lark/contents/images/1366x768.png)

Lark is a small Debian-based Linux distribution with a calm KDE Plasma desktop.
It is built for one reference laptop, the **Dell Latitude 3120** (Intel Pentium
Silver N6000, Intel UHD Graphics, 8 GB RAM, 128 GB NVMe, 1366x768 display). It is
not a generic distribution and does not claim support for other hardware.

> **Project status:** the build files, installer configuration, branding, and
> offline help are complete and pass the project's offline validation. The ISO
> itself has **not** been built on the Windows machine used to author this
> project. Build it on Debian 13, in the supplied Docker image, or with the
> GitHub Actions workflow. Hardware testing is still required; see
> [docs/TESTING.md](docs/TESTING.md).

---

## Why Lark exists

Most Linux distributions are designed for a very wide range of computers. Lark
is designed for one. That let us make a short list of deliberate choices:

- **No disk swap.** A compressed zram swap device keeps the SSD quiet and avoids
  swap partition guesswork. The trade-off is that hibernation is not supported;
  suspend works normally.
- **Fewer background jobs.** KWin blur and heavy effects are off, animations
  finish in half the time, and Baloo indexes file names only. The desktop still
  looks like KDE, but it uses less CPU and memory.
- **A quiet, cool laptop.** `thermald`, `power-profiles-daemon`, and a balanced
  power profile are enabled, with a conservative lid and idle policy.
- **Files you can find.** Dolphin, Gwenview, Ark, Kate, Okular, Haruna, and
  LibreOffice are installed and set as sensible defaults.
- **A plain-language welcome.** Lark Center is a local, offline page with big
  answers for Wi-Fi, sound, updates, backups, and installing Lark.
- **A short installer.** Calamares asks only for language, keyboard, disk, and
  your account. The default path erases one disk and installs Lark; a manual
  path is available for dual boot.

Everything is built from Debian 13 (trixie) packages. There is no Snap, no
Flatpak, no proprietary app store, and no account to create.

## Quick facts

| | |
|---|---|
| Base | Debian 13 (trixie), amd64 |
| Desktop | KDE Plasma 6, Wayland by default, X11 session available |
| Installer | Calamares 3.3, erase-disk and manual partitioning |
| Boot | UEFI install with Secure Boot support; live USB also boots legacy BIOS |
| Reference laptop | Dell Latitude 3120, Pentium Silver N6000, 8 GB RAM, 128 GB NVMe |
| Display | 1366x768; 100% scale by default |
| Minimum for install | 1.5 GB RAM and 12 GB free disk (the live session and installer) |
| Comfortable | 8 GB RAM, 128 GB SSD, Intel graphics |
| Swap | zram only; no disk swap and no hibernation |
| Updates | Debian security and point updates through Discover or apt |
| License | MIT for Lark's original files; Debian packages keep their own licenses |

## What is inside

**Desktop.** Plasma 6 with Breeze Light, the Lark wallpaper, a small set of
Plasma applets, and a taskbar that is familiar to anyone coming from Windows.
The panel is deliberately close to the Plasma default: application menu, task
manager, system tray, clock, and show-desktop.

**Everyday apps.** Firefox ESR, LibreOffice Writer/Calc/Impress, Dolphin,
Konsole, Ark, Gwenview, Okular, Kate, KCalc, Spectacle, Haruna, Filelight,
and Discover. Spellcheck dictionaries for English are included.

**Hardware support.** Exact firmware for the Intel AX201 Wi-Fi/Bluetooth,
Intel UHD graphics (including GuC/HuC), Intel SOF audio, `intel-microcode`,
`thermald`, `power-profiles-daemon`, PipeWire, WirePlumber, NetworkManager,
BlueZ, and fwupd. There is no Realtek Ethernet firmware, Intel IPU camera
firmware, printer/scanner stack, or WWAN support, because this laptop has none
of those devices.

**Quiet defaults.** No Akonadi, no KDE PIM, no Kontact, no KMail, no Konversation.
No web browser telemetry, no Pocket, no Firefox studies, no default browser
nag. The journal is capped at 200 MB and old packages are cleaned weekly.

**Secure Boot.** The installed system uses Debian's Microsoft-signed shim and
Debian-signed GRUB. The live ISO is built with `--uefi-secure-boot auto` and
includes the same signed boot chain. See [docs/SECUREBOOT.md](docs/SECUREBOOT.md)
for the exact chain and its limits.

## Install Lark

These are the short steps. The complete, non-technical walkthrough is in
[docs/INSTALL.md](docs/INSTALL.md).

1. **Back up your files.** If the disk is encrypted with BitLocker, save the
   recovery key somewhere other than the laptop.
2. **Download** `lark-1.0.0-amd64.iso` and its `.sha256` file.
3. **Check the download.** On Linux:

   ```sh
   sha256sum -c lark-1.0.0-amd64.iso.sha256
   ```

   On Windows PowerShell:

   ```powershell
   Get-FileHash .\lark-1.0.0-amd64.iso -Algorithm SHA256
   ```

   Compare the result with the `.sha256` file. If it differs, download again.
4. **Write the ISO to a USB stick.** Use balenaEtcher, or Rufus in **DD mode**.
   Do not use Rufus ISO mode. An 8 GB stick is enough.
5. **Boot the laptop from the stick.** Tap **F12** at the Dell logo and choose
   the USB device. If Secure Boot is already on, leave it on; if it is off,
   leave it off for this install so the live session and the installed GRUB
   use the same chain.
6. **Choose Install Lark** on the desktop or in the application menu.
7. **Follow the installer.** For a clean install choose **Erase disk**. For a
   dual-boot machine, shrink Windows first and use **Manual partitioning**.
8. **Restart.** Remove the USB stick. Sign in with the account you created.

On first sign-in, Lark applies the wallpaper and desktop tuning, sets the
balanced power profile, and shows a short welcome notification. Open **Lark
Center** on the desktop for the plain-language guide.

### Before you erase Windows

- Copy documents, photos, browser profiles, and licence keys to another drive.
- Suspend BitLocker protection or save the recovery key. Changing the boot
  order or partition table can trigger a BitLocker recovery prompt.
- Turn off **Fast Startup** in Windows power options if you plan to dual boot.
- If the installer cannot see the SSD, check the storage mode in the Dell
  firmware. Linux needs AHCI/NVMe mode, not Intel RST RAID. Changing this on an
  existing Windows install can require a Windows safe-mode boot first.
- A 128 GB disk is small. A clean Lark install needs roughly 8-10 GB; leave
  room for updates, photos, and LibreOffice documents.

## Build the ISO

Building an ISO needs a Linux kernel, loop devices, and root privileges. It
cannot be done natively on Windows. Use one of these routes:

### Option A: Debian 13 host (recommended)

```sh
sudo apt update
sudo apt install -y live-build debootstrap squashfs-tools xorriso \
  isolinux syslinux syslinux-common syslinux-efi \
  grub-efi-amd64-bin grub-efi-amd64-signed shim-signed \
  grub-pc-bin mtools dosfstools \
  zstd xz-utils gzip ca-certificates file fakeroot
cd lark
sudo ./build.sh
```

The ISO and checksum appear in `out/`. The build takes roughly 20-60 minutes on
a fast connection and needs several GB of free space.

### Option B: Docker

```sh
cd lark
make docker
```

This builds a Debian 13 container and runs the build with `--privileged`. Docker
Desktop on Windows can work if its Linux engine is enabled; the build still
runs inside Linux.

### Option C: GitHub Actions

Push the project to a GitHub repository and run the **Build Lark ISO** workflow,
or open **Actions -> Build Lark ISO -> Run workflow**. The ISO and checksum are
uploaded as the `lark-iso` artifact. The workflow is in
`.github/workflows/build-iso.yml`.

### Validate without building

```sh
sudo apt install -y python3-yaml python3-pil
make validate
```

This checks Calamares YAML, JSON, desktop files, Plymouth configuration, shell
syntax, required files, image sizes, package-list duplicates, and (when the
Debian package indices are present) that every package exists in trixie.

### Regenerate artwork

```sh
sudo apt install -y python3-pil
make art
```

`tools/make-artwork.py` draws the wallpaper, installer slides, Plymouth
background, and icons from the Lark palette. It needs Pillow and the fonts
listed in the script.

## Repository map

```text
lark/
├── auto/config                 live-build configuration
├── build.sh                    root-only ISO builder
├── Dockerfile                  Debian 13 builder image
├── Makefile                    iso, docker, validate, art, clean
├── config/
│   ├── package-lists/          live, desktop, hardware, installer packages
│   ├── hooks/                  identity, permissions, cleanup
│   └── includes.chroot/        files copied into the live system
│       ├── etc/                Calamares, SDDM, KDE, systemd, Firefox
│       ├── usr/local/          Lark helper scripts
│       └── usr/share/          branding, help, Plymouth, wallpapers
├── docs/                       hardware, install, testing, packages, build notes
├── tools/                      artwork and offline validation
└── out/                        built ISO and checksum (gitignored)
```

## Design notes

**zram, not disk swap.** `/etc/systemd/zram-generator.conf` creates a zram
device sized at `min(ram / 2, 4096)` MB with zstd compression. Sysctl values
are tuned for compressed RAM: swappiness 180, page-cluster 0, and a small dirty
page budget. Because there is no disk swap, hibernation is intentionally not
offered.

**Noatime and fstrim.** The Calamares fstab module writes `defaults,noatime`.
`fstrim.timer` runs weekly instead of mounting with continuous `discard`.
`lark-apt-clean.timer` runs `apt-get clean` weekly so the package cache does not
grow on the 128 GB disk.

**KWin.** Blur, contrast, slide, wobbly windows, magic lamp, and translucency
are disabled. Animation duration is halved and the compositor is capped at 60
FPS with the low-latency policy. These are conservative settings for Intel UHD
graphics.

**Baloo.** File-name indexing only. Content indexing and the email indexer are
off. This keeps the index small and avoids background disk churn.

**S3 suspend only.** The Latitude 3120 firmware exposes S3, not S0ix.
`mem_sleep_default=deep` and `sleep.conf.d/10-lark.conf` force deep suspend, so
the lid and idle timeouts reach the low-power state the firmware actually
supports. Hibernation is disabled because there is no disk swap.

**Hardware video.** `i915.enable_guc=2` loads the GuC/HuC firmware on Jasper
Lake. HuC enables low-power hardware video encode and other media-engine
features; Intel recommends it for Jasper Lake VA-API. Firefox VA-API and the
Intel media driver use the same engine.

**AX201 power saving off.** `iwlwifi.power_save=0` and
NetworkManager `wifi.powersave=2` trade a small amount of battery for a Wi-Fi
link that does not stall. The AX201 on this platform is known to drop packets
when runtime power saving is enabled.

**Firefox.** VA-API, WebRender, tracking protection, and tab unloading on low
memory are enabled. Telemetry, studies, Pocket, and the default-browser prompt
are disabled by policy.

**No KDE PIM.** Akonadi, KMail, Kontact, KOrganizer, and KAddressBook are not
installed. This removes a large set of background services that most people
never use.

**Secure Boot.** The live ISO includes `shim-signed` and
`grub-efi-amd64-signed`. Calamares uses Debian's normal `grub` bootloader path,
so `grub-install` selects the signed shim and GRUB when the live media was
started with Secure Boot on. The firmware trusts Microsoft's UEFI CA, which
signs Debian's shim; shim then loads Debian-signed GRUB. See
[docs/SECUREBOOT.md](docs/SECUREBOOT.md) for validation and fallback.

## Documentation

- [Hardware and tuning](docs/HARDWARE.md) - what the reference laptop is and
  why each setting exists.
- [Install guide](docs/INSTALL.md) - the long, plain-language version.
- [Testing](docs/TESTING.md) - live-session, installer, and post-install checks.
- [Packages](docs/PACKAGES.md) - the package set and how to change it.
- [Customizing](docs/CUSTOMIZE.md) - branding, apps, Calamares, and rebuilds.
- [Secure Boot](docs/SECUREBOOT.md) - the signed chain and its limits.
- [CRAM decision](docs/CRAM.md) - why the proposed compressed-RAM kernel
  feature is not used, and what Lark uses instead.

## Known limitations

- **Hibernation is not supported.** Use suspend; the lid closes to suspend and
  the system resumes on open.
- **Secure Boot is designed, not yet proven on this exact laptop.** Test it
  before relying on it; the firmware fallback is to disable Secure Boot and
  boot the installed system normally.
- **The live installer needs a graphical session.** It launches from the live
  desktop. There is no text-mode installer.
- **This is a one-laptop build, not a generic distro.** It is tuned for the
  Latitude 3120 and omits firmware and drivers for hardware this unit does not
  have. Other Intel/AMD laptops may boot, but are not the target.
- **Printing and scanning are intentionally absent.** There is no CUPS, SANE,
  Avahi, print manager, or scanner app in the package set. Add them later if a
  printer enters the picture; see [docs/PACKAGES.md](docs/PACKAGES.md).
- **UEFI install only.** The live USB can boot in legacy mode, but the installer
  no longer carries `grub-pc`.
- **Suspend is S3 only.** Do not expect s2idle or hibernation on this firmware.
- **No NVIDIA driver, no Broadcom Wi-Fi firmware, no VirtualBox guest modules.**
- **The ISO is large for a 'lightweight' distro.** KDE, Firefox, LibreOffice,
  fonts, and firmware dominate the size. The running system is the part that
  was made light.
- **No automatic snapshots.** Back up before installing and before major
  changes. Timeshift is not included by default.

## Credits

Lark stands on Debian, KDE, Calamares, Plymouth, and many other free software
projects. Debian packages retain their own copyright and licence files under
`/usr/share/doc/`. The Lark name, palette, wallpaper, installer branding, and
the original helper scripts are distributed under the MIT licence in
[LICENSE](LICENSE). The Plymouth spinner frames copied into the theme at build
time come from `plymouth-themes` and are GPL-licensed; the Lark background,
logo, and theme configuration are original.

Lark is not affiliated with Dell, Microsoft, or the Debian Project.

---

*Light by nature.*