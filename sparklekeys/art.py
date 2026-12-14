"""Vector drawings on a Tk canvas: decorations, avatars and stickers."""

import math


# ----- colour helpers -------------------------------------------------------
def hex_to_rgb(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(r, g, b):
    return "#%02x%02x%02x" % (max(0, min(255, int(r))), max(0, min(255, int(g))),
                              max(0, min(255, int(b))))


def mix(a, b, t):
    ra, ga, ba = hex_to_rgb(a)
    rb, gb, bb = hex_to_rgb(b)
    return rgb_to_hex(ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t)


def shade(c, t):
    """t<0 darkens, t>0 lightens."""
    return mix(c, "#000000", -t) if t < 0 else mix(c, "#ffffff", t)


# ----- shapes ---------------------------------------------------------------
def rounded_rect(cv, x1, y1, x2, y2, r, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
           x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
           x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r,
           x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


def oval(cv, x, y, rx, ry, **kw):
    return cv.create_oval(x - rx, y - ry, x + rx, y + ry, **kw)


def star_points(x, y, r_out, r_in, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / n)
        pts += [x + r * math.cos(a), y + r * math.sin(a)]
    return pts


def star(cv, x, y, r, fill="#ffd34d", tags=(), outline=None, width=1.5):
    return cv.create_polygon(star_points(x, y, r, r * 0.48), fill=fill,
                             outline=outline or shade(fill, -0.25), width=width,
                             joinstyle="round", tags=tags)


def sparkle(cv, x, y, r, fill="#ffffff", tags=()):
    cv.create_polygon(star_points(x, y, r, r * 0.22, n=4), fill=fill, outline="", tags=tags)


def heart(cv, x, y, s, fill="#ff6fa8", tags=(), outline=None):
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts += [x + hx * s / 17, y - hy * s / 17]
    cv.create_polygon(pts, fill=fill, outline=outline or shade(fill, -0.2), width=1.5,
                      smooth=True, tags=tags)
    oval(cv, x - s * 0.42, y - s * 0.3, s * 0.14, s * 0.1, fill=shade(fill, 0.55), outline="",
         tags=tags)


def flower(cv, x, y, r, petal="#f48fb1", center="#ffd54f", tags=()):
    for i in range(6):
        a = math.radians(i * 60)
        oval(cv, x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, r * 0.42, r * 0.42,
             fill=petal, outline=shade(petal, -0.15), tags=tags)
    oval(cv, x, y, r * 0.36, r * 0.36, fill=center, outline=shade(center, -0.2), tags=tags)


def bubble(cv, x, y, r, color="#ffffff", tags=(), fill=None):
    oval(cv, x, y, r, r, fill=fill or mix(color, "#bdefff", 0.6), outline=color,
         width=max(1.5, r * 0.08), tags=tags)
    cv.create_arc(x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7, start=100, extent=60,
                  style="arc", outline="#ffffff", width=max(1.5, r * 0.12), tags=tags)


def cloud(cv, x, y, s, fill="#ffffff", tags=()):
    for dx, dy, rr in ((-0.6, 0.1, 0.45), (0, -0.15, 0.6), (0.6, 0.1, 0.45), (0, 0.2, 0.45)):
        oval(cv, x + dx * s, y + dy * s, rr * s, rr * s, fill=fill, outline="", tags=tags)


RAINBOW = ["#ff6b8b", "#ffa94d", "#ffe066", "#69db7c", "#74c0fc", "#b197fc"]


def rainbow(cv, x, y, r, tags=(), clouds=True):
    w = r / 7
    for i, c in enumerate(RAINBOW):
        rr = r - i * w
        cv.create_arc(x - rr, y - rr, x + rr, y + rr, start=0, extent=180, style="arc",
                      outline=c, width=w + 1, tags=tags)
    if clouds:
        cloud(cv, x - r + w * 2.5, y, r * 0.28, tags=tags)
        cloud(cv, x + r - w * 2.5, y, r * 0.28, tags=tags)


def butterfly(cv, x, y, s, c1="#ce93d8", c2="#f48fb1", tags=()):
    for sx in (-1, 1):
        oval(cv, x + sx * s * 0.5, y - s * 0.35, s * 0.5, s * 0.45, fill=c1,
             outline=shade(c1, -0.25), width=1.5, tags=tags)
        oval(cv, x + sx * s * 0.4, y + s * 0.4, s * 0.35, s * 0.32, fill=c2,
             outline=shade(c2, -0.25), width=1.5, tags=tags)
        oval(cv, x + sx * s * 0.5, y - s * 0.35, s * 0.15, s * 0.13, fill="#ffffff",
             outline="", tags=tags)
    oval(cv, x, y, s * 0.11, s * 0.6, fill="#5b3a6e", outline="", tags=tags)
    for sx in (-1, 1):
        cv.create_line(x, y - s * 0.5, x + sx * s * 0.3, y - s * 0.95, fill="#5b3a6e",
                       width=max(1, s * 0.05), tags=tags)
        oval(cv, x + sx * s * 0.3, y - s * 0.95, s * 0.06, s * 0.06, fill="#5b3a6e",
             outline="", tags=tags)


def paw(cv, x, y, s, fill="#f8a5c2", tags=()):
    oval(cv, x, y + s * 0.2, s * 0.45, s * 0.38, fill=fill, outline="", tags=tags)
    for dx, dy in ((-0.5, -0.25), (-0.18, -0.55), (0.18, -0.55), (0.5, -0.25)):
        oval(cv, x + dx * s, y + dy * s, s * 0.17, s * 0.2, fill=fill, outline="", tags=tags)


def moon(cv, x, y, r, fill="#fff3a8", tags=()):
    oval(cv, x, y, r, r, fill=fill, outline=shade(fill, -0.15), width=2, tags=tags)
    for dx, dy, rr in ((-0.3, -0.2, 0.18), (0.25, 0.3, 0.13), (0.3, -0.35, 0.09)):
        oval(cv, x + dx * r, y + dy * r, rr * r, rr * r, fill=shade(fill, -0.08), outline="",
             tags=tags)


def fish(cv, x, y, s, fill="#ff9ec7", tags=()):
    cv.create_polygon(x + s * 0.4, y, x + s * 0.95, y - s * 0.4, x + s * 0.95, y + s * 0.4,
                      fill=shade(fill, -0.1), outline="", tags=tags)
    oval(cv, x, y, s * 0.6, s * 0.4, fill=fill, outline="", tags=tags)
    oval(cv, x - s * 0.3, y - s * 0.07, s * 0.08, s * 0.08, fill="#3a2a3a", outline="", tags=tags)


def shell(cv, x, y, s, fill="#ffb3c7", tags=()):
    cv.create_arc(x - s * 0.6, y - s * 0.6, x + s * 0.6, y + s * 0.6, start=0, extent=180,
                  fill=fill, outline=shade(fill, -0.2), width=1.5, tags=tags)
    for i in range(1, 5):
        a = math.radians(i * 36)
        cv.create_line(x, y, x + math.cos(a) * s * 0.58, y - math.sin(a) * s * 0.58,
                       fill=shade(fill, -0.2), width=1.5, tags=tags)
    oval(cv, x, y + s * 0.05, s * 0.15, s * 0.1, fill=shade(fill, -0.1), outline="", tags=tags)


def cupcake(cv, x, y, s, frosting="#ffb3d1", wrapper="#9bd3ff", tags=()):
    cv.create_polygon(x - s * 0.5, y, x + s * 0.5, y, x + s * 0.38, y + s * 0.65,
                      x - s * 0.38, y + s * 0.65, fill=wrapper, outline=shade(wrapper, -0.2),
                      width=1.5, tags=tags)
    for i in range(-2, 3):
        cv.create_line(x + i * s * 0.17, y + s * 0.05, x + i * s * 0.13, y + s * 0.6,
                       fill=shade(wrapper, -0.15), width=1.5, tags=tags)
    for dx, dy, rr in ((-0.32, -0.05, 0.3), (0.32, -0.05, 0.3), (0, -0.25, 0.38), (0, -0.5, 0.24)):
        oval(cv, x + dx * s, y + dy * s, rr * s, rr * s * 0.8, fill=frosting, outline="",
             tags=tags)
    oval(cv, x, y - s * 0.78, s * 0.12, s * 0.12, fill="#ff3d64", outline="", tags=tags)
    for dx, dy, c in ((-0.25, -0.2, "#7fd6ff"), (0.2, -0.35, "#ffe066"), (0.1, -0.05, "#9be38a")):
        cv.create_line(x + dx * s, y + dy * s, x + dx * s + s * 0.08, y + dy * s - s * 0.04,
                       fill=c, width=max(2, s * 0.06), capstyle="round", tags=tags)


def crown(cv, x, y, s, fill="#ffd34d", tags=()):
    pts = [x - s * 0.7, y + s * 0.4, x - s * 0.7, y - s * 0.35, x - s * 0.35, y,
           x, y - s * 0.55, x + s * 0.35, y, x + s * 0.7, y - s * 0.35, x + s * 0.7, y + s * 0.4]
    cv.create_polygon(pts, fill=fill, outline=shade(fill, -0.3), width=2, joinstyle="round",
                      tags=tags)
    for dx, c in ((-0.4, "#ff6fa8"), (0, "#7fd6ff"), (0.4, "#9be38a")):
        oval(cv, x + dx * s, y + s * 0.2, s * 0.1, s * 0.1, fill=c, outline="", tags=tags)
    for dx, dy in ((-0.7, -0.35), (0, -0.55), (0.7, -0.35)):
        oval(cv, x + dx * s, y + dy * s, s * 0.08, s * 0.08, fill="#ffffff",
             outline=shade(fill, -0.3), tags=tags)


def icecream(cv, x, y, s, scoop="#ffb3d1", tags=()):
    cv.create_polygon(x - s * 0.35, y, x + s * 0.35, y, x, y + s * 0.9, fill="#f2c27b",
                      outline="#c9924a", width=1.5, tags=tags)
    oval(cv, x, y - s * 0.2, s * 0.38, s * 0.32, fill="#a8e6cf", outline="", tags=tags)
    oval(cv, x, y - s * 0.55, s * 0.33, s * 0.3, fill=scoop, outline="", tags=tags)
    oval(cv, x + s * 0.05, y - s * 0.88, s * 0.09, s * 0.09, fill="#ff3d64", outline="", tags=tags)


def balloon(cv, x, y, s, fill="#ff7fc0", tags=()):
    cv.create_line(x, y + s * 0.55, x - s * 0.1, y + s * 0.8, x + s * 0.05, y + s * 1.0,
                   smooth=True, fill="#9a8fa8", width=1.5, tags=tags)
    oval(cv, x, y, s * 0.45, s * 0.55, fill=fill, outline=shade(fill, -0.2), width=1.5, tags=tags)
    cv.create_polygon(x - s * 0.07, y + s * 0.6, x + s * 0.07, y + s * 0.6, x, y + s * 0.52,
                      fill=shade(fill, -0.2), outline="", tags=tags)
    oval(cv, x - s * 0.17, y - s * 0.22, s * 0.08, s * 0.14, fill=shade(fill, 0.6), outline="",
         tags=tags)


def gem(cv, x, y, s, fill="#7fd6ff", tags=()):
    cv.create_polygon(x - s * 0.6, y - s * 0.2, x - s * 0.3, y - s * 0.55, x + s * 0.3, y - s * 0.55,
                      x + s * 0.6, y - s * 0.2, x, y + s * 0.6, fill=fill,
                      outline=shade(fill, -0.3), width=2, joinstyle="round", tags=tags)
    cv.create_line(x - s * 0.6, y - s * 0.2, x + s * 0.6, y - s * 0.2, fill=shade(fill, -0.3),
                   width=1.5, tags=tags)
    cv.create_polygon(x - s * 0.3, y - s * 0.2, x, y + s * 0.55, x - s * 0.08, y - s * 0.2,
                      fill=shade(fill, 0.4), outline="", tags=tags)


def pearl(cv, x, y, s, tags=()):
    shell(cv, x, y + s * 0.25, s * 1.1, fill="#ffc6d6", tags=tags)
    oval(cv, x, y - s * 0.05, s * 0.3, s * 0.3, fill="#fdfbff", outline="#d9cbe8", width=1.5,
         tags=tags)
    oval(cv, x - s * 0.1, y - s * 0.15, s * 0.07, s * 0.07, fill="#ffffff", outline="", tags=tags)


def trophy(cv, x, y, s, fill="#ffcf3d", tags=()):
    for sx in (-1, 1):
        cv.create_arc(x + sx * s * 0.45 - s * 0.22, y - s * 0.5, x + sx * s * 0.45 + s * 0.22,
                      y - s * 0.05, start=90 if sx > 0 else -90, extent=180 * -sx,
                      style="arc", outline=shade(fill, -0.2), width=max(2, s * 0.08), tags=tags)
    cv.create_polygon(x - s * 0.5, y - s * 0.6, x + s * 0.5, y - s * 0.6, x + s * 0.4, y - s * 0.1,
                      x + s * 0.1, y + s * 0.15, x - s * 0.1, y + s * 0.15, x - s * 0.4, y - s * 0.1,
                      fill=fill, outline=shade(fill, -0.3), width=2, smooth=False, tags=tags)
    cv.create_rectangle(x - s * 0.08, y + s * 0.15, x + s * 0.08, y + s * 0.4, fill=fill,
                        outline=shade(fill, -0.3), tags=tags)
    rounded_rect(cv, x - s * 0.35, y + s * 0.4, x + s * 0.35, y + s * 0.62, s * 0.06,
                 fill="#c58cf0", outline=shade("#c58cf0", -0.3), tags=tags)
    star(cv, x, y - s * 0.3, s * 0.18, fill="#ffffff", tags=tags)


def padlock(cv, x, y, s, fill="#b8a9c9", tags=()):
    cv.create_arc(x - s * 0.3, y - s * 0.75, x + s * 0.3, y - s * 0.05, start=0, extent=180,
                  style="arc", outline=shade(fill, -0.25), width=max(2, s * 0.13), tags=tags)
    rounded_rect(cv, x - s * 0.45, y - s * 0.35, x + s * 0.45, y + s * 0.4, s * 0.12, fill=fill,
                 outline=shade(fill, -0.25), width=2, tags=tags)
    oval(cv, x, y, s * 0.08, s * 0.1, fill=shade(fill, -0.4), outline="", tags=tags)


def medal(cv, x, y, s, place, tags=()):
    colors = {1: "#ffcf3d", 2: "#c9d3de", 3: "#e3a06a"}
    c = colors.get(place, "#d9cbe8")
    cv.create_polygon(x - s * 0.35, y - s, x - s * 0.05, y - s, x + s * 0.2, y - s * 0.3,
                      x - s * 0.1, y - s * 0.3, fill="#7fb6ff", outline="", tags=tags)
    cv.create_polygon(x + s * 0.35, y - s, x + s * 0.05, y - s, x - s * 0.2, y - s * 0.3,
                      x + s * 0.1, y - s * 0.3, fill="#ff8cc6", outline="", tags=tags)
    oval(cv, x, y, s * 0.45, s * 0.45, fill=c, outline=shade(c, -0.3), width=2, tags=tags)
    cv.create_text(x, y, text=str(place), fill=shade(c, -0.5),
                   font=("Helvetica", -max(10, int(s * 0.55)), "bold"), tags=tags)


# ----- avatars --------------------------------------------------------------
AVATARS = ["kitty", "bunny", "puppy", "panda", "unicorn", "bear", "fox", "penguin"]
AVATAR_NAMES = {"kitty": "Kitty", "bunny": "Bunny", "puppy": "Puppy", "panda": "Panda",
                "unicorn": "Unicorn", "bear": "Bear", "fox": "Fox", "penguin": "Penguin"}
INK = "#3a2a3a"


def _eyes(cv, x, y, r, tags, white_ring=False):
    for sx in (-1, 1):
        ex, ey = x + sx * r * 0.36, y - r * 0.02
        if white_ring:
            oval(cv, ex, ey, r * 0.17, r * 0.19, fill="#ffffff", outline="", tags=tags)
        oval(cv, ex, ey, r * 0.12, r * 0.15, fill=INK, outline="", tags=tags)
        oval(cv, ex + r * 0.04, ey - r * 0.06, r * 0.045, r * 0.05, fill="#ffffff", outline="",
             tags=tags)


def _cheeks(cv, x, y, r, tags, color="#ff9fc0"):
    for sx in (-1, 1):
        oval(cv, x + sx * r * 0.6, y + r * 0.26, r * 0.15, r * 0.09, fill=color, outline="",
             tags=tags)


def _smile(cv, x, y, r, tags):
    cv.create_arc(x - r * 0.15, y + r * 0.1, x + r * 0.15, y + r * 0.36, start=200, extent=140,
                  style="arc", outline=INK, width=max(1.5, r * 0.05), tags=tags)


def _face(cv, x, y, r, tags, nose="#ff7fa6", white_ring=False, cheeks="#ff9fc0"):
    _eyes(cv, x, y, r, tags, white_ring)
    _cheeks(cv, x, y, r, tags, cheeks)
    cv.create_polygon(x - r * 0.08, y + r * 0.1, x + r * 0.08, y + r * 0.1, x, y + r * 0.19,
                      fill=nose, outline=nose, joinstyle="round", tags=tags)
    _smile(cv, x, y + r * 0.06, r, tags)


def avatar(cv, kind, x, y, r, tags=()):
    lw = max(1.5, r * 0.04)
    if kind == "kitty":
        fur, inner = "#ffc58f", "#ffadc8"
        for sx in (-1, 1):
            cv.create_polygon(x + sx * r * 0.9, y - r * 0.2, x + sx * r * 0.75, y - r * 1.05,
                              x + sx * r * 0.2, y - r * 0.8, fill=fur, outline=shade(fur, -0.3),
                              width=lw, joinstyle="round", tags=tags)
            cv.create_polygon(x + sx * r * 0.78, y - r * 0.35, x + sx * r * 0.7, y - r * 0.85,
                              x + sx * r * 0.35, y - r * 0.7, fill=inner, outline="", tags=tags)
        oval(cv, x, y, r, r * 0.9, fill=fur, outline=shade(fur, -0.3), width=lw, tags=tags)
        for i in (-1, 0, 1):
            cv.create_line(x + i * r * 0.15, y - r * 0.88, x + i * r * 0.12, y - r * 0.6,
                           fill=shade(fur, -0.2), width=lw * 1.5, capstyle="round", tags=tags)
        _face(cv, x, y, r, tags)
        for sx in (-1, 1):
            for dy in (0.12, 0.25):
                cv.create_line(x + sx * r * 0.35, y + r * (dy + 0.02), x + sx * r * 0.95,
                               y + r * (dy * 1.6 - 0.05), fill=shade(fur, -0.4), width=lw * 0.7,
                               tags=tags)
    elif kind == "bunny":
        fur, inner = "#ffffff", "#ffbcd4"
        for sx in (-1, 1):
            oval(cv, x + sx * r * 0.35, y - r * 1.05, r * 0.24, r * 0.65, fill=fur,
                 outline="#d9cbe8", width=lw, tags=tags)
            oval(cv, x + sx * r * 0.35, y - r * 1.0, r * 0.12, r * 0.48, fill=inner, outline="",
                 tags=tags)
        oval(cv, x, y, r, r * 0.9, fill=fur, outline="#d9cbe8", width=lw, tags=tags)
        _face(cv, x, y, r, tags)
        rounded_rect(cv, x - r * 0.07, y + r * 0.28, x + r * 0.07, y + r * 0.42, r * 0.03,
                     fill="#ffffff", outline="#d9cbe8", tags=tags)
    elif kind == "puppy":
        fur, ear = "#f2cf9b", "#b07a4f"
        oval(cv, x, y, r, r * 0.92, fill=fur, outline=shade(fur, -0.3), width=lw, tags=tags)
        oval(cv, x + r * 0.4, y - r * 0.35, r * 0.25, r * 0.2, fill=shade(fur, -0.15),
             outline="", tags=tags)
        for sx in (-1, 1):
            oval(cv, x + sx * r * 0.9, y - r * 0.05, r * 0.28, r * 0.55, fill=ear,
                 outline=shade(ear, -0.25), width=lw, tags=tags)
        oval(cv, x, y + r * 0.3, r * 0.38, r * 0.27, fill="#fff3e0", outline="", tags=tags)
        _eyes(cv, x, y, r, tags)
        _cheeks(cv, x, y, r, tags)
        oval(cv, x, y + r * 0.17, r * 0.13, r * 0.09, fill=INK, outline="", tags=tags)
        oval(cv, x, y + r * 0.45, r * 0.08, r * 0.1, fill="#ff7fa6", outline="", tags=tags)
        _smile(cv, x, y + r * 0.06, r, tags)
    elif kind == "panda":
        for sx in (-1, 1):
            oval(cv, x + sx * r * 0.72, y - r * 0.72, r * 0.3, r * 0.3, fill=INK, outline="",
                 tags=tags)
        oval(cv, x, y, r, r * 0.9, fill="#ffffff", outline="#cfc6d8", width=lw, tags=tags)
        for sx in (-1, 1):
            oval(cv, x + sx * r * 0.38, y + r * 0.02, r * 0.24, r * 0.29, fill=INK, outline="",
                 tags=tags)
        _face(cv, x, y, r, tags, nose=INK, white_ring=True)
    elif kind == "unicorn":
        fur = "#fffafc"
        oval(cv, x - r * 0.3, y - r * 1.15, r * 0.14, r * 0.3, fill=fur, outline="#d9cbe8",
             width=lw, tags=tags)
        oval(cv, x + r * 0.55, y - r * 0.95, r * 0.14, r * 0.3, fill=fur, outline="#d9cbe8",
             width=lw, tags=tags)
        oval(cv, x, y, r, r * 0.92, fill=fur, outline="#d9cbe8", width=lw, tags=tags)
        cv.create_polygon(x - r * 0.15, y - r * 0.8, x + r * 0.15, y - r * 0.8, x + r * 0.05,
                          y - r * 1.55, fill="#ffd34d", outline="#e0a800", width=lw,
                          joinstyle="round", tags=tags)
        for t in (0.35, 0.6):
            yy = y - r * (0.8 + 0.7 * t)
            hw = r * 0.15 * (1 - t)
            cv.create_line(x - hw, yy + r * 0.04, x + hw + r * 0.04, yy - r * 0.04,
                           fill="#e0a800", width=lw, tags=tags)
        mane = ["#ff8cc6", "#b59cff", "#7fd6ff", "#ff8cc6", "#ffd34d", "#b59cff"]
        for i, c in enumerate(mane):
            a = math.radians(200 + i * 26)
            oval(cv, x + math.cos(a) * r * 0.92, y + math.sin(a) * r * 0.85 - r * 0.05,
                 r * 0.24, r * 0.24, fill=c, outline="", tags=tags)
        _face(cv, x, y + r * 0.05, r, tags)
    elif kind == "bear":
        fur = "#c48a5c"
        for sx in (-1, 1):
            oval(cv, x + sx * r * 0.72, y - r * 0.7, r * 0.3, r * 0.3, fill=fur,
                 outline=shade(fur, -0.3), width=lw, tags=tags)
            oval(cv, x + sx * r * 0.72, y - r * 0.7, r * 0.15, r * 0.15, fill="#f2b8a0",
                 outline="", tags=tags)
        oval(cv, x, y, r, r * 0.9, fill=fur, outline=shade(fur, -0.3), width=lw, tags=tags)
        oval(cv, x, y + r * 0.28, r * 0.35, r * 0.26, fill="#f5dcc3", outline="", tags=tags)
        _face(cv, x, y, r, tags, nose=INK)
    elif kind == "fox":
        fur = "#ff9a4d"
        for sx in (-1, 1):
            cv.create_polygon(x + sx * r * 0.95, y - r * 0.15, x + sx * r * 0.8, y - r * 1.1,
                              x + sx * r * 0.2, y - r * 0.75, fill=fur, outline=shade(fur, -0.3),
                              width=lw, joinstyle="round", tags=tags)
            cv.create_polygon(x + sx * r * 0.8, y - r * 0.35, x + sx * r * 0.75, y - r * 0.9,
                              x + sx * r * 0.38, y - r * 0.68, fill="#5b3a3a", outline="",
                              tags=tags)
        oval(cv, x, y, r, r * 0.88, fill=fur, outline=shade(fur, -0.3), width=lw, tags=tags)
        for sx in (-1, 1):
            oval(cv, x + sx * r * 0.42, y + r * 0.38, r * 0.45, r * 0.4, fill="#ffffff",
                 outline="", tags=tags)
        _face(cv, x, y, r, tags, nose=INK)
    elif kind == "penguin":
        body = "#3d4b6b"
        oval(cv, x, y, r, r * 0.92, fill=body, outline=shade(body, -0.3), width=lw, tags=tags)
        for sx in (-1, 1):
            oval(cv, x + sx * r * 0.32, y + r * 0.05, r * 0.42, r * 0.55, fill="#ffffff",
                 outline="", tags=tags)
        oval(cv, x, y + r * 0.35, r * 0.55, r * 0.45, fill="#ffffff", outline="", tags=tags)
        _eyes(cv, x, y, r, tags)
        _cheeks(cv, x, y, r, tags)
        cv.create_polygon(x - r * 0.14, y + r * 0.13, x + r * 0.14, y + r * 0.13, x, y + r * 0.32,
                          fill="#ffa94d", outline="#e08a2a", width=lw, joinstyle="round",
                          tags=tags)
        # little bow
        bx, by = x + r * 0.5, y - r * 0.72
        for sx in (-1, 1):
            cv.create_polygon(bx, by, bx + sx * r * 0.32, by - r * 0.2, bx + sx * r * 0.32,
                              by + r * 0.2, fill="#ff7fc0", outline=shade("#ff7fc0", -0.2),
                              joinstyle="round", tags=tags)
        oval(cv, bx, by, r * 0.09, r * 0.09, fill="#ff5fae", outline="", tags=tags)
    else:
        oval(cv, x, y, r, r, fill="#ffc58f", outline="", tags=tags)
        _face(cv, x, y, r, tags)


# ----- stickers & generic dispatch ----------------------------------------
def draw_thing(cv, kind, x, y, s, color=None, tags=()):
    """Draw a decoration / sticker of a given kind centred at x,y with size s."""
    if kind in AVATARS:
        avatar(cv, kind, x, y + s * 0.12, s * 0.72, tags)
    elif kind == "heart":
        heart(cv, x, y, s, color or "#ff6fa8", tags)
    elif kind == "star":
        star(cv, x, y, s, color or "#ffd34d", tags)
    elif kind == "sparkle":
        if color:
            sparkle(cv, x, y, s, color, tags)
        else:
            sparkle(cv, x, y, s, "#b59cff", tags)
            sparkle(cv, x + s * 0.55, y - s * 0.5, s * 0.45, "#ff8cc6", tags)
            sparkle(cv, x - s * 0.55, y + s * 0.5, s * 0.35, "#7fd6ff", tags)
    elif kind == "rainbow":
        rainbow(cv, x, y + s * 0.35, s, tags)
    elif kind == "cloud":
        cloud(cv, x, y, s, color or "#ffffff", tags)
    elif kind == "bubble":
        if color:
            bubble(cv, x, y, s, color, tags)
        else:
            bubble(cv, x, y, s * 0.75, "#5fc8e8", tags)
            bubble(cv, x + s * 0.65, y - s * 0.6, s * 0.35, "#5fc8e8", tags)
    elif kind == "flower":
        flower(cv, x, y, s, color or "#f48fb1", tags=tags)
    elif kind == "butterfly":
        if color:
            butterfly(cv, x, y, s, color, shade(color, 0.3), tags)
        else:
            butterfly(cv, x, y, s, tags=tags)
    elif kind == "paw":
        paw(cv, x, y, s, color or "#f8a5c2", tags)
    elif kind == "moon":
        moon(cv, x, y, s * 0.8, color or "#fff3a8", tags)
    elif kind == "fish":
        fish(cv, x, y, s, color or "#ff9ec7", tags)
    elif kind == "shell":
        shell(cv, x, y, s, color or "#ffb3c7", tags)
    elif kind == "cupcake":
        cupcake(cv, x, y - s * 0.05, s, tags=tags)
    elif kind == "crown":
        crown(cv, x, y, s, tags=tags)
    elif kind == "icecream":
        icecream(cv, x, y - s * 0.05, s * 0.95, tags=tags)
    elif kind == "balloon":
        balloon(cv, x, y - s * 0.25, s * 0.95, color or "#ff7fc0", tags)
    elif kind == "gem":
        gem(cv, x, y, s, color or "#7fd6ff", tags)
    elif kind == "pearl":
        pearl(cv, x, y, s, tags)
    elif kind == "trophy":
        trophy(cv, x, y, s, tags=tags)
    else:
        star(cv, x, y, s, color or "#ffd34d", tags)
