#!/bin/bash
set -euxo pipefail

ROOT="${1:?rootfs directory}"
IMG="${2:-/tmp/lark-root.img}"
SIZE="${3:-7G}"

# Installed-system identity and root filesystem.
cat > "$ROOT/etc/fstab" <<'EOF'
LABEL=LARKROOT / ext4 defaults,noatime 0 1
EOF
echo lark > "$ROOT/etc/hostname"
cat > "$ROOT/etc/hosts" <<'EOF'
127.0.0.1 localhost
127.0.1.1 lark
::1 localhost ip6-localhost ip6-loopback
EOF

# Create the desktop account. The live image intentionally has no normal user.
if ! chroot "$ROOT" id lark >/dev/null 2>&1; then
  groups=""
  for g in sudo audio video render input plugdev netdev bluetooth lpadmin; do
    if chroot "$ROOT" getent group "$g" >/dev/null 2>&1; then
      groups="${groups:+${groups},}${g}"
    fi
  done
  chroot "$ROOT" useradd -m -s /bin/bash -G "${groups:-sudo}" lark
fi
echo 'lark:lark' | chroot "$ROOT" chpasswd
echo 'lark ALL=(ALL:ALL) ALL' > "$ROOT/etc/sudoers.d/10-lark"
chmod 0440 "$ROOT/etc/sudoers.d/10-lark"

# This is a sole-user laptop: no wallet password prompt, no file indexer, and
# a smaller compressed-swap pool so the desktop leaves more RAM for apps.
mkdir -p "$ROOT/home/lark/.config" "$ROOT/etc/xdg" "$ROOT/etc/systemd/system" "$ROOT/etc/sysctl.d"
cat > "$ROOT/home/lark/.config/kwalletrc" <<'EOF'
[Wallet]
Enabled=false
First Use=false
EOF
cat > "$ROOT/etc/xdg/kwalletrc" <<'EOF'
[Wallet]
Enabled=false
First Use=false
EOF
cat > "$ROOT/home/lark/.config/baloofilerc" <<'EOF'
[Basic Settings]
Indexing-Enabled=false
EOF
cat > "$ROOT/etc/systemd/zram-generator.conf" <<'EOF'
[zram0]
zram-size = min(ram / 4, 2048)
compression-algorithm = zstd
swap-priority = 100
fs-type = swap
EOF
cat > "$ROOT/etc/sysctl.d/90-lark.conf" <<'EOF'
vm.swappiness = 100
vm.page-cluster = 0
vm.watermark_boost_factor = 0
vm.watermark_scale_factor = 125
vm.dirty_bytes = 268435456
vm.dirty_background_bytes = 67108864
vm.vfs_cache_pressure = 50
EOF
chroot "$ROOT" chown -R lark:lark /home/lark/.config
chmod 600 "$ROOT/home/lark/.config/kwalletrc"
for unit in ModemManager.service packagekit.service packagekit-offline-update.service fwupd.service unattended-upgrades.service avahi-daemon.service cups.service cups-browsed.service; do
  ln -sf /dev/null "$ROOT/etc/systemd/system/$unit"
done

# Sign in automatically once; the user can change the password later.
cat > "$ROOT/etc/sddm.conf.d/20-lark-autologin.conf" <<'EOF'
[Autologin]
User=lark
Session=plasmax11
Relogin=false
EOF

# Remove live-session wiring and make SDDM the normal display manager.
rm -f "$ROOT/etc/systemd/system/basic.target.wants/live-config.service"
rm -f "$ROOT/etc/systemd/system/display-manager.service"
ln -s /lib/systemd/system/sddm.service "$ROOT/etc/systemd/system/display-manager.service"
rm -f "$ROOT/etc/machine-id"
chroot "$ROOT" systemd-machine-id-setup || true

# Drop the live boot/config packages so the generated initramfs does a normal
# root=LABEL=LARKROOT boot. Purge is best-effort because the image is offline.
chroot "$ROOT" apt-get purge -y live-boot live-boot-initramfs-tools live-config live-config-systemd || true

mount --bind /dev "$ROOT/dev"
mount -t proc proc "$ROOT/proc"
mount -t sysfs sys "$ROOT/sys"
mount --bind /run "$ROOT/run"
chroot "$ROOT" update-initramfs -u -k all
sync
umount "$ROOT/run" || true
umount "$ROOT/sys" || true
umount "$ROOT/proc" || true
umount "$ROOT/dev" || true

# A plain ext4 image; written into the unallocated gap as partition payload.
rm -f "$IMG"
truncate -s "$SIZE" "$IMG"
mkfs.ext4 -F -L LARKROOT -d "$ROOT" "$IMG"
e2fsck -fD "$IMG" || true
ls -lh "$IMG"
