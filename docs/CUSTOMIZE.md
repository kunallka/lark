# Customizing Lark

This page is for changing the distribution itself. If you only want to change
your own desktop, use **System Settings** or **Lark Center**; those changes do
not require a rebuild.

## Palette and voice

| Token | Value | Used for |
|---|---|---|
| Ink | `#0B1F26` | Primary text, dark panels, logo |
| Deep teal | `#12343B` | Panel depth, progress background |
| Mint | `#6FD3C3` | Accent, progress bar, highlights |
| Sand | `#F4E9D8` | Warm background fields |
| Coral | `#F28C6B` | Small emphasis, warning accents |

Keep the voice short and literal: **Wi-Fi**, **Sound**, **Files**, **Install
Lark**, **Back up your files**. Avoid words like *provision*, *orchestrate*, or
*configuration management* in user-facing pages.

## Artwork

All generated art is produced by `tools/make-artwork.py`. It writes:

- KDE wallpapers at 1920x1080 and 1366x768;
- Calamares slides at 800x480, `welcome.png` at 457x300, and a 256x256 logo;
- the Plymouth background at 1366x768 (the native panel);
- hicolor app icons and the Lark SVG marks.

Run:

```sh
sudo apt install -y python3-pil
make art
python3 tools/validate.py
```

The script needs the fonts it names (Segoe UI / Arial / Calibri on the current
development host, or installed Noto/Cantarell on Linux). If a font is missing,
Pillow falls back; check the output rather than assuming it looks right.

Sources of truth:

| Asset | Path |
|---|---|
| KDE wallpaper | `config/includes.chroot/usr/share/wallpapers/Lark/` |
| Calamares branding | `config/includes.chroot/etc/calamares/branding/lark/` |
| Plymouth theme | `config/includes.chroot/usr/share/plymouth/themes/lark/` |
| App icon | `config/includes.chroot/usr/share/icons/hicolor/` |
| Help page | `config/includes.chroot/usr/share/lark/help/index.html` |

After changing an image, update the expected dimensions in
`tools/validate.py` or the validation will fail (by design).

The Lark Center page embeds the mark as a base64 SVG data URI so it still works
when opened alone from a live session. If you change `lark-logo.svg`, regenerate
that data URI too, or switch the page to a relative image and ship the SVG next
to it.

## Branding text

The visible product strings live in:

- `config/includes.chroot/etc/calamares/branding/lark/branding.desc`
- `config/includes.chroot/etc/os-release`-equivalent block in
  `config/hooks/normal/0100-lark-identity.hook.chroot`
- `config/includes.chroot/etc/lark-release`
- `config/includes.chroot/usr/share/lark/help/index.html`
- `README.md` and `docs/`

Search for `Lark`, `lark`, and `Light by nature` before a release:

```sh
grep -RIn --exclude-dir=.git --exclude-dir=out --exclude-dir=_research \
  -E 'Lark|Light by nature|1\.0' .
```

Keep `componentName: lark` and the directory name `lark` aligned. Calamares
looks up the branding component by name.

## Calamares

The installer configuration is in
`config/includes.chroot/etc/calamares/`.

### Sequence

`settings.conf` lists the pages and jobs. Lark's sequence follows Debian's
Calamares 3.3 sequence:

```text
partition -> mount -> unpackfs -> luksbootkeyfile -> dpkg-unsafe-io ->
sources-media -> machineid -> fstab -> locale -> keyboard -> localecfg ->
users -> displaymanager -> networkcfg -> hwclock -> services-systemd ->
bootloader-config -> grubcfg -> bootloader -> packages ->
plymouthcfg -> initramfscfg -> initramfs -> dpkg-unsafe-io-undo ->
sources-media-unmount -> sources-final -> umount
```

`modules-search` includes `/usr/lib/calamares/modules` (Debian's helper modules
such as `bootloader-config` and `sources-final`) and the multiarch path. Do not
remove those paths. Do not re-add an `instances:` block for `sources-media-unmount`;
Debian ships it as its own module, not an instance of `sources-media`.

### Modules

Lark overrides only the modules that need Lark-specific values:

- `partition.conf`: EFI size, ext4, no disk swap, LUKS on, LVM off.
- `fstab.conf`: `defaults,noatime`.
- `users.conf`: hostname `lark`, sudo group, 8-character minimum.
- `bootloader.conf`: `grub`, `efiBootloaderId: debian`. Debian's
  `grub-install` selects the signed shim/GRUB pair when the signed packages are
  installed and Secure Boot was on for the live session.
- `grubcfg.conf`: quiet/splash, S3 deep suspend, GuC/HuC, zswap off,
  3-second menu, os-prober enabled.
- `packages.conf`: remove live packages; keep Calamares.
- `services-systemd.conf`: enable fstrim, Bluetooth, power, thermal, oomd,
  timesync, NetworkManager, SDDM; disable NetworkManager-wait-online. CUPS and
  Avahi are intentionally not installed.
- `plymouthcfg.conf`: theme `lark`.
- `welcome.conf`: 12 GB disk, 1.5 GB RAM, no promo links.
- `finished.conf`: offer restart.

Everything else comes from `calamares-settings-debian` or Calamares core. This
is deliberate: Debian's defaults are known-good for Debian.

### Changing the install flow

Add a view page to the first `show:` list and to the sequence only if it is a
view module. Job modules go in `exec:`. Keep `partition`, `unpackfs`,
`bootloader`, `packages`, `umount`, and `finished` in the sequence.

If you add a module after `packages`, make sure it does not depend on a package
that `packages` removes.

### Branding

`branding.desc` controls the product name, window size, sidebar colors, logo,
welcome image, and slideshow. `show.qml` controls the four slides. The slides
are 800x480 images and use dark ink text on Calamares' light content background.
Check them at the installer's 800x580 window size.

`slideshowAPI: 2` requires the `Presentation`/`Slide` QML API and
`import calamares.slideshow 1.0`. Keep the `Timer` `running: true` or the
slideshow will not advance.

## Packages and defaults

See [PACKAGES.md](PACKAGES.md) for package lists, recommends policy, and how to
add an app. Default applications live in
`config/includes.chroot/etc/xdg/mimeapps.list`.

After adding a desktop app, test its desktop ID:

```sh
dpkg -L package-name | grep '\.desktop$'
```

and use that ID in `mimeapps.list` and in desktop shortcuts.

## Hooks

`config/hooks/normal/0100-lark-identity.hook.chroot` runs inside the chroot at
build time. It writes `/etc/os-release`, `/etc/lsb-release`, `/etc/issue`, and
`/etc/lark-release`; fixes executable bits; enables `pam_kwallet5`; installs the
Plymouth theme; and enables services.

`config/hooks/normal/0300-lark-cleanup.hook.chroot` clears apt lists and caches
so they do not land in the squashfs.

Hooks are shell scripts; keep `set -eu`, quote paths, and avoid interactive
commands. `build.sh` restores their executable bits before `lb build`.

## Live-build

`auto/config` is the only place to change the build's base, bootloaders,
compression, mirrors, or image name. It uses `lb config noauto` to avoid
recursing into itself.

Useful commands:

```sh
sudo lb clean --purge      # remove chroot, binary, cache, config
lb config                  # regenerate config from auto/config
sudo lb build              # full build
sudo lb build 2>&1 | tee build.log
```

`build.sh` does the clean/config/build dance for you and moves the ISO to
`out/lark-<version>-amd64.iso`.

Changing the Debian release means changing `--distribution` and testing every
package name. Do not mix trixie and forky repositories in one image.

## Versioning and release

1. Update `VERSION` (for example `1.0.1`).
2. Update `/etc/os-release`, `/etc/lark-release`, and the docs strings.
3. Run `python3 tools/validate.py`.
4. Build on Debian 13, in Docker, or in GitHub Actions.
5. Verify the ISO checksum.
6. Test the live session, install, first boot, and Secure Boot.
7. Tag the release and attach the ISO and `.sha256`.

The ISO filename uses `VERSION`; the Calamares branding uses its own `version`
string. Keep them consistent.

## Localization

Calamares and Plasma are translated by their upstream projects. Lark does not
ship a separate translation team. If you need another language:

- add the matching `task-<language>-desktop` or localization packages, or
- install language packs from Discover after installation.

Lark's own help page and `README` are English. Translating the help page means
editing `index.html` directly; keep the layout and test long strings.

## Secure Boot changes

Do not change `efiBootLoader: grub` or `efiBootloaderId: debian` without
reading [SECUREBOOT.md](SECUREBOOT.md). The shim/GRUB paths are Debian-specific.
Replacing them with self-signed keys requires enrolling a MOK, which the
current `shim-signed` package does not fully support (no `mmx64.efi.signed`).

## Before you publish a fork

- Rename the distro, not just the wallpaper. Update `lark` paths, package
  names, help page, and installer branding.
- Check the Debian trademark and redistribution guidance for any Debian marks.
- Keep the licence notices for Debian, KDE, Calamares, Plymouth, and fonts.
- Publish the ISO checksum and a reproducible build recipe.
- Do not claim hardware support you have not tested.