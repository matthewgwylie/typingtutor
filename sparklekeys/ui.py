"""Shared UI pieces: fonts, scenes, canvas-drawn buttons and cards."""

import itertools
import random
import tkinter as tk
import tkinter.font as tkfont

from . import art
from .art import mix, shade, rounded_rect

_ids = itertools.count()

FUN_FONTS = ["Comic Sans MS", "Chalkboard SE", "Comic Neue", "Baloo 2", "Nunito",
             "Arial Rounded MT Bold", "Verdana", "DejaVu Sans", "Helvetica"]
MONO_FONTS = ["Consolas", "Menlo", "Courier New", "DejaVu Sans Mono", "Liberation Mono",
              "Courier"]


def make_fonts(root):
    families = {f.lower(): f for f in tkfont.families(root)}

    def pick(cands):
        for c in cands:
            if c.lower() in families:
                return families[c.lower()]
        return cands[-1]

    fun, mono = pick(FUN_FONTS), pick(MONO_FONTS)

    def F(fam, size, weight="normal"):
        # Negative sizes are pixels, so text matches the pixel-based layout on
        # every system (Windows, macOS and Linux use different points-per-pixel).
        return tkfont.Font(root=root, family=fam, size=-round(size * 4 / 3), weight=weight)

    return {
        "huge": F(fun, 54, "bold"), "title": F(fun, 34, "bold"), "h1": F(fun, 26, "bold"),
        "h2": F(fun, 19, "bold"), "body": F(fun, 14), "bodyb": F(fun, 14, "bold"),
        "small": F(fun, 11), "smallb": F(fun, 11, "bold"), "button": F(fun, 15, "bold"),
        "typing": F(mono, 30, "bold"), "typing_next": F(mono, 19), "key": F(fun, 13, "bold"),
        "keysmall": F(fun, 9, "bold"), "bubble": F(fun, 24, "bold"), "tiny": F(fun, 9),
    }


def draw_background(cv, w, h, theme, decor=True, count=22):
    steps = 40
    for i in range(steps):
        y0 = h * i / steps
        y1 = h * (i + 1) / steps + 1
        cv.create_rectangle(0, y0, w, y1, outline="", tags=("bg",),
                            fill=mix(theme["bg_top"], theme["bg_bottom"], i / (steps - 1)))
    if decor:
        rng = random.Random(theme["seed"])
        for _ in range(theme.get("decor_count", count)):
            fx, fy = rng.random(), rng.random()
            kind = rng.choice(theme["decor"])
            color = rng.choice(theme["decor_colors"])
            size = rng.uniform(9, 22)
            art.draw_thing(cv, kind, fx * w, fy * h, size, color, tags=("bg",))


def card(cv, x1, y1, x2, y2, theme, radius=22, fill=None, outline=None, tags=(), width=3):
    rounded_rect(cv, x1 + 3, y1 + 5, x2 + 3, y2 + 5, radius, outline="", tags=tags,
                 fill=mix(theme["bg_bottom"], "#000000", 0.12))
    return rounded_rect(cv, x1, y1, x2, y2, radius, fill=fill or theme["card"],
                        outline=outline or theme["card_outline"], width=width, tags=tags)


def button(cv, x, y, w, h, text, command, theme, style="primary", font=None, tags=(),
           radius=None, icon=None, enabled=True):
    """A rounded, bouncy button drawn on a canvas. (x, y) is the top-left corner."""
    tag = "btn%d" % next(_ids)
    alltags = (tag,) + tuple(tags)
    if style == "primary":
        fill, hover, fg = theme["button"], theme["button_hover"], theme["button_text"]
    elif style == "secondary":
        fill, hover, fg = theme["button2"], theme["button2_hover"], theme["button_text"]
    else:  # "plain"
        fill, hover, fg = theme["card"], mix(theme["card"], theme["accent"], 0.15), theme["text"]
    if not enabled:
        fill = hover = mix(fill, "#c8c0cc", 0.7)
        fg = shade(fg, -0.1) if style == "plain" else "#ffffff"
    radius = h / 2 if radius is None else radius
    rounded_rect(cv, x, y + 4, x + w, y + h + 4, radius, fill=shade(fill, -0.25), outline="",
                 tags=alltags)
    rounded_rect(cv, x, y, x + w, y + h, radius, fill=fill, outline=shade(fill, -0.18),
                 width=2, tags=alltags + (tag + "body",))
    tx = x + w / 2
    if icon:
        isz = h * 0.3
        art.draw_thing(cv, icon, x + h * 0.55, y + h / 2, isz, tags=alltags)
        tx = x + h * 0.55 + (w - h * 0.55) / 2 + isz * 0.3
    cv.create_text(tx, y + h / 2, text=text, fill=fg, font=font or cv.app.fonts["button"],
                   tags=alltags)
    if not enabled:
        return tag

    def enter(_e):
        try:
            cv.itemconfig(tag + "body", fill=hover)
            cv.config(cursor="hand2")
        except tk.TclError:
            pass

    def leave(_e):
        try:
            cv.itemconfig(tag + "body", fill=fill)
            cv.config(cursor="")
        except tk.TclError:
            pass

    def click(_e):
        cv.move(tag, 0, 2)
        cv.app.root.after(60, command)

    cv.tag_bind(tag, "<Enter>", enter)
    cv.tag_bind(tag, "<Leave>", leave)
    cv.tag_bind(tag, "<Button-1>", click)
    return tag


def clickable(cv, tag, command):
    """Make an existing group of canvas items clickable."""
    def enter(_e):
        try:
            cv.config(cursor="hand2")
        except tk.TclError:
            pass

    def leave(_e):
        try:
            cv.config(cursor="")
        except tk.TclError:
            pass

    cv.tag_bind(tag, "<Enter>", enter)
    cv.tag_bind(tag, "<Leave>", leave)
    cv.tag_bind(tag, "<Button-1>", lambda e: cv.app.root.after(30, command))


def toggle(cv, x, y, on, command, theme, tags=()):
    tag = "tgl%d" % next(_ids)
    alltags = (tag,) + tuple(tags)
    w, h = 64, 34
    fill = theme["accent"] if on else "#cfc6d8"
    rounded_rect(cv, x, y, x + w, y + h, h / 2, fill=fill, outline=shade(fill, -0.2), width=2,
                 tags=alltags)
    kx = x + w - h / 2 if on else x + h / 2
    art.oval(cv, kx, y + h / 2, h / 2 - 4, h / 2 - 4, fill="#ffffff", outline="", tags=alltags)
    if on:
        art.heart(cv, kx, y + h / 2 + 1, 8, fill=theme["accent"], tags=alltags)
    clickable(cv, tag, command)
    return tag


def stars_row(cv, x, y, n, total=3, size=12, gap=None, tags=(), empty="#e4dcea"):
    gap = gap or size * 2.4
    x0 = x - gap * (total - 1) / 2
    for i in range(total):
        art.star(cv, x0 + i * gap, y, size, fill="#ffcf3d" if i < n else empty, tags=tags)


class Scene(tk.Canvas):
    """A full-window screen. Subclasses implement draw(w, h)."""

    def __init__(self, app, **kw):
        super().__init__(app.root, highlightthickness=0, bd=0, bg="#ffffff")
        self.app = app
        self._afters = set()
        self._last_size = None
        self.bind("<Configure>", self._on_configure)

    @property
    def theme(self):
        return self.app.theme

    @property
    def fonts(self):
        return self.app.fonts

    def _on_configure(self, event):
        size = (event.width, event.height)
        if size != self._last_size:
            self._last_size = size
            self.redraw()

    def redraw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20 or h < 20:
            return
        draw_background(self, w, h, self.theme)
        self.draw(w, h)

    def draw(self, w, h):
        pass

    def on_key(self, event):
        pass

    def later(self, ms, fn):
        holder = {}

        def run():
            self._afters.discard(holder.get("id"))
            if self.winfo_exists():
                fn()

        holder["id"] = self.app.root.after(ms, run)
        self._afters.add(holder["id"])
        return holder["id"]

    def cancel(self, after_id):
        if after_id in self._afters:
            self._afters.discard(after_id)
            self.app.root.after_cancel(after_id)

    def close(self):
        for aid in list(self._afters):
            try:
                self.app.root.after_cancel(aid)
            except tk.TclError:
                pass
        self._afters.clear()
        self.destroy()

    # common header with a back button and title
    def header(self, w, title, back_text="Home", back=None, subtitle=None):
        t = self.theme
        if back is not None:
            button(self, 24, 20, 120, 46, back_text, back, t, style="plain")
        self.create_text(w / 2, 44, text=title, font=self.fonts["h1"], fill=t["text"])
        if subtitle:
            self.create_text(w / 2, 78, text=subtitle, font=self.fonts["body"], fill=t["subtext"])
