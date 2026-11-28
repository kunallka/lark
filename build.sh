#!/bin/bash
# Build the Lark ISO. Must run as root on Debian 13 (or in the Docker image).
set -euo pipefail

cd "$(dirname "$0")"

if [ "$(id -u)" -ne 0 ]; then
  echo "Run as root: sudo ./build.sh" >&2
  echo "Or use: make docker" >&2
  exit 1
fi

for tool in lb debootstrap xorriso mksquashfs; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing build tool: $tool" >&2
    echo "Install: apt-get install live-build debootstrap squashfs-tools xorriso" >&2
    exit 1
  fi
done

# Windows checkouts lose executable bits; restore the files live-build runs.
chmod +x auto/config build.sh
find config/hooks -type f -name '*.hook.chroot' -exec chmod +x {} +
find config/includes.chroot/usr/local -type f -exec chmod +x {} +

VERSION="$(tr -d '[:space:]' < VERSION)"
echo "Building Lark $VERSION"

# A clean config avoids stale package lists and old chroot settings.
lb clean --purge >/dev/null 2>&1 || true
lb config
lb build 2>&1 | tee build.log

iso="$(find . -maxdepth 1 -name '*.hybrid.iso' -print -quit)"
if [ -z "$iso" ]; then
  echo "Build finished without producing an ISO." >&2
  exit 1
fi

mkdir -p out
target="out/lark-${VERSION}-amd64.iso"
mv "$iso" "$target"
chmod 0644 "$target"
( cd out && sha256sum "$(basename "$target")" > "$(basename "$target").sha256" )

echo
echo "ISO:      $target"
echo "Checksum: $target.sha256"
echo "Write it to a USB stick with balenaEtcher, Rufus (DD mode), or dd."
