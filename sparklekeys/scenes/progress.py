"""Progress report: speed chart, key accuracy map, sticker book."""

from .. import art, rewards
from .. import keyboard_view as KV
from .. import lessons as L
from .. import storage as S
from ..art import mix, shade, rounded_rect
from ..fingers import key_for_char
from ..ui import Scene, button, card

TABS = [("speed", "Speed"), ("keys", "Key Report"), ("stickers", "Sticker Book")]


class ProgressScene(Scene):
    def __init__(self, app, tab="speed"):
        super().__init__(app)
        self.tab = tab

    def draw(self, w, h):
        t, f, u = self.theme, self.fonts, self.app.user
        self.header(w, f"{u['name']}'s Progress", back=lambda: self.app.show("home"))
        tw = 190
        x = w / 2 - (len(TABS) * tw + (len(TABS) - 1) * 14) / 2
        for key, label in TABS:
            style = "primary" if key == self.tab else "plain"
            button(self, x, 84, tw, 46, label, lambda k=key: self._set_tab(k), t, style)
            x += tw + 14
        box = (40, 150, w - 40, h - 30)
        card(self, *box, t)
        getattr(self, "draw_" + self.tab)(*box)

    def _set_tab(self, tab):
        self.tab = tab
        self.redraw()

    # ----- speed -----------------------------------------------------------
    def draw_speed(self, x0, y0, x1, y1):
        t, f, u = self.theme, self.fonts, self.app.user
        mins = int(u["total_seconds"] // 60)
        facts = [
            ("Best speed", f"{S.best_wpm(u):.0f} wpm"),
            ("Recent speed", f"{S.recent_wpm(u):.0f} wpm"),
            ("Practice time", f"{mins // 60}h {mins % 60}m" if mins >= 60 else f"{mins} min"),
            ("Lessons done", f"{S.lessons_completed(u)}"),
            ("Best streak", f"{u['streak'].get('best', 0)} day" + ("" if u['streak'].get('best', 0) == 1 else "s")),
        ]
        fw = (x1 - x0 - 40) / len(facts)
        for i, (label, val) in enumerate(facts):
            cx = x0 + 20 + fw * (i + 0.5)
            self.create_text(cx, y0 + 34, text=val, font=f["h2"], fill=t["text"])
            self.create_text(cx, y0 + 62, text=label, font=f["small"], fill=t["subtext"])

        hist = [hh for hh in u["history"] if hh["wpm"] > 0][-25:]
        cx0, cy0, cx1, cy1 = x0 + 70, y0 + 110, x1 - 30, y1 - 50
        self.create_text((cx0 + cx1) / 2, y0 + 92, text="Speed in your last lessons",
                         font=f["bodyb"], fill=t["text"])
        if len(hist) < 2:
            art.draw_thing(self, "rainbow", (x0 + x1) / 2, (cy0 + cy1) / 2, 60)
            self.create_text((x0 + x1) / 2, (cy0 + cy1) / 2 + 70,
                             text="Finish a couple of lessons to see your speed chart grow!",
                             font=f["body"], fill=t["subtext"])
            return
        top = max(10, max(hh["wpm"] for hh in hist))
        top = (int(top / 5) + 1) * 5
        step = next(s for s in (2, 5, 10, 20, 50, 100, 200) if top / s <= 8)
        top = ((top + step - 1) // step) * step
        for v in range(0, top + 1, step):
            yy = cy1 - (cy1 - cy0) * v / top
            self.create_line(cx0, yy, cx1, yy, fill=mix(t["card_outline"], t["card"], 0.5),
                             dash=(3, 4))
            self.create_text(cx0 - 10, yy, text=str(v), anchor="e", font=f["small"],
                             fill=t["subtext"])
        self.create_text(x0 + 24, (cy0 + cy1) / 2, text="wpm", angle=90, font=f["smallb"],
                         fill=t["subtext"])
        n = len(hist)
        pts = []
        for i, hh in enumerate(hist):
            px = cx0 + 20 + (cx1 - cx0 - 40) * i / (n - 1)
            py = cy1 - (cy1 - cy0) * hh["wpm"] / top
            pts.append((px, py, hh))
        # soft area under the line
        poly = [cx0 + 20, cy1] + [c for p in pts for c in p[:2]] + [pts[-1][0], cy1]
        self.create_polygon(poly, fill=mix(t["accent"], t["card"], 0.8), outline="")
        self.create_line(*[c for p in pts for c in p[:2]], fill=t["accent"], width=4,
                         smooth=True, capstyle="round")
        for px, py, hh in pts:
            color = "#ffcf3d" if hh.get("stars", 0) >= 3 else t["accent2"]
            art.heart(self, px, py, 9, color)
        self.create_text((cx0 + cx1) / 2, y1 - 22,
                         text="Each heart is one lesson.  Gold hearts got 3 stars!",
                         font=f["small"], fill=t["subtext"])

    # ----- key report -------------------------------------------------------
    def draw_keys(self, x0, y0, x1, y1):
        t, f, u = self.theme, self.fonts, self.app.user
        totals = {}
        for ch, (hits, misses) in u["key_stats"].items():
            key, _ = key_for_char(ch)
            if key:
                a = totals.setdefault(key, [0, 0])
                a[0] += hits
                a[1] += misses
        fills = {}
        for key, (hits, misses) in totals.items():
            tries = hits + misses
            if tries < 3:
                continue
            acc = hits / tries
            fills[key] = "#a8ecc0" if acc >= 0.95 else "#ffe58a" if acc >= 0.85 else "#ffa3b5"
        self.create_text((x0 + x1) / 2, y0 + 34, text="How well you know each key",
                         font=f["h2"], fill=t["text"])
        ku = KV.keyboard_unit(x1 - x0 - 80, y1 - y0 - 160)
        kx = (x0 + x1) / 2 - 15 * ku / 2
        KV.draw_keyboard(self, kx, y0 + 80, ku, t, f, key_fills=fills, tags=("keys",))
        ly = y0 + 80 + 5.5 * ku + 26
        legend = [("#a8ecc0", "Super! (95%+)"), ("#ffe58a", "Getting there"),
                  ("#ffa3b5", "Needs practice"), ("#eeeaf2", "Not tried yet")]
        lw = 200
        lx = (x0 + x1) / 2 - lw * len(legend) / 2
        for i, (color, label) in enumerate(legend):
            bx = lx + i * lw
            rounded_rect(self, bx, ly - 12, bx + 24, ly + 12, 6, fill=color,
                         outline=shade(color, -0.2))
            self.create_text(bx + 34, ly, text=label, anchor="w", font=f["small"],
                             fill=t["text"])
        weak = S.weak_keys(u)
        if weak and ly + 40 < y1:
            keys = " ".join(k.upper() if k.isalpha() else ("space" if k == " " else k)
                            for k in weak)
            self.create_text((x0 + x1) / 2, ly + 40, font=f["bodyb"], fill=t["accent"],
                             text=f"Practice these in Lessons > Tricky keys:  {keys}")

    # ----- stickers ---------------------------------------------------------
    def draw_stickers(self, x0, y0, x1, y1):
        t, f, u = self.theme, self.fonts, self.app.user
        got = set(u["stickers"])
        self.create_text((x0 + x1) / 2, y0 + 30,
                         text=f"You've collected {len(got)} of {len(rewards.STICKERS)} stickers!",
                         font=f["h2"], fill=t["text"])
        rows = 4
        cols = (len(rewards.STICKERS) + rows - 1) // rows
        cw = (x1 - x0 - 40) / cols
        ch = (y1 - y0 - 70) / rows
        r = min(cw, ch) * 0.26
        for i, (sid, name, kind, how, _test) in enumerate(rewards.STICKERS):
            row, col = divmod(i, cols)
            cx = x0 + 20 + cw * (col + 0.5)
            cy = y0 + 62 + ch * row + r + 6
            if sid in got:
                art.oval(self, cx, cy, r, r, fill="#ffffff", outline=t["accent"], width=3)
                art.draw_thing(self, kind, cx, cy, r * 0.62)
                self.create_text(cx, cy + r + 16, text=name, font=f["small"], fill=t["text"],
                                 width=cw - 8, justify="center")
            else:
                art.oval(self, cx, cy, r, r, fill=mix(t["card"], "#d8d0de", 0.6),
                         outline="#cfc6d8", width=2, dash=(4, 3))
                self.create_text(cx, cy, text="?", font=f["h1"], fill="#b5aebb")
                self.create_text(cx, cy + r + 14, text=how, font=f["tiny"], fill=t["subtext"],
                                 width=cw - 10, justify="center")

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("home")
