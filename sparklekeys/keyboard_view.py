"""Draws the on-screen keyboard and the two helper hands."""

import math
import sys

from . import art
from .art import mix, shade, rounded_rect, oval
from .fingers import (ROWS, ROW_OFFSETS, LABELS, FINGER_OF, FINGER_COLORS, HOME_KEYS,
                      KEYBOARD_UNITS_WIDE, KEYBOARD_UNITS_TALL)

# Tk on macOS can't stipple, so see-through hands are drawn as outlines there.
CAN_STIPPLE = sys.platform != "darwin"

KEY_INK = "#4a3a55"


def keyboard_unit(max_w, max_h):
    """Size of one key so the keyboard fits in max_w x max_h."""
    return max(18, min(max_w / (KEYBOARD_UNITS_WIDE + 0.6), max_h / (KEYBOARD_UNITS_TALL + 0.6)))


def draw_keyboard(cv, x, y, ku, theme, fonts, highlight=(), wrong=None, finger_colors=True,
                  tags=("kb",), key_fills=None, labels_up=False):
    """Draw the keyboard with its top-left at (x, y). Returns {key: (cx, cy)}."""
    gap = max(2, ku * 0.09)
    pad = ku * 0.3
    rounded_rect(cv, x - pad + 3, y - pad + 6, x + KEYBOARD_UNITS_WIDE * ku + pad + 3,
                 y + KEYBOARD_UNITS_TALL * ku + pad + 6, ku * 0.4,
                 fill=mix(theme["bg_bottom"], "#000000", 0.15), outline="", tags=tags)
    rounded_rect(cv, x - pad, y - pad, x + KEYBOARD_UNITS_WIDE * ku + pad,
                 y + KEYBOARD_UNITS_TALL * ku + pad, ku * 0.4,
                 fill=mix(theme["card"], theme["card_outline"], 0.35),
                 outline=theme["card_outline"], width=3, tags=tags)
    centers = {}
    big = fonts["key"] if ku >= 40 else fonts["keysmall"]
    small = fonts["keysmall"]
    for r, row in enumerate(ROWS):
        cx = x + ROW_OFFSETS[r] * ku
        for key, width in row:
            x1, y1 = cx + gap / 2, y + r * ku + gap / 2
            x2, y2 = cx + width * ku - gap / 2, y + (r + 1) * ku - gap / 2
            finger = FINGER_OF.get(key)
            base = FINGER_COLORS[finger][0] if (finger_colors and finger) else "#ffffff"
            if key_fills is not None:
                base = key_fills.get(key, "#eeeaf2")
            lift = 0
            if key in highlight:
                fill, outline, lw = theme["target"], theme["accent"], max(3, ku * 0.07)
                lift = -ku * 0.06
            elif key == wrong:
                fill, outline, lw = "#ff9aab", "#e0314f", 3
            else:
                fill, outline, lw = base, shade(base, -0.22), 1.5
            rounded_rect(cv, x1, y1 + ku * 0.06, x2, y2 + ku * 0.06, ku * 0.18,
                         fill=shade(fill, -0.22), outline="", tags=tags)
            rounded_rect(cv, x1, y1 + lift, x2, y2 + lift, ku * 0.18, fill=fill,
                         outline=outline, width=lw, tags=tags)
            label = LABELS.get(key, key.upper() if len(key) == 1 else key)
            kx, ky = (x1 + x2) / 2, (y1 + y2) / 2 + lift
            ly = ky - ku * 0.2 if labels_up else ky
            if label:
                cv.create_text(kx, ly, text=label, fill=KEY_INK,
                               font=big if len(label) == 1 else small, tags=tags)
            if key in ("f", "j"):
                cv.create_line(kx - ku * 0.12, ky + ku * 0.26, kx + ku * 0.12, ky + ku * 0.26,
                               fill=KEY_INK, width=2, capstyle="round", tags=tags)
            if key in highlight:
                art.sparkle(cv, x2 - ku * 0.05, y1 + lift + ku * 0.02, ku * 0.2, "#ffffff",
                            tags=tags)
            centers[key] = (kx, ky)
            cx += width * ku
    return centers


# Finger geometry for the LEFT hand: (x offset in units, length as share of height,
# tilt in degrees; negative tilts away from the middle of the keyboard).
_LEFT_FINGERS = [("L5", -1.5, 0.30, -13), ("L4", -0.5, 0.39, -5),
                 ("L3", 0.5, 0.43, 1), ("L2", 1.5, 0.38, 8)]


def _hand_geometry(cx, y0, w_unit, h, side, active):
    """Return palm box and finger list [(finger, base, tip, width)]."""
    u = w_unit
    palm_top = y0 + h * 0.50
    palm_h = h * 0.36
    mirror = 1 if side == "L" else -1
    fingers = []
    for fid, dx, length, tilt in _LEFT_FINGERS:
        fid = side + fid[1]
        L = h * length * (1.13 if fid in active else 1.0)
        bx = cx + mirror * dx * u * 0.95
        by = palm_top + u * 0.45
        a = math.radians(mirror * tilt)
        fingers.append((fid, (bx, by), (bx + L * math.sin(a), by - L * math.cos(a)), u * 0.86))
    thumb = side + "1"
    L = h * 0.27 * (1.13 if thumb in active else 1.0)
    bx, by = cx + mirror * 1.55 * u, palm_top + palm_h * 0.5
    a = math.radians(mirror * 58)
    fingers.append((thumb, (bx, by), (bx + L * math.sin(a), by - L * math.cos(a)), u * 0.95))
    palm = (cx - 2.15 * u, palm_top, cx + 2.15 * u, palm_top + palm_h)
    return palm, fingers


def draw_hands(cv, x, y, w, h, theme, active=(), skin="#ffd9c2", tags=("kb",)):
    """Draw two friendly hands in the box (x, y, w, h). Active fingers glow and stretch."""
    u = min(w / 14.0, h * 0.2)
    line = shade(skin, -0.3)
    for side, frac in (("L", 0.27), ("R", 0.73)):
        cx = x + w * frac
        palm, fingers = _hand_geometry(cx, y, u, h, side, active)
        # glow behind the active finger(s)
        for fid, (bx, by), (tx, ty), fw in fingers:
            if fid in active:
                cv.create_line(bx, by, tx, ty, width=fw + u * 0.6, fill=theme["target"],
                               capstyle="round", tags=tags)
        # outline pass
        rounded_rect(cv, palm[0] - 2.5, palm[1] - 2.5, palm[2] + 2.5, palm[3] + 2.5, u * 1.3,
                     fill=line, outline="", tags=tags)
        for fid, (bx, by), (tx, ty), fw in fingers:
            cv.create_line(bx, by, tx, ty, width=fw + 5, fill=line, capstyle="round", tags=tags)
        # fill pass
        rounded_rect(cv, *palm, u * 1.3, fill=skin, outline="", tags=tags)
        for fid, (bx, by), (tx, ty), fw in fingers:
            cv.create_line(bx, by, tx, ty, width=fw, fill=skin, capstyle="round", tags=tags)
        # knuckle creases and painted nails in each finger's colour
        for fid, (bx, by), (tx, ty), fw in fingers:
            dx, dy = tx - bx, ty - by
            length = math.hypot(dx, dy) or 1
            ux, uy = dx / length, dy / length
            mx, my = bx + dx * 0.55, by + dy * 0.55
            cv.create_line(mx - uy * fw * 0.2, my + ux * fw * 0.2, mx + uy * fw * 0.2,
                           my - ux * fw * 0.2, fill=shade(skin, -0.15), width=1.5, tags=tags)
            nail = FINGER_COLORS[fid][1]
            nx, ny = tx + ux * fw * 0.02, ty + uy * fw * 0.02
            oval(cv, nx, ny, fw * 0.3, fw * 0.34, fill=nail, outline=shade(nail, -0.2),
                 tags=tags)
            oval(cv, nx - fw * 0.1, ny - fw * 0.12, fw * 0.07, fw * 0.08, fill="#ffffff",
                 outline="", tags=tags)
            if fid in active:
                art.sparkle(cv, tx + ux * fw * 0.95, ty + uy * fw * 0.95, fw * 0.45,
                            theme["accent"], tags=tags)
                art.sparkle(cv, tx + ux * fw * 0.6 + fw * 0.6, ty + uy * fw * 0.6, fw * 0.25,
                            theme["accent2"], tags=tags)
        # a pretty sleeve cuff with a heart
        sx1, sx2 = cx - 1.75 * u, cx + 1.75 * u
        sy1, sy2 = palm[3] - h * 0.04, y + h
        if sy2 - sy1 > 6:
            rounded_rect(cv, sx1, sy1, sx2, sy2 + u * 0.4, u * 0.35, fill=theme["sleeve"],
                         outline=shade(theme["sleeve"], -0.25), width=2, tags=tags)
            cv.create_line(sx1 + 3, sy1 + (sy2 - sy1) * 0.35, sx2 - 3, sy1 + (sy2 - sy1) * 0.35,
                           fill=shade(theme["sleeve"], 0.35), width=2, dash=(4, 3), tags=tags)
            art.heart(cv, cx, sy1 + (sy2 - sy1) * 0.68, min(u * 0.3, (sy2 - sy1) * 0.3),
                      fill="#ffffff", tags=tags)


# ----- hands resting on the keyboard ------------------------------------------
_KNUCKLE_DROP = {"5": 0.38, "4": 0.12, "3": 0.0, "2": 0.1}  # in key units


def _finger_shape(bx, by, tx, ty, fw):
    """Polygon for a finger from base (bx, by) to a rounded tip at (tx, ty)."""
    dx, dy = tx - bx, ty - by
    length = math.hypot(dx, dy) or 1
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    hw = fw / 2
    pts = [bx + px * hw * 1.12, by + py * hw * 1.12, tx + px * hw, ty + py * hw]
    for k in range(1, 9):
        a = math.pi * k / 9
        vx, vy = px * math.cos(a) + ux * math.sin(a), py * math.cos(a) + uy * math.sin(a)
        pts += [tx + vx * hw, ty + vy * hw]
    pts += [tx - px * hw, ty - py * hw, bx - px * hw * 1.12, by - py * hw * 1.12]
    return pts


def hands_on_keys_height(ku):
    """Extra room needed under the keyboard for the palms and sleeves."""
    return ku * 2.7


def draw_hands_on_keys(cv, centers, ku, kb_bottom, theme, target_keys=(), skin="#ffd9c2",
                       tags=("kb",)):
    """Draw see-through hands whose fingertips sit on the keys.

    Fingers rest on the home row; the finger for each target key reaches onto it.
    `centers` is the {key: (x, y)} map returned by draw_keyboard.
    """
    reach = {}
    for key in target_keys:
        f = FINGER_OF.get(key)
        if f:
            reach[f] = key
    space_x, space_y = centers["Space"]
    line = shade(skin, -0.35)
    fw = ku * 0.52
    tip_drop = ku * 0.17  # fingertips sit on the lower half so letters stay visible

    def fill_kw(color):
        if CAN_STIPPLE:
            return {"fill": color, "stipple": "gray50" if color != skin else "gray25"}
        return {"fill": ""}

    for side in ("L", "R"):
        fingers = [side + n for n in ("5", "4", "3", "2")]
        homes = [centers[HOME_KEYS[f]][0] for f in fingers]
        hand_cx = sum(homes) / 4
        palm_top = kb_bottom + ku * 0.3
        bases = {}
        for f, hx in zip(fingers, homes):
            bases[f] = (hand_cx + (hx - hand_cx) * 0.92,
                        palm_top + ku * _KNUCKLE_DROP[f[1]] + ku * 0.05)
        xs = [b[0] for b in bases.values()]
        palm = (min(xs) - fw * 0.75, palm_top, max(xs) + fw * 0.75, palm_top + ku * 1.9)
        inward = 1 if side == "L" else -1
        # thumb rests on the space bar
        thumb = side + "1"
        tb = (palm[2] - fw * 0.2, palm_top + ku * 1.3) if side == "L" else \
            (palm[0] + fw * 0.2, palm_top + ku * 1.3)
        tt = (space_x - inward * ku * 1.15, space_y + tip_drop * 0.3)
        shapes = []
        for f in fingers:
            active = f in reach
            tx, ty = centers[reach[f] if active else HOME_KEYS[f]]
            shapes.append((f, bases[f], (tx, ty + tip_drop), active))
        shapes.append((thumb, tb, tt, "Space" in target_keys))

        # sleeve and palm
        sx1, sx2 = hand_cx - ku * 1.3, hand_cx + ku * 1.3
        rounded_rect(cv, sx1, palm[3] - ku * 0.25, sx2, palm[3] + ku * 0.75, ku * 0.25,
                     fill=theme["sleeve"], outline=shade(theme["sleeve"], -0.25), width=2,
                     tags=tags)
        art.heart(cv, hand_cx, palm[3] + ku * 0.3, ku * 0.2, fill="#ffffff", tags=tags)
        rounded_rect(cv, *palm, ku * 0.8, outline=line, width=2.5, tags=tags, **fill_kw(skin))
        for f, (bx, by), (tx, ty), active in shapes:
            color = theme["target"] if active else skin
            if active:
                cv.create_line(bx, by, tx, ty, width=fw + ku * 0.35, fill=theme["target"],
                               capstyle="round", tags=tags,
                               **({"stipple": "gray25"} if CAN_STIPPLE else {}))
            cv.create_polygon(_finger_shape(bx, by, tx, ty, fw), tags=tags,
                              outline=theme["accent"] if active else line,
                              width=4 if active else 2.5, **fill_kw(color))
            # painted nail in the finger's colour
            dx, dy = tx - bx, ty - by
            length = math.hypot(dx, dy) or 1
            nx, ny = tx + dx / length * fw * 0.05, ty + dy / length * fw * 0.05
            nail = FINGER_COLORS[f][1]
            r = fw * (0.36 if active else 0.3)
            oval(cv, nx, ny, r, r * 1.1, fill=nail, outline=shade(nail, -0.25), tags=tags)
            oval(cv, nx - r * 0.35, ny - r * 0.4, r * 0.25, r * 0.25, fill="#ffffff",
                 outline="", tags=tags)
            if active:
                art.sparkle(cv, nx + fw * 0.7, ny - fw * 0.75, fw * 0.4, theme["accent"],
                            tags=tags)
