#!/usr/bin/env python3
"""Generate Lark's original artwork (CC0). Requires Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, shutil

ROOT = Path(__file__).resolve().parents[1]
INC = ROOT / 'config' / 'includes.chroot'
BRAND = INC / 'etc' / 'calamares' / 'branding' / 'lark'
PLY = INC / 'usr' / 'share' / 'plymouth' / 'themes' / 'lark'
WALL = INC / 'usr' / 'share' / 'wallpapers' / 'Lark' / 'contents' / 'images'
ICONS = INC / 'usr' / 'share' / 'icons' / 'hicolor'
LARK = INC / 'usr' / 'share' / 'lark'

INK = (11, 31, 38)
DEEP = (18, 52, 59)
MINT = (111, 211, 195)
SAND = (244, 233, 216)
CORAL = (242, 140, 107)
MUTED = (157, 184, 182)
WHITE = (255, 255, 255)

FONT_DIRS = [Path('C:/Windows/Fonts'), Path('/usr/share/fonts/truetype/dejavu'),
             Path('/usr/share/fonts/truetype/noto'), Path('/usr/share/fonts/truetype/liberation2')]

def find_font(names):
    for directory in FONT_DIRS:
        for name in names:
            path = directory / name
            if path.exists():
                return str(path)
    return None

F_REG = find_font(['segoeui.ttf', 'DejaVuSans.ttf', 'NotoSans-Regular.ttf', 'LiberationSans-Regular.ttf'])
F_BOLD = find_font(['segoeuib.ttf', 'DejaVuSans-Bold.ttf', 'NotoSans-Bold.ttf', 'LiberationSans-Bold.ttf']) or F_REG
F_LIGHT = find_font(['segoeuil.ttf', 'DejaVuSans-ExtraLight.ttf', 'NotoSans-Light.ttf', 'LiberationSans-Regular.ttf']) or F_REG

def font(path, size):
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()

def gradient(size, top, bottom):
    w, h = size
    strip = Image.new('RGB', (1, h))
    px = strip.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return strip.resize((w, h), Image.Resampling.BILINEAR)

def rounded_mask(size, radius):
    mask = Image.new('L', size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask

def background(size):
    w, h = size
    img = gradient(size, INK, DEEP).convert('RGBA')
    glow = Image.new('RGBA', size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((int(w * 0.52), int(-h * 0.38), int(w * 1.25), int(h * 0.55)),
               fill=(111, 211, 195, 20))
    glow = glow.filter(ImageFilter.GaussianBlur(int(w * 0.06)))
    img = Image.alpha_composite(img, glow)
    lines = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    cx, cy = int(w * 0.83), int(h * 0.16)
    for r, alpha, width in [(int(w * 0.44), 42, max(1, w // 900)),
                            (int(w * 0.34), 26, max(1, w // 1100)),
                            (int(w * 0.24), 18, max(1, w // 1400))]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=MINT + (alpha,), width=width)
    d.ellipse((int(w * 0.76), int(h * 0.73), int(w * 0.765), int(h * 0.735)), fill=CORAL + (210,))
    lines = lines.filter(ImageFilter.GaussianBlur(max(0.3, w / 5000)))
    return Image.alpha_composite(img, lines)

def mark(draw, x, y, size, alpha=255):
    s = size / 256.0
    def p(pts):
        return [(x + px * s, y + py * s) for px, py in pts]
    body = [(50, 158), (92, 151), (132, 127), (157, 101), (174, 94), (181, 101),
            (169, 116), (137, 150), (94, 166)]
    draw.polygon(p(body), fill=MINT + (alpha,))
    draw.ellipse((x + 157 * s, y + 83 * s, x + 190 * s, y + 116 * s), fill=MINT + (alpha,))
    draw.polygon(p([(184, 96), (205, 103), (184, 111)]), fill=CORAL + (alpha,))
    draw.ellipse((x + 171 * s, y + 93 * s, x + 179 * s, y + 101 * s), fill=INK + (alpha,))
    wing = [(94, 151), (124, 128), (150, 104), (157, 113), (132, 143), (101, 160)]
    draw.polygon(p(wing), fill=SAND + (min(alpha, 235),))
    draw.line(p([(51, 158), (33, 169), (54, 171)]), fill=MINT + (alpha,), width=max(1, int(4 * s)))

def logo(size, solid=True):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if solid:
        d.rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * 0.22), fill=INK + (255,))
        inset = max(1, int(size * 0.035))
        d.rounded_rectangle((inset, inset, size - 1 - inset, size - 1 - inset),
                            radius=int(size * 0.20), outline=(27, 70, 78, 255), width=max(1, size // 128))
    pad = int(size * 0.08)
    mark(d, pad, pad, size - 2 * pad)
    return img

def draw_wrapped(draw, text, box, fnt, fill, line_gap=1.16, align='left'):
    x, y, w, h = box
    words = text.split()
    lines, cur = [], ''
    for word in words:
        trial = (cur + ' ' + word).strip()
        if draw.textlength(trial, font=fnt) <= w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    line_h = int(fnt.size * line_gap)
    for i, line in enumerate(lines):
        yy = y + i * line_h
        if yy + line_h > y + h:
            break
        xx = x
        if align == 'center':
            xx = x + (w - draw.textlength(line, font=fnt)) / 2
        draw.text((xx, yy), line, font=fnt, fill=fill)

def wallpaper(size, wordmark=True):
    w, h = size
    img = background(size)
    d = ImageDraw.Draw(img)
    scale = w / 1920.0
    if wordmark:
        x, y = int(78 * scale), int(h - 240 * scale)
        d.line((x, y - 34 * scale, x + 54 * scale, y - 34 * scale), fill=MINT + (230,), width=max(1, int(4 * scale)))
        d.text((x, y), 'Lark', font=font(F_LIGHT, max(30, int(96 * scale))), fill=SAND + (255,))
        d.text((x + 2, y + 104 * scale), 'Light by nature.', font=font(F_REG, max(12, int(25 * scale))), fill=MUTED + (255,))
    return img

def welcome():
    size = (457, 300)
    img = background(size)
    d = ImageDraw.Draw(img)
    # A clean card is easier to read on Calamares' light background.
    card = Image.new('RGBA', size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=18, fill=INK + (255,))
    img = Image.alpha_composite(img, card)
    d = ImageDraw.Draw(img)
    mark(d, 24, 22, 58)
    d.text((94, 24), 'Lark', font=font(F_LIGHT, 36), fill=SAND + (255,))
    d.text((95, 62), 'Light by nature.', font=font(F_REG, 13), fill=MUTED + (255,))
    d.line((24, 101, 433, 101), fill=(40, 86, 92, 255), width=1)
    d.text((24, 119), 'A clean KDE desktop,', font=font(F_BOLD, 22), fill=WHITE + (255,))
    d.text((24, 148), 'tuned for this laptop.', font=font(F_BOLD, 22), fill=MINT + (255,))
    draw_wrapped(d, 'Quiet, quick, and ready for the web, documents, photos, and everyday work.',
                  (24, 190, 405, 50), font(F_REG, 13), SAND + (220,), line_gap=1.35)
    d.text((24, 266), 'Installing takes a few minutes.', font=font(F_REG, 11), fill=MUTED + (255,))
    return img

def slide(number, title, subtitle, bullets):
    size = (800, 480)
    img = background(size)
    d = ImageDraw.Draw(img)
    mark(d, 48, 38, 54)
    d.text((116, 44), 'Lark', font=font(F_LIGHT, 30), fill=SAND + (255,))
    d.text((748, 52), f'0{number}', font=font(F_BOLD, 16), fill=MINT + (220,))
    d.text((48, 132), title, font=font(F_BOLD, 37), fill=WHITE + (255,))
    d.text((50, 188), subtitle, font=font(F_REG, 19), fill=MINT + (255,))
    y = 250
    for b in bullets:
        d.ellipse((50, y + 7, 58, y + 15), fill=CORAL + (255,))
        d.text((72, y), b, font=font(F_REG, 17), fill=SAND + (235,))
        y += 38
    d.line((48, 430, 752, 430), fill=(43, 88, 94, 255), width=1)
    d.text((48, 445), 'Lark 1.0  ·  Light by nature.', font=font(F_REG, 11), fill=MUTED + (220,))
    return img

def plymouth():
    size = (1920, 1080)
    img = background(size)
    d = ImageDraw.Draw(img)
    mark(d, 860, 280, 200)
    d.text((960, 520), 'Lark', font=font(F_LIGHT, 64), fill=SAND + (255,), anchor='ma')
    d.text((960, 600), 'Light by nature.', font=font(F_REG, 22), fill=MUTED + (255,), anchor='ma')
    # Plymouth is only ever shown on this laptop's 1366x768 panel. Rendering
    # large and downscaling keeps the curves clean while halving decoded pixels.
    return img.resize((1366, 768), Image.Resampling.LANCZOS)

def main():
    for directory in [BRAND, PLY, WALL, ICONS / '256x256' / 'apps', ICONS / '48x48' / 'apps', LARK]:
        directory.mkdir(parents=True, exist_ok=True)
    logo(256).save(BRAND / 'lark-logo.png', optimize=True)
    logo(256, solid=False).save(PLY / 'logo.png', optimize=True)
    logo(256).save(ICONS / '256x256' / 'apps' / 'lark.png', optimize=True)
    logo(48).save(ICONS / '48x48' / 'apps' / 'lark.png', optimize=True)
    logo(256, solid=False).save(LARK / 'lark-mark.png', optimize=True)
    welcome().save(BRAND / 'welcome.png', optimize=True)
    slides = [
        (1, 'Welcome to Lark', 'A lighter way to use your laptop.',
         ['A clean KDE desktop', 'Everything in plain language', 'No account required']),
        (2, 'Built for this laptop', 'Dell Latitude 3120  ·  Intel N6000  ·  8 GB RAM',
         ['zram memory instead of disk swap', 'Quieter fans and cooler running', 'Fast startup, everyday apps']),
        (3, 'Keep Windows or replace it', 'Erase disk is the simplest choice.',
         ['Back up your files first', 'BitLocker off or suspended', 'Wi-Fi and sound work after install']),
        (4, 'You are almost done', 'Restart, sign in, and open Lark Center.',
         ['Wi-Fi, sound, and updates are ready', 'Install more apps from Discover', 'Your files stay yours']),
    ]
    for n, title, sub, bullets in slides:
        slide(n, title, sub, bullets).save(BRAND / f'slide{n}.png', optimize=True)
    wallpaper((1920, 1080)).save(WALL / '1920x1080.png', optimize=True)
    wallpaper((1366, 768)).save(WALL / '1366x768.png', optimize=True)
    plymouth().save(PLY / 'background.png', optimize=True)
    print('Artwork written to', INC)

if __name__ == '__main__':
    main()
