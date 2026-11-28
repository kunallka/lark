# Install Lark

This is the complete, plain-language install guide. It is written for someone
who has used Windows but has never installed Linux. Read the whole page once
before you start.

Lark installs from a USB stick. The installer runs from a temporary live desktop,
so you can try Wi-Fi, sound, and the touchpad before changing the disk.

## What you need

- The Dell Latitude 3120 (or a similar 64-bit laptop).
- A USB stick of **8 GB or more**. Everything on it will be erased.
- A charger. Do not install on battery power.
- About 45-90 minutes, including the download and updates.
- A second drive, cloud account, or external disk for your backups.
- Your Windows BitLocker recovery key, if BitLocker is on.
- The Wi-Fi password, if you want updates during installation.

## Step 1: Back up first

Do this before you download anything.

1. Copy **Documents, Desktop, Downloads, Pictures, Videos, and Music** to an
   external drive or cloud account.
2. Export browser bookmarks and passwords. Firefox and Chrome both have an
   export option in their settings.
3. Write down licence keys for paid software.
4. If the laptop is encrypted with BitLocker, open **Manage BitLocker** in
   Windows and save or print the recovery key. Keep it off the laptop.
5. If you plan to keep Windows, create a Windows recovery USB and write down
   your Windows account details.

The erase-disk install removes **everything** on the selected disk. There is no
undo and no automatic snapshot in Lark 1.0.

## Step 2: Download and verify

Download both files from the same place:

- `lark-1.0.0-amd64.iso`
- `lark-1.0.0-amd64.iso.sha256`

### On Windows

Open PowerShell in the Downloads folder and run:

```powershell
Get-FileHash .\lark-1.0.0-amd64.iso -Algorithm SHA256
Get-Content .\lark-1.0.0-amd64.iso.sha256
```

The long hexadecimal string from the first command must match the one at the
start of the `.sha256` file. Case does not matter. If it does not match, delete
the download and try again.

### On Linux

```sh
cd ~/Downloads
sha256sum -c lark-1.0.0-amd64.iso.sha256
```

You should see `OK`. A checksum mismatch means the file is corrupt or was
tampered with; do not write it to a USB stick.

## Step 3: Make the USB stick

Use one of these tools. Both write the ISO exactly as it is; do not unpack it
and do not copy it as a normal file.

### balenaEtcher (Windows, macOS, Linux)

1. Open balenaEtcher.
2. Choose **Flash from file** and select the ISO.
3. Choose the USB stick. Check the size and drive letter twice.
4. Click **Flash**. Approve the administrator prompt if asked.
5. When it finishes, close Etcher and unplug the stick.

### Rufus (Windows)

1. Open Rufus.
2. Choose the USB stick under **Device**.
3. Choose the ISO under **Boot selection**.
4. Leave **Partition scheme** as **GPT** for a UEFI laptop.
5. When Rufus asks, choose **Write in DD mode**, not ISO mode.
6. Click **Start** and confirm the warning.

### `dd` (Linux, advanced)

```sh
lsblk
sudo dd if=lark-1.0.0-amd64.iso of=/dev/sdX bs=8M status=progress conv=fsync
```

Replace `/dev/sdX` with the **whole USB device**, not a partition such as
`/dev/sdX1`. Double-check with `lsblk`; `dd` does not ask for confirmation.

## Step 4: Boot from the stick

1. Plug the stick into the laptop.
2. Shut Windows down completely. Do not use **Restart** if Fast Startup is on;
   use **Shut down**, then power on.
3. Tap **F12** repeatedly at the Dell logo.
4. In the one-time boot menu, choose the USB device. It may appear as
   `UEFI: ...` or by the stick's brand.
5. If the stick is not listed, enter **F2** firmware setup and check that USB
   boot is enabled and the boot mode is UEFI.

The Lark boot menu appears. Choose the first entry, the live system, and press
Enter. If Secure Boot is already enabled, leave it enabled; the live media uses
Debian's signed shim and GRUB. If it is disabled, leave it disabled for the
install and read the next paragraph.

If the laptop refuses to boot the stick with Secure Boot on, see
[SECUREBOOT.md](SECUREBOOT.md). The quick fallback is to disable Secure Boot in
the firmware and boot the stick. If you install that way, leave Secure Boot off:
Debian will have installed the unsigned GRUB, and turning Secure Boot back on
can stop the installed system from booting. To use Secure Boot, install with it
on, or repair the bootloader as described in SECUREBOOT.md first.

## Step 5: Try the live desktop

The live session logs in automatically. You should see the Lark wallpaper, a
panel at the bottom, and an **Install Lark** icon on the desktop.

Before installing, check the things you care about:

- Click the network icon and join Wi-Fi.
- Open **Firefox** and load a page.
- Play a local video or a YouTube video in Firefox.
- Press the volume keys and plug in headphones.
- Move the pointer, tap the touchpad, and type in a text field.
- Close and open the lid once to test suspend/resume.
- Open **Lark Center** on the desktop for the local guide.

If Wi-Fi or sound does not work in the live session, it will not work after
installation either. Note the details and test again after a reboot before you
erase Windows.

## Step 6: Start the installer

Double-click **Install Lark**. If desktop icons are hidden, open the application
menu and search for **Install Lark**.

The installer asks a short series of questions:

1. **Welcome.** Choose your language and click **Next**.
2. **Location.** Pick your region and time zone. The clock uses UTC in the
   firmware and local time in the desktop; this is normal.
3. **Keyboard.** Choose your layout and test it in the box.
4. **Partitions.** See the next section. This is the only destructive step.
5. **Your account.** Enter your name, a username, the computer name (Lark
   suggests `lark`), and a password.
6. **Summary.** Read the disk warning. If it names the wrong disk, go back.
7. **Install.** Wait. Do not close the laptop or remove the USB stick.
8. **Finish.** Choose **Restart now**, remove the stick when prompted, and press
   Enter.

### Partition choices

**Erase disk** is the simple path. It uses the whole selected disk, creates an
EFI system partition on UEFI machines, and formats the rest as ext4. There is no
swap partition; Lark uses zram.

**Install alongside** keeps Windows and shrinks its partition if there is
enough free space. Shrink Windows first from Windows Disk Management; it is
safer and gives you control. Leave at least 20 GB free for Windows.

**Replace a partition** is for an existing Linux installation or a prepared
empty partition.

**Manual partitioning** is for dual boot or a custom layout. You need:

- An existing or new EFI system partition, mounted at `/boot/efi`, 300 MB or
  larger.
- A root partition formatted ext4, mounted at `/`.
- No swap partition. zram handles swap.

### Encryption

The installer can encrypt the system disk. It is a good choice for a laptop
that leaves the house, but there is **no recovery key escrow**. If you forget
the passphrase, the data is gone. For a first install, many people prefer to
skip encryption, finish, and add it later only if they are comfortable with the
trade-off.

If you enable encryption, choose a long passphrase you will remember. You will
type it at every boot, before the desktop appears.

### Account password

Lark requires at least 8 characters. There is no separate root password; your
account uses `sudo` for administrative tasks. Use a password you do not reuse
on websites.

## Step 7: First boot

1. Remove the USB stick.
2. The laptop boots to the Lark sign-in screen. Enter your password.
3. The first-run helper applies the wallpaper, KWin settings, and balanced
   power profile. A notification says the desktop is ready.
4. Connect to Wi-Fi if you have not already.
5. Open **Discover** and install available updates. Reboot if the kernel or
   graphics stack was updated.
6. Open **Lark Center** for a short tour.

### A quick settings tour

- **Network:** click the network icon in the tray.
- **Sound:** click the speaker icon; choose the output and test it.
- **Bluetooth:** click the Bluetooth icon; pair headphones or a mouse.
- **Camera:** the webcam is USB UVC; test it in Firefox or another video app.
- **Displays:** **System Settings -> Display and Monitor**. Keep 100% scale.
- **Power:** **System Settings -> Power Management**; the defaults are already
  tuned. Closing the lid uses S3 deep suspend; hibernation is not available.
- **Printing:** not included. This laptop has no printer; adding CUPS or SANE is
  a manual package install, not part of the default desktop.
- **Updates:** **Discover -> Updates**, or run `sudo apt update && sudo apt full-upgrade`.
- **Apps:** **Discover** for Debian packages. There is no Snap or Flatpak by
  default.

## Dual boot with Windows

1. In Windows, back up and save the BitLocker key.
2. Turn off **Fast Startup**: Control Panel -> Power Options -> Choose what the
   power buttons do -> Change settings that are currently unavailable -> uncheck
   **Turn on fast startup**.
3. Shrink the Windows partition in **Disk Management**. Leave at least 20 GB
   free for Windows and at least 20 GB unallocated for Lark.
4. Boot the Lark USB stick.
5. In the installer, choose **Manual partitioning**.
6. Keep the existing EFI system partition; do **not** format it. Mount it at
   `/boot/efi`.
7. Create an ext4 root partition in the unallocated space and mount it at `/`.
8. Install. GRUB should find Windows through `os-prober`.
9. If Windows disappears from the menu, run `sudo update-grub` in Lark.
10. Windows updates can change the firmware boot order. If Windows starts
    directly, use F12 and choose **debian** or **Lark**.

Never shrink a Windows partition from Linux while Windows is hibernated or has
Fast Startup enabled. That can corrupt the Windows filesystem.

## If something goes wrong

**The installer cannot see the disk.** Check the firmware storage mode. Linux
needs AHCI/NVMe, not Intel RST RAID. Changing it on an existing Windows install
may require booting Windows in safe mode once.

**The laptop boots straight to Windows.** Use F12 and choose the Lark/debian
entry. If it is missing, boot the live USB and run the installer again, or use
`efibootmgr` from the live session.

**Secure Boot error at boot.** See [SECUREBOOT.md](SECUREBOOT.md). The immediate
fallback is to disable Secure Boot, boot Lark, and report the exact message.

**Wi-Fi does not work.** Check `lspci -nnk` for the card and `dmesg` for
firmware errors. Some cards need firmware that is not in the default set.

**The screen is dark after boot.** At the GRUB menu press `e`, add
`nomodeset` to the `linux` line, and boot once. This is a diagnostic, not a
permanent fix; report the graphics hardware.

**You forgot the encryption passphrase.** There is no recovery. Reinstall and
restore from backup.

## After installation

- Create a restore plan: an external drive plus a cloud copy of important files.
- Keep the Lark USB stick or a fresh live USB for rescue.
- Run updates at least weekly. Security updates install automatically, but a
  reboot is still needed for kernel updates.
- Check `fwupd`/Discover for firmware updates. Do not flash firmware on battery.
- If you plan to sell the laptop, erase the disk from the live USB first.

## Getting help

Lark Center has a troubleshooting page. For a bug report, include:

```sh
lscpu
free -h
lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINTS
lspci -nnk
journalctl -b --no-pager | tail -n 100
```

Remove serial numbers and personal information before posting logs publicly.