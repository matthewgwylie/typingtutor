"""Regenerates sparklekeys/assets/sparklekeys.ico and .png (needs Pillow)."""
import math
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "sparklekeys", "assets")
S = 1024  # draw big, then shrink for smooth edges


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def star(cx, cy, ro, ri, n=4):
    pts = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri
        a = math.radians(-90 + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def heart(cx, cy, s):
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 17, cy - y * s / 17))
    return pts


img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
grad = Image.new("RGBA", (S, S))
gd = ImageDraw.Draw(grad)
for y in range(S):
    gd.line([(0, y), (S, y)], fill=lerp((255, 143, 200), (155, 123, 255), y / S) + (255,))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([40, 40, S - 40, S - 40], radius=220, fill=255)
img.paste(grad, (0, 0), mask)
d = ImageDraw.Draw(img)
# keycap
d.rounded_rectangle([230, 270, 794, 834], radius=110, fill=(214, 160, 230))
d.rounded_rectangle([230, 230, 794, 780], radius=110, fill=(255, 255, 255))
d.rounded_rectangle([290, 280, 734, 720], radius=80, fill=(255, 240, 250))
d.polygon(heart(512, 515, 190), fill=(255, 95, 162))
d.ellipse([400, 420, 450, 460], fill=(255, 200, 225))
# sparkles
d.polygon(star(820, 205, 130, 30), fill=(255, 225, 77))
d.polygon(star(185, 850, 80, 18), fill=(255, 255, 255))
d.polygon(star(880, 470, 55, 12), fill=(255, 255, 255))

big = img.resize((256, 256), Image.LANCZOS)
big.save(os.path.join(OUT, "sparklekeys.png"))
big.save(os.path.join(OUT, "sparklekeys.ico"),
         sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icons written to", os.path.abspath(OUT))
