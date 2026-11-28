# CRAM: why Lark does not use it

CRAM is a proposed Linux kernel memory feature, not a distribution, a package,
or a setting you can turn on in Debian 13. It is unrelated to CRAMFS, the old
compressed read-only filesystem. It was researched for Lark because
"compressed RAM" sounds like an obvious win on an 8 GB laptop. On this specific
Latitude 3120 it cannot be implemented, and pretending otherwise would make the
build worse.

## What CRAM actually is

CRAM is a patch series from Gregory Price (Meta) that adds a **private memory
node** concept to Linux. The kernel patch set introduces:

- a new `N_MEMORY_PRIVATE` NUMA node type;
- private NUMA nodes that are not used for ordinary allocations;
- a `mm/cram.c` layer that moves pages into a hardware-backed compressed
  memory device and brings them back on access;
- a memory tier that sits between DRAM and swap.

The important part is **hardware-backed**. CRAM is designed for systems that
expose a compressed-memory device through a private memory node, not for using
the CPU to compress ordinary DDR4/LPDDR4X pages. The RFC describes near-DRAM
read latency only in that hardware-assisted setup.

As of the v4 RFC (27 patches, February 2026), CRAM is **not upstream** and has no
Debian package, no stable kernel backport, and no supported userspace control
interface. It is an RFC: a design under review, not a feature you can enable.

## Why it does not fit this laptop

The Latitude 3120 has 8 GB of soldered **LPDDR4X-4267** attached directly to the
Jasper Lake SoC. It has:

- no CXL or other private memory device;
- no hardware compressed-memory engine exposed to the OS;
- no firmware ACPI table describing a private NUMA node;
- no supported way to tell the kernel that part of its DRAM is a CRAM device.

Without that hardware, the CRAM patches have nothing to bind to. Patching a
Debian kernel would not create the missing device, and a software emulation
would just be a slower zram with extra complexity. The 452x read figure that
circulated with the RFC is a microbenchmark against zram in a specific
hardware-offload configuration, and the write gains are much smaller; it is not
a general "8 GB becomes 16 GB" claim.

The practical result: **CRAM is not implementable on this machine today.**

## What Lark uses instead

Lark already uses **zram**, the supported Linux compressed-RAM mechanism that
works on ordinary hardware:

```ini
# /etc/systemd/zram-generator.conf
[zram0]
zram-size = min(ram / 2, 4096)
compression-algorithm = zstd
swap-priority = 100
fs-type = swap
```

With 8 GB of RAM this creates a 4 GB zram swap device, compresses cold pages
with zstd, and keeps the NVMe SSD out of the swap path. The sysctl profile
(`vm.swappiness=180`, `vm.page-cluster=0`) is tuned for that device. There is no
disk swap and therefore no hibernation.

Check it on a running system:

```sh
zramctl
swapon --show
cat /proc/sys/vm/swappiness
```

You should see `/dev/zram0` as swap and a swappiness of 180.

## Could it be added later?

Only if three things change together:

1. CRAM is merged upstream and shipped in a Debian kernel Lark can use.
2. The laptop is replaced with hardware that exposes a supported private
   compressed-memory device.
3. That hardware's firmware and kernel support are mature enough for a daily
   driver.

None of those is true for the Latitude 3120. Tracking the RFC is reasonable;
shipping it is not.

## Sources

- LWN, "CRAM: compressed RAM for Linux" (RFC coverage):
  <https://lwn.net/Articles/1059885/>
- Phoronix, "Linux CRAM Compressed RAM Support" (performance summary and
  caveats): <https://www.phoronix.com/news/Linux-CRAM-Compressed-RAM>
- The RFC v4 patch series discussion on LKML, February 2026.

These are external, changing sources. The RFC may be revised or rejected; the
hardware conclusion for this laptop will not change.
