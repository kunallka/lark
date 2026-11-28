#!/usr/bin/env python3
"""Offline checks for the Lark project. Run from the project root."""
from pathlib import Path
import configparser, json, lzma, re, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
INC = ROOT / 'config' / 'includes.chroot'
errors = []
warnings = []

def err(msg):
    errors.append(msg)

def warn(msg):
    warnings.append(msg)

def read(path):
    return path.read_text(encoding='utf-8')

# YAML files used by Calamares.
try:
    import yaml
except Exception as exc:
    yaml = None
    warn(f'PyYAML unavailable, skipping YAML parse: {exc}')

if yaml:
    cal = INC / 'etc' / 'calamares'
    yaml_files = [cal / 'settings.conf'] + sorted((cal / 'modules').glob('*.conf'))
    yaml_files += [cal / 'branding' / 'lark' / 'branding.desc']
    for path in yaml_files:
        if not path.exists():
            err(f'missing YAML file: {path.relative_to(ROOT)}')
            continue
        try:
            data = yaml.safe_load(read(path))
        except Exception as exc:
            err(f'YAML parse failed: {path.relative_to(ROOT)}: {exc}')
            continue
        if not isinstance(data, dict):
            err(f'YAML root is not a mapping: {path.relative_to(ROOT)}')

# Key Calamares values that must not silently regress.
if yaml:
    settings = yaml.safe_load(read(INC / 'etc' / 'calamares' / 'settings.conf'))
    if settings.get('branding') != 'lark':
        err('settings.conf must select branding: lark')
    sequence = settings.get('sequence', [])
    names = []
    for step in sequence:
        for key in ('show', 'exec'):
            names.extend(step.get(key, []) or [])
    for required in ['partition', 'unpackfs', 'bootloader', 'packages', 'umount', 'finished']:
        if required not in names:
            err(f'settings.conf sequence is missing {required}')
    if 'shellprocess' in names:
        err('settings.conf should not use custom EFI staging; Debian grub-install handles shim')
    exec_steps = next((step.get('exec', []) for step in sequence if 'exec' in step), [])
    if 'grubcfg' in exec_steps and 'bootloader' in exec_steps:
        if exec_steps.index('grubcfg') > exec_steps.index('bootloader'):
            err('grubcfg must run before bootloader')

    boot = yaml.safe_load(read(INC / 'etc' / 'calamares' / 'modules' / 'bootloader.conf'))
    if boot.get('efiBootLoader') != 'grub':
        err('bootloader.conf must use grub so Debian grub-install installs signed shim/GRUB')
    if boot.get('efiBootloaderId') != 'debian':
        err('efiBootloaderId must be debian for the Debian signed GRUB path')

    dm = yaml.safe_load(read(INC / 'etc' / 'calamares' / 'modules' / 'displaymanager.conf'))
    de = dm.get('defaultDesktopEnvironment', {})
    if de.get('desktopFile') != 'plasma' or de.get('executable') != 'startplasma-wayland':
        err('displaymanager.conf must select the Plasma Wayland session (plasma.desktop)')

    part = yaml.safe_load(read(INC / 'etc' / 'calamares' / 'modules' / 'partition.conf'))
    if part.get('initialSwapChoice') != 'none':
        err('partition.conf should not create disk swap; zram is used')
    if part.get('userSwapChoices') != ['none']:
        err('partition.conf should hide disk swap choices')

    grub = yaml.safe_load(read(INC / 'etc' / 'calamares' / 'modules' / 'grubcfg.conf'))
    params = grub.get('kernel_params', [])
    for required in ('mem_sleep_default=deep', 'i915.enable_guc=2', 'zswap.enabled=0'):
        if required not in params:
            err(f'grubcfg.conf kernel_params is missing {required}')

    services = yaml.safe_load(read(INC / 'etc' / 'calamares' / 'modules' / 'services-systemd.conf'))
    units = {u.get('name'): u.get('action') for u in services.get('units', [])}
    for retired in ('cups.socket', 'cups-browsed.service', 'avahi-daemon.service'):
        if retired in units:
            err(f'services-systemd.conf still enables removed service: {retired}')
    if units.get('NetworkManager-wait-online.service') != 'disable':
        err('services-systemd.conf should disable NetworkManager-wait-online.service')
    if units.get('lark-apt-clean.timer') != 'enable':
        err('services-systemd.conf should enable lark-apt-clean.timer')

    clean_timer = read(INC / 'etc' / 'systemd' / 'system' / 'lark-apt-clean.timer')
    if 'OnCalendar=weekly' not in clean_timer:
        err('lark-apt-clean.timer should run weekly')
    clean_service = read(INC / 'etc' / 'systemd' / 'system' / 'lark-apt-clean.service')
    if '/usr/bin/apt-get clean' not in clean_service:
        err('lark-apt-clean.service should run apt-get clean')

    fstab = yaml.safe_load(read(INC / 'etc' / 'calamares' / 'modules' / 'fstab.conf'))
    if 'noatime' not in fstab.get('mountOptions', {}).get('default', ''):
        err('fstab.conf default mount options should include noatime')
    if 'keyscript' in fstab.get('crypttabOptions', ''):
        err('fstab.conf crypttabOptions must not add a keyscript')

# JSON files.
for path in INC.rglob('*.json'):
    try:
        json.loads(read(path))
    except Exception as exc:
        err(f'JSON parse failed: {path.relative_to(ROOT)}: {exc}')

# Desktop entries.
for path in list(INC.rglob('*.desktop')):
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    try:
        parser.read_string(read(path))
    except Exception as exc:
        err(f'desktop parse failed: {path.relative_to(ROOT)}: {exc}')
        continue
    if 'Desktop Entry' not in parser:
        err(f'missing [Desktop Entry]: {path.relative_to(ROOT)}')
        continue
    entry = parser['Desktop Entry']
    for key in ('Type', 'Name', 'Exec'):
        if key not in entry and entry.get('Type') == 'Application':
            err(f'desktop entry missing {key}: {path.relative_to(ROOT)}')
    if entry.get('Type') == 'Application' and not entry.get('Exec'):
        err(f'desktop entry has empty Exec: {path.relative_to(ROOT)}')

# Plymouth INI.
for path in INC.rglob('*.plymouth'):
    parser = configparser.ConfigParser(interpolation=None)
    try:
        parser.read_string(read(path))
    except Exception as exc:
        err(f'plymouth parse failed: {path.relative_to(ROOT)}: {exc}')

# Package lists: duplicates, malformed names, and (if available) trixie membership.
import glob
packages = []
for path in sorted((ROOT / 'config' / 'package-lists').glob('*.list.chroot')):
    seen = set()
    for line in read(path).splitlines():
        name = line.strip()
        if not name or name.startswith('#'):
            continue
        if name in seen:
            err(f'duplicate package in {path.name}: {name}')
        seen.add(name)
        packages.append((path.name, name))
        if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]+', name):
            err(f'odd package name in {path.name}: {name}')

package_names = {name for _, name in packages}
for required in ('shim-signed', 'grub-efi-amd64-signed'):
    if required not in package_names:
        err(f'package lists are missing the signed Secure Boot component: {required}')
# This build targets one UEFI-only laptop with no printer, scanner, Ethernet,
# IPU camera, or WWAN modem. Do not let generic packages creep back in.
for retired in (
    'grub-pc', 'cups', 'cups-filters', 'cups-browsed', 'cups-pk-helper',
    'printer-driver-gutenprint', 'printer-driver-escpr', 'printer-driver-cups-pdf',
    'avahi-daemon', 'libnss-mdns', 'sane-utils', 'sane-airscan',
    'firmware-realtek', 'firmware-misc-nonfree', 'firmware-intel-misc',
):
    if retired in package_names:
        err(f'package copied for another machine should stay out of Lark: {retired}')
for required in ('firmware-iwlwifi', 'firmware-intel-graphics', 'firmware-sof-signed', 'intel-microcode'):
    if required not in package_names:
        err(f'package lists are missing exact hardware firmware: {required}')

index_dir = ROOT.parent / '_research'
indices = sorted(index_dir.glob('Packages-*.xz')) if index_dir.exists() else []
if indices:
    available = set()
    for index in indices:
        with lzma.open(index, 'rt', encoding='utf-8') as f:
            for para in f.read().split('\n\n'):
                for line in para.splitlines():
                    if line.startswith('Package: '):
                        available.add(line[9:].strip())
                        break
    for source, name in packages:
        if name not in available:
            err(f'package not in trixie indices ({source}): {name}')
else:
    warn('trixie Packages indices not found; package existence was not rechecked')

# Exact-hardware boot and power settings must survive future edits.
auto_config = read(ROOT / 'auto' / 'config')
for required in ('mem_sleep_default=deep', 'i915.enable_guc=2', 'zswap.enabled=0'):
    if required not in auto_config:
        err(f'auto/config live boot arguments are missing {required}')
for rel, needle in (
    ('etc/modprobe.d/lark-i915.conf', 'options i915 enable_guc=2'),
    ('etc/modprobe.d/lark-iwlwifi.conf', 'options iwlwifi power_save=0'),
    ('etc/NetworkManager/conf.d/10-lark.conf', 'wifi.powersave = 2'),
    ('usr/local/bin/lark-first-run', '1366x768.png'),
):
    path = INC / rel
    if not path.exists():
        err(f'missing hardware tuning file: {rel}')
    elif needle not in read(path):
        err(f'hardware tuning missing from {rel}: {needle}')
sleep_path = INC / 'etc' / 'systemd' / 'sleep.conf.d' / '10-lark.conf'
if not sleep_path.exists():
    err('missing sleep.conf.d/10-lark.conf')
else:
    sleep = configparser.ConfigParser(interpolation=None)
    try:
        sleep.read_string(read(sleep_path))
        if sleep.get('Sleep', 'SuspendMode', fallback='') != 'deep':
            err('sleep.conf.d must use SuspendMode=deep for this S3-only firmware')
        if sleep.get('Sleep', 'AllowHibernation', fallback='') != 'no':
            err('sleep.conf.d should disable hibernation')
    except Exception as exc:
        err(f'sleep.conf.d parse failed: {exc}')

# Images and their expected dimensions.
try:
    from PIL import Image
except Exception:
    Image = None
    warn('Pillow unavailable, skipping image dimension checks')
if Image:
    expected = {
        INC / 'etc' / 'calamares' / 'branding' / 'lark' / 'lark-logo.png': (256, 256),
        INC / 'etc' / 'calamares' / 'branding' / 'lark' / 'welcome.png': (457, 300),
        INC / 'usr' / 'share' / 'wallpapers' / 'Lark' / 'contents' / 'images' / '1920x1080.png': (1920, 1080),
        INC / 'usr' / 'share' / 'wallpapers' / 'Lark' / 'contents' / 'images' / '1366x768.png': (1366, 768),
        INC / 'usr' / 'share' / 'plymouth' / 'themes' / 'lark' / 'background.png': (1366, 768),
    }
    for n in range(1, 5):
        expected[INC / 'etc' / 'calamares' / 'branding' / 'lark' / f'slide{n}.png'] = (800, 480)
    for path, size in expected.items():
        if not path.exists():
            err(f'missing image: {path.relative_to(ROOT)}')
            continue
        try:
            with Image.open(path) as im:
                if im.size != size:
                    err(f'wrong image size {im.size}, expected {size}: {path.relative_to(ROOT)}')
        except Exception as exc:
            err(f'image open failed: {path.relative_to(ROOT)}: {exc}')

# Shell syntax. Git for Windows supplies bash; Debian has it too.
def check_shell(path):
    if not path.exists():
        err(f'missing shell script: {path.relative_to(ROOT)}')
        return
    proc = subprocess.run(['bash', '-n', str(path)], capture_output=True, text=True)
    if proc.returncode != 0:
        err(f'shell syntax failed: {path.relative_to(ROOT)}: {proc.stderr.strip()}')

check_shell(ROOT / 'auto' / 'config')
check_shell(ROOT / 'build.sh')
for path in sorted((ROOT / 'config' / 'hooks').rglob('*')):
    if path.is_file():
        check_shell(path)
for path in sorted((INC / 'usr' / 'local' / 'bin').glob('*')) + sorted((INC / 'usr' / 'local' / 'sbin').glob('*')):
    check_shell(path)

# Makefile recipes must start with a real tab, not the two characters "\t".
for line in read(ROOT / 'Makefile').splitlines():
    if line.startswith('    ') or line.startswith('\\t'):
        err('Makefile recipe is not indented with a real tab')
        break

# QML rough brace balance and alignment enum validity.
qml = read(INC / 'etc' / 'calamares' / 'branding' / 'lark' / 'show.qml')
if qml.count('{') != qml.count('}'):
    err('show.qml braces are unbalanced')
valid_alignments = {'Text.AlignLeft', 'Text.AlignRight', 'Text.AlignHCenter', 'Text.AlignJustify'}
for lineno, line in enumerate(qml.splitlines(), 1):
    match = re.search(r'horizontalAlignment:\s*([A-Za-z0-9_.]+)', line)
    if match and match.group(1) not in valid_alignments:
        err(f'show.qml has an invalid horizontalAlignment on line {lineno}: {match.group(1)}')

# Required user-facing files.
for rel in [
    'usr/share/lark/help/index.html',
    'usr/share/lark/lark-logo.svg',
    'etc/firefox-esr/policies/policies.json',
    'usr/share/icons/hicolor/scalable/apps/lark.svg',
    'usr/share/plymouth/themes/lark/lark.plymouth',
    'usr/share/wallpapers/Lark/metadata.json',
    'usr/local/bin/lark-install',
    'usr/local/bin/lark-first-run',
    'etc/calamares/modules/bootloader.conf',
]:
    if not (INC / rel).exists():
        err(f'missing required file: {rel}')

# Python helper compiles.
for path in sorted((ROOT / 'tools').glob('*.py')):
    proc = subprocess.run([sys.executable, '-m', 'py_compile', str(path)], capture_output=True, text=True)
    if proc.returncode != 0:
        err(f'python compile failed: {path.name}: {proc.stderr.strip()}')

print(f'Checked {len(packages)} package entries.')
for warning in warnings:
    print('WARNING:', warning)
if errors:
    print()
    for error in errors:
        print('ERROR:', error)
    sys.exit(1)
print('All Lark checks passed.')
