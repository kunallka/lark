# Build Lark on any machine with Docker. The build needs --privileged.
FROM debian:trixie

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
      live-build debootstrap squashfs-tools xorriso \
      isolinux syslinux syslinux-common syslinux-efi \
      grub-efi-amd64-bin grub-efi-amd64-signed shim-signed \
      grub-pc-bin mtools dosfstools \
      zstd xz-utils gzip ca-certificates file fakeroot sudo bash \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY . /build
RUN chmod +x /build/auto/config /build/build.sh

CMD ["/build/build.sh"]
