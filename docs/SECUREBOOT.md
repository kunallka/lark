# Secure Boot

Lark is designed to boot with UEFI Secure Boot enabled, using Debian's signed
shim and signed GRUB. This page explains the chain, how to check it, and what to
do when firmware rejects it.

> **Status:** the configuration and package choices are in place, but the chain
> has **not** been validated on the reference Latitude 3120 in this project.
> Treat the first hardware test as a required release gate. The fallback is
> documented below.

## What Secure Boot does

UEFI Secure Boot checks the signature of the first bootloader with keys stored
in firmware. A typical laptop trusts Microsoft's UEFI CA. Debian's shim is
signed by Microsoft, so firmware can load it. The shim then verifies GRUB, and
GRUB verifies the kernel and initramfs according to its configuration.

Secure Boot is **not** disk encryption. It does not protect files from someone
who removes the SSD, and it does not replace a firmware password. It raises the
bar for boot-path tampering.

## The chain Lark uses

```text
Dell UEFI firmware
  trusts Microsoft UEFI CA
        |
        v
shimx64.efi  (Microsoft-signed Debian shim)
        | verifies
        v
grubx64.efi  (Debian-signed GRUB)
        | loads
        v
vmlinuz + initrd  (Debian kernel/initramfs)
        |
        v
Lark (Debian 13 user space)
```

### Live media

`auto/config` sets:

```text
--bootloaders syslinux,grub-efi
--uefi-secure-boot auto
```

The live package set includes `shim-signed` and `grub-efi-amd64-signed`. With
`auto`, live-build uses the signed EFI boot path when the signed packages are
available. The ISO therefore carries the same shim/GRUB pair used by the
installed system.

### Installed system

Calamares is configured with:

```yaml
efiBootLoader: grub
efiBootloaderId: debian
installEFIFallback: false
```

The named module is `grub`, but on Debian that path is Secure Boot aware:
`grub-install` selects `/usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed` and
`/usr/lib/shim/shimx64.efi.signed` when the signed packages are installed and
the live system was started with Secure Boot enabled. The expected layout is
Debian's standard layout:

```text
/boot/efi/EFI/debian/shimx64.efi
/boot/efi/EFI/debian/grubx64.efi
/boot/efi/EFI/debian/grub.cfg
```

The firmware boot entry points at `\EFI\debian\shimx64.efi`; shim loads
`\EFI\debian\grubx64.efi` from the same directory, and GRUB reads
`\EFI\debian\grub.cfg`. There is no custom ESP staging job. If you boot the
live USB with Secure Boot disabled, `grub-install` may install the unsigned
GRUB instead; install with Secure Boot on, or reinstall the bootloader after
enabling it. To repair the ESP from a working system or live session, run:

```sh
sudo grub-install --efi-directory=/boot/efi --bootloader-id=debian
sudo update-grub
```

Run that with the target filesystems mounted and the signed packages installed;
do not hand-copy random EFI binaries.

The relevant packages are:

- `shim-signed` - `/usr/lib/shim/shimx64.efi.signed`
- `grub-efi-amd64-signed` -
  `/usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed`
- `grub-efi` - GRUB modules and tools
- `grub-efi-amd64-bin` - build-time GRUB EFI binaries

Trixie's `shim-signed` package does **not** ship `mmx64.efi.signed` in this
package set. That means there is no MokManager in the default install. Lark
does not need MOK enrollment for the Debian-signed kernel and modules, but
out-of-tree signed modules (NVIDIA, VirtualBox, some Wi-Fi drivers) will not
work without additional setup. Do not tell users to enroll a random key.

## Firmware settings on the Latitude 3120

1. Power on and tap **F2** for firmware setup.
2. Set **Boot mode** to **UEFI**.
3. Leave **Secure Boot** on.
4. Do not clear or replace the platform keys unless you are deliberately
   setting up custom keys.
5. Set storage to **AHCI/NVMe**, not Intel RST RAID.
6. Save and exit.

Use **F12** for the one-time boot menu. Choose the `UEFI: ...` USB entry, not a
legacy entry.

## Checking Secure Boot after install

Run:

```sh
ls /sys/firmware/efi
efibootmgr -v
journalctl -k --no-pager | grep -i -E 'secure boot|shim|lockdown'
dmesg | grep -i -E 'secure boot|shim|lockdown'
```

Expected:

- `/sys/firmware/efi` exists;
- `efibootmgr -v` shows a `debian` entry pointing at `shimx64.efi`;
- the kernel log does not report a shim or signature verification failure.

If `mokutil` is installed (`sudo apt install mokutil`), `mokutil --sb-state`
prints whether Secure Boot is enabled. It is not part of the default package
set because Lark does not use MOK enrollment.

To inspect the firmware variable directly:

```sh
od -An -t u1 /sys/firmware/efi/efivars/SecureBoot-* | awk '{print $NF}'
```

`1` means enabled, `0` means disabled. The variable may not exist on very old
firmware.

## If Secure Boot rejects the boot

Symptoms:

- firmware says **Security Violation** or **Invalid Signature**;
- the USB stick or installed disk is not listed;
- GRUB starts but the kernel is rejected;
- the laptop loops back to firmware.

Steps:

1. Record the exact message and the firmware version.
2. Re-check that the USB was written in DD mode and boots via UEFI.
3. Try the one-time boot menu and choose the `UEFI:` entry explicitly.
4. If it still fails, **temporarily disable Secure Boot** in firmware.
5. Boot the live USB and install, or boot the installed system.
6. Re-enable Secure Boot after installation and test again.
7. If it fails only after installation, boot with Secure Boot off and collect
   `efibootmgr -v` and the kernel log.

Disabling Secure Boot is a diagnostic and a fallback, not a fix. Do not leave
it off permanently without telling the user.

## Common failure causes

| Cause | What to check |
|---|---|
| USB written in ISO/CSM mode | Rewrite in DD mode; boot the UEFI entry |
| Firmware in Legacy/CSM mode | Switch to UEFI |
| Wrong shim/GRUB path | `efibootmgr -v`; `shimx64.efi`, `grubx64.efi`, and `grub.cfg` under `/boot/efi/EFI/debian/` |
| Unsigned kernel or module | `journalctl -k`; use Debian-signed kernel |
| Custom platform keys | Clear to setup mode only if you know how to restore |
| Firmware bug | Update firmware with fwupd/Dell, then retry |
| Mixed BIOS install | Reinstall in UEFI mode; do not mix |

## Kernel and module signing

Debian signs its kernel packages for Secure Boot. GRUB is configured by
Calamares with `GRUB_ENABLE_CRYPTODISK` automatically when the root is encrypted
and `/boot` is inside it. Do not add unsigned kernels or out-of-tree modules
and expect them to load with Secure Boot on.

If you need an out-of-tree module:

- build it, sign it with a key you control, and enroll the public key through
  MOK; or
- disable Secure Boot for that machine and document the trade-off.

The first option requires MokManager, which is not in the current package set.
Adding `mmx64.efi.signed` and a MOK workflow is a separate project.

## Updates and key rotation

`apt full-upgrade` can update `shim-signed`, `grub-efi-amd64-signed`, and the
kernel. Reboot after those updates and re-check the chain. Debian occasionally
rotates signing keys; a future shim update may require a firmware db update.

`fwupd` can update firmware and the UEFI revocation list (dbx). Do not flash
firmware on battery. A dbx update can revoke an old shim; if the machine stops
booting after a firmware update, use the firmware's recovery options and a
fresh Lark USB.

## Dual boot

Windows and Lark each have their own signed bootloader. The firmware boot order
decides which one starts. GRUB's `os-prober` adds a Windows menu entry, but that
entry chainloads Windows' own boot manager.

Windows updates can change the boot order. If Windows starts directly, use F12
and choose the Lark/debian entry, then fix the order with `efibootmgr`.

## What Secure Boot does not solve

- It does not encrypt the disk. Use LUKS if you need confidentiality at rest.
- It does not stop someone with physical access from changing firmware settings
  unless a firmware password is set.
- It does not validate the running desktop or applications.
- It does not make an unsigned third-party driver safe.

Treat it as one layer, not a complete security model.