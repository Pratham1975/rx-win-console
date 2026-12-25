#!/usr/bin/env python3
"""Build the ROXX'S SLAVE article cover (1200x627) with Pillow."""
import math, random, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1200, 627
BG = (6, 6, 9)
RED = (204, 0, 0)
BRIGHT = (255, 48, 48)
WHITE = (245, 245, 247)
DIM = (150, 150, 160)

F = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(F + name, size)

mono_b = lambda s: font("DejaVuSansMono-Bold.ttf", s)
mono   = lambda s: font("DejaVuSansMono.ttf", s)
sans_b = lambda s: font("DejaVuSans-Bold.ttf", s)
sans   = lambda s: font("DejaVuSans.ttf", s)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ---------- subtle grid ----------
for x in range(0, W, 48):
    d.line([(x, 0), (x, H)], fill=(13, 13, 18), width=1)
for y in range(0, H, 48):
    d.line([(0, y), (W, y)], fill=(13, 13, 18), width=1)

# ---------- red radial glows ----------
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
for r, a in [(520, 26), (380, 32), (260, 44), (150, 62)]:
    gd.ellipse([880 - r, 300 - r * 0.82, 880 + r, 300 + r * 0.82], fill=(a * 5, 0, 0))
for r, a in [(300, 16), (180, 22), (90, 30)]:
    gd.ellipse([150 - r, 120 - r * 0.7, 150 + r, 120 + r * 0.7], fill=(a * 4, 0, 0))
glow = glow.filter(ImageFilter.GaussianBlur(120))
glow = glow.point(lambda p: int(p * 0.42))
# add glow via screen-like add using ImageChops
from PIL import ImageChops
img = ImageChops.add(img, glow)
d = ImageDraw.Draw(img)

# ---------- matrix rain (right side, fading) ----------
random.seed(888)
glyphs = "01ABCDEF#$%&@<>/\\|{}[]=+*!?"
rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
rd = ImageDraw.Draw(rain)
rf = mono(15)
for col in range(760, W, 18):
    x = col
    y = random.randint(-200, 120)
    length = random.randint(10, 34)
    speed_bright = random.random()
    for i in range(length):
        ch = random.choice(glyphs)
        yy = y + i * 18
        if yy < -20 or yy > H + 20:
            continue
        # fade with x and i
        alpha = int(min(200, 14 + i * 5 + 110 * speed_bright) * max(0.15, 1 - (x - 760) / 700))
        if i == length - 1:
            color = (255, 120, 120, min(230, alpha + 80))
        elif i > length - 4:
            color = (230, 30, 30, alpha)
        else:
            color = (150, 10, 10, int(alpha * 0.5))
        rd.text((x, yy), ch, font=rf, fill=color)
img = Image.alpha_composite(img.convert("RGBA"), rain).convert("RGB")
d = ImageDraw.Draw(img)

# ---------- skull glyph on the right ----------
skull_font = font("DejaVuSans-Bold.ttf", 250)
sk_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sk_layer)
sk = "\u2620"
bbox = sd.textbbox((0, 0), sk, font=skull_font)
sw, sh = bbox[2] - bbox[0], bbox[3] - bbox[1]
sx = 1010 - sw // 2 - bbox[0]
sy = 330 - sh // 2 - bbox[1]
sd.text((sx, sy), sk, font=skull_font, fill=(170, 14, 14, 180))
sk_glow = sk_layer.filter(ImageFilter.GaussianBlur(26))
sk_layer = Image.alpha_composite(sk_glow, sk_layer)
img = Image.alpha_composite(img.convert("RGBA"), sk_layer).convert("RGB")
d = ImageDraw.Draw(img)

# ---------- terminal window (right, lower) ----------
box = [770, 448, 1140, 580]
panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(panel)
pd.rounded_rectangle(box, radius=12, fill=(8, 4, 6, 205), outline=(170, 20, 20, 210), width=2)
pd.rounded_rectangle([box[0], box[1], box[2], box[1] + 30], radius=12, fill=(40, 4, 4, 220))
pd.line([(box[0], box[1] + 30), (box[2], box[1] + 30)], fill=(120, 16, 16, 200), width=1)
for i, c in enumerate([(255, 60, 60), (255, 150, 40), (60, 200, 90)]):
    pd.ellipse([box[0] + 14 + i * 18, box[1] + 10, box[0] + 24 + i * 18, box[1] + 20], fill=c)
lines = [
    ("$ bash install.sh --key sk-•••", (255, 110, 110, 240)),
    ("[OK] opencode + omniroute", (150, 220, 160, 230)),
    ("[OK] 12+ tools · brain · skills", (150, 220, 160, 230)),
    ("[OK] dashboard · autostart armed", (150, 220, 160, 230)),
]
tf = mono(14)
for i, (ln, col) in enumerate(lines):
    pd.text((box[0] + 16, box[1] + 44 + i * 23), ln, font=tf, fill=col)
img = Image.alpha_composite(img.convert("RGBA"), panel).convert("RGB")
d = ImageDraw.Draw(img)

# ---------- left typography ----------
# eyeball
eyebrow_font = mono_b(19)
d.text((70, 74), "OPENCODE // BUG-BOUNTY SETUP", font=eyebrow_font, fill=BRIGHT)
d.line([(70, 108), (300, 108)], fill=(204, 0, 0), width=3)

# huge title with slight glow
title_font = sans_b(112)
title = "ROXX'S SLAVE"
tb = d.textbbox((0, 0), title, font=title_font)
tw = tb[2] - tb[0]
tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
td = ImageDraw.Draw(tl)
td.text((66, 138), title, font=title_font, fill=(255, 255, 255, 255))
# red drop shadow layer
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd2 = ImageDraw.Draw(shadow)
sd2.text((70, 144), title, font=title_font, fill=(204, 0, 0, 230))
shadow = shadow.filter(ImageFilter.GaussianBlur(10))
img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
img = Image.alpha_composite(img.convert("RGBA"), tl).convert("RGB")
d = ImageDraw.Draw(img)

# v888 badge
badge_font = mono_b(24)
bx, by = 72, 278
badge_text = "v888 ABYSS"
btb = d.textbbox((0, 0), badge_text, font=badge_font)
bw, bh = btb[2] - btb[0], btb[3] - btb[1]
d.rounded_rectangle([bx, by, bx + bw + 34, by + bh + 22], radius=8, fill=(130, 0, 0), outline=(255, 60, 60), width=2)
d.text((bx + 17, by + 8), badge_text, font=badge_font, fill=(255, 255, 255))

# subtitle
sub_font = sans(27)
sub = "One command turns a fresh terminal into a fully armed security research stack."
# wrap
words = sub.split()
lines_sub, cur = [], ""
for w in words:
    t = (cur + " " + w).strip()
    if d.textlength(t, font=sub_font) > 640:
        lines_sub.append(cur); cur = w
    else:
        cur = t
lines_sub.append(cur)
sy0 = 350
for i, ln in enumerate(lines_sub):
    d.text((72, sy0 + i * 36), ln, font=sub_font, fill=WHITE)

# feature chips
chip_font = mono_b(16)
chips = ["HUNT TOOLCHAIN", "25-PHASE HUNT", "AUTO-HEAL", "LIVE DASHBOARD", "OMNIROUTE"]
cx, cy = 72, 464
for c in chips:
    cw = int(d.textlength(c, font=chip_font))
    d.rounded_rectangle([cx, cy, cx + cw + 24, cy + 34], radius=6, fill=(20, 6, 8), outline=(150, 20, 20), width=1)
    d.text((cx + 12, cy + 8), c, font=chip_font, fill=(255, 90, 90))
    cx += cw + 24 + 10

# footer
foot_font = mono(16)
d.line([(72, 544), (700, 544)], fill=(50, 14, 14), width=1)
d.text((72, 560), "github.com/mihirshishulkar-SCOPEX/roxx-opencode-setup", font=foot_font, fill=DIM)
d.text((72, 586), "BY MIHIR SHISHULKAR (@mihir1011)  ·  MSRC SPECIAL MENTION  ·  CVE-2026-105680", font=mono(12), fill=(110, 110, 120))

# scanline texture (very subtle)
px = img.load()
for y in range(0, H, 3):
    for x in range(W):
        r, g, b = px[x, y]
        px[x, y] = (max(0, r - 5), max(0, g - 5), max(0, b - 5))

out = "/tmp/opencode/roxx-article-cover.png"
img.save(out, "PNG")
print("saved", out, img.size)
