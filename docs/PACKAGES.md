# Packages

Lark installs a curated subset of Debian 13 (trixie) packages. The lists in
`config/package-lists/` are the source of truth; there is no meta-package and no
hidden package resolution.

## The four lists

| File | Purpose |
|---|---|
| `00-live.list.chroot` | Live boot, base utilities, apt, networking tools, and the update helper |
| `10-desktop.list.chroot` | Plasma 6, KDE apps, Firefox, LibreOffice, fonts, Plymouth |
| `20-hardware.list.chroot` | Exact firmware, graphics, audio, Wi-Fi, Bluetooth, fwupd |
| `30-installer.list.chroot` | Calamares, signed shim/GRUB, efibootmgr, os-prober |

All four lists are present in the live system and in the installed system. The
Calamares `packages` module removes the live-only packages during installation;
it deliberately leaves Calamares installed so later installer modules can run.

## Counts and size

After the current edits the lists contain **187 package entries**. The exact
count is printed by:

```sh
python3 tools/validate.py
```

The installed footprint is roughly 8-10 GB, depending on language files and
update state. The ISO is larger because it carries the live system, installer,
and compressed squashfs. Most of the size is:

- Firefox ESR and its libraries;
- LibreOffice Writer/Calc/Impress;
- KDE Plasma, Qt 6, and KDE Frameworks;
- Noto fonts and emoji;
- Intel firmware and Intel microcode.

## What is deliberately included

### Desktop

`plasma-desktop`, `plasma-workspace`, `plasma-desktoptheme`,
`plasma-integration`, `kwin-wayland`, `kwin-x11`, `ksystemstats`,
`plasma-systemmonitor`, `systemsettings`, `kinfocenter`, `kscreen`,
`powerdevil`, `kde-config-screenlocker`, `kde-config-sddm`,
`kde-config-gtk-style`, `kde-config-updates`, `kde-cli-tools`, `breeze`,
`breeze-gtk-theme`, `polkit-kde-agent-1`, `xdg-desktop-portal-kde`,
`xdg-desktop-portal-gtk`, `qt6-wayland`, `xwaylandvideobridge`.

### Everyday apps

`dolphin`, `konsole`, `ark` (with `p7zip-full`), `gwenview`, `okular`,
`kate`, `kcalc`, `kde-spectacle`, `haruna`, `filelight`,
`kimageformat6-plugins`, `kdegraphics-thumbnailers`, `ffmpegthumbs`,
`qt6-image-formats-plugins`, `firefox-esr`, `libreoffice-writer`,
`libreoffice-calc`, `libreoffice-impress`, `libreoffice-kf6`,
`libreoffice-gtk3`, `hunspell-en-us`, `hyphen-en-us`, `mythes-en-us`.

`libreoffice-kf6` gives LibreOffice the native KDE file dialog; `libreoffice-gtk3`
is a fallback for GTK integration. Firefox is the default browser and Haruna is
the default video/audio player.

### Hardware

`linux-image-amd64`, `firmware-linux-free`, `firmware-iwlwifi`,
`firmware-intel-graphics`, `firmware-intel-sound`, `firmware-sof-signed`,
`intel-microcode`, `intel-media-va-driver`, `mesa-va-drivers`, `vainfo`,
`libavcodec-extra`, `thermald`, `power-profiles-daemon`, `upower`,
`systemd-oomd`, `systemd-timesyncd`, `systemd-zram-generator`, `accountsservice`.

`firmware-iwlwifi` covers the AX201 Wi-Fi and its `ibt-0040-*` Bluetooth
firmware. `firmware-intel-graphics` supplies the Elkhart/Jasper Lake GuC/HuC
files used by `i915.enable_guc=2`; `firmware-intel-sound` and `firmware-sof-signed`
cover the ALC256/SOF audio path. Realtek NIC firmware and Intel IPU camera
firmware are deliberately absent because this unit has neither device. If your
unit differs, check `lspci -nnk` and add only the matching firmware.

### Networking and audio

`network-manager`, `wpasupplicant`, `iw`, `rfkill`, `bluez`, `bluedevil`,
`bluez-obexd`, `pipewire`, `pipewire-pulse`, `pipewire-alsa`,
`pulseaudio-utils`, `wireplumber`, `alsa-ucm-conf`, `alsa-utils`,
`libspa-0.2-bluetooth`, `udisks2`, `gvfs`, `gvfs-backends`, `gvfs-fuse`.

There is no CUPS, SANE, Avahi, print manager, or scanner app. This laptop has
no printer or scanner; adding the stack later is a normal package addition, not
a hidden dependency.

### Installer and boot

`calamares`, `calamares-settings-debian`, `shim-signed`,
`grub-efi-amd64-signed`, `grub-efi-amd64-bin`, `grub-efi`,
`efibootmgr`, `os-prober`, `parted`, `plymouth`, `plymouth-themes`,
`plymouth-label`.

Lark installs on UEFI only; `grub-pc` is deliberately absent. `shim-signed` and
`grub-efi-amd64-signed` provide the Secure Boot chain. `dosfstools`, `mtools`,
`e2fsprogs`, `cryptsetup`, and `squashfs-tools` come from the live list and are
needed by the installer at runtime.

## What is deliberately excluded

- **Akonadi, KMail, Kontact, KOrganizer, KAddressBook, KAlarm.** The PIM stack
  is large and runs background services. Lark is not a groupware suite.
- **KDE Games, KDE Edu, KDE Multimedia bundles.** They pull in many optional
  dependencies and duplicate apps Lark already has.
- **Snap and Flatpak.** No extra daemon, no app store account, no sandbox
  runtime download. Debian packages and Discover are enough for the reference
  use case.
- **NVIDIA and Broadcom firmware.** Not present on the reference laptop; adding
  them would increase size and support surface.
- **Realtek Ethernet firmware and Intel IPU camera firmware.** The unit has no
  Realtek NIC and its camera is USB UVC, so neither driver/firmware is useful.
- **CUPS, SANE, Avahi, print manager, and scanner apps.** No printer or scanner
  is attached. This also removes their idle services from the installed system.
- **Legacy BIOS install support (`grub-pc`).** The machine is UEFI. The live USB
  can still boot in legacy mode, but Lark installs a UEFI bootloader.
- **Hibernation tooling.** There is no disk swap. zram is the swap device and
  the firmware only exposes S3 suspend.
- **A text-mode installer.** Calamares is graphical and runs from the live
  desktop.
- **A full office/IDE/gaming suite.** LibreOffice covers documents and slides;
  Kate covers text editing. Add what you need from Discover.

## Why `--apt-recommends false`

live-build is configured with `--apt-recommends false`. Every runtime package
Lark needs must be listed explicitly. This is deliberate: Debian's recommends
regularly pull in documentation, extra fonts, and duplicate apps that inflate
the ISO and the installed system.

The cost is that a package's recommended-only feature can be missing. Two
examples handled explicitly:

- `powerdevil` is only recommended by `plasma-workspace`; Lark lists it.
- `kio-extras`, `ksystemstats`, and `systemsettings` are recommends of
  `plasma-workspace`; Lark lists them.

If you add a package that needs a recommended helper, add the helper too rather
than turning recommends back on globally.

## Adding a package

1. Confirm it exists in trixie on a Debian 13 machine:

   ```sh
   apt-cache policy package-name
   apt-cache show package-name | sed -n '1,40p'
   ```

2. Add the exact package name to the right list, one per line.
3. If it provides a desktop entry, check the desktop ID:

   ```sh
   dpkg -L package-name | grep '\.desktop$'
   ```

4. Run validation and rebuild.
5. Test the app in the live session, not only after installation.

Do not add a package to both a list and another list. Validation rejects
duplicates across the four files.

## Removing a package

Remove the line, validate, rebuild, and test the affected feature. Some
packages are pulled in as dependencies even after you remove the explicit line;
check the build log or `apt-cache rdepends` before assuming it is gone.

Never remove these without a replacement plan:

- `sddm` or `plasma-workspace` (no desktop);
- `calamares` or `calamares-settings-debian` (installer modules);
- `shim-signed` or `grub-efi-amd64-signed` (Secure Boot);
- `linux-image-amd64` (no kernel);
- `systemd-zram-generator` (no swap);
- `network-manager` (no Wi-Fi management).

## Changing defaults

Default applications live in
`config/includes.chroot/etc/xdg/mimeapps.list`. The desktop IDs must match the
installed `.desktop` files. For example, Haruna's ID is
`org.kde.haruna.desktop`; Dolphin's is `org.kde.dolphin.desktop`.

KDE look and behaviour live in `config/includes.chroot/etc/xdg/`
(`kdeglobals`, `kwinrc`, `baloofilerc`, `kwalletrc`, `kscreenlockerrc`,
`powermanagementprofilesrc`).

## Package licences

Each Debian package keeps its own copyright and licence. Installed systems have
the full texts under `/usr/share/doc/<package>/copyright`. Lark's original
files are MIT-licensed; see [../LICENSE](../LICENSE). The ISO is a collection,
not a relicensing of Debian.