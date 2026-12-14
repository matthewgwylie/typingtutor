"""Per-player settings: theme, buddy, hand colour, helpers."""

import tkinter as tk
from tkinter import messagebox

from .. import art, themes
from ..art import mix, shade
from ..ui import Scene, button, card, clickable, toggle
from .profiles import draw_theme_swatch

TOGGLES = [
    ("show_hands", "Show the helper hands"),
    ("hands_on_keys", "Put the hands right on the keys"),
    ("show_keyboard", "Show the keyboard"),
    ("finger_colors", "Colour keys by finger"),
    ("backspace_mode", "Fix mistakes with Backspace (like real typing tests)"),
    ("sound", "Beep when I press a wrong key"),
    ("level", "Advanced typist (opens the Advanced Course)"),
    ("unlock_all", "Unlock all lessons (for grown-ups)"),
]


class SettingsScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.name_var = tk.StringVar(value=app.user["name"])
        self.entry = tk.Entry(self, textvariable=self.name_var, font=self.fonts["h2"],
                              justify="center", relief="flat", bd=0, highlightthickness=3,
                              width=14)

    def draw(self, w, h):
        t, f, u = self.theme, self.fonts, self.app.user
        self.header(w, "Settings", back=self._back)
        gap = 24
        lx0, lx1 = 40, w / 2 - gap / 2
        rx0, rx1 = w / 2 + gap / 2, w - 40
        y0, y1 = 100, h - 30

        # left: name, buddy, theme
        card(self, lx0, y0, lx1, y1, t)
        self.create_text(lx0 + 30, y0 + 34, text="My name", anchor="w", font=f["h2"],
                         fill=t["text"])
        self.entry.config(fg=t["text"], bg=mix(t["card"], t["bg_top"], 0.5),
                          highlightbackground=t["card_outline"], highlightcolor=t["accent"],
                          insertbackground=t["accent"])
        self.create_window(lx0 + 30, y0 + 64, window=self.entry, width=260, height=46,
                           anchor="nw")
        button(self, lx0 + 306, y0 + 64, 110, 46, "Save", self._save_name, t, "secondary")

        self.create_text(lx0 + 30, y0 + 150, text="My buddy", anchor="w", font=f["h2"],
                         fill=t["text"])
        n = len(art.AVATARS)
        cols = 4
        step = min(100, (lx1 - lx0 - 40) / cols)
        for i, kind in enumerate(art.AVATARS):
            r, c = divmod(i, cols)
            ax = lx0 + 30 + step * (c + 0.5)
            ay = y0 + 210 + r * step * 0.95
            tag = "av_" + kind
            sel = kind == u["avatar"]
            art.oval(self, ax, ay, step * 0.42, step * 0.42, tags=(tag,),
                     fill=mix(t["bg_top"], t["card"], 0.3) if sel else t["card"],
                     outline=t["accent"] if sel else t["card_outline"], width=4 if sel else 2)
            art.avatar(self, kind, ax, ay + 3, step * 0.25, tags=(tag,))
            clickable(self, tag, lambda k=kind: self._set(avatar=k))

        ty = y0 + 210 + 2 * step * 0.95 + 10
        self.create_text(lx0 + 30, ty, text="My theme", anchor="w", font=f["h2"], fill=t["text"])
        n = len(themes.THEME_ORDER)
        sw = (lx1 - lx0 - 60 - (n - 1) * 10) / n
        sh = min(80, max(40, y1 - ty - 70))
        for i, key in enumerate(themes.THEME_ORDER):
            th = themes.THEMES[key]
            sx = lx0 + 30 + i * (sw + 10)
            tag = "th_" + key
            draw_theme_swatch(self, sx, ty + 28, sw, sh, th, key == u["theme"], tags=(tag,))
            self.create_text(sx + sw / 2, ty + 28 + sh + 16, text=th["name"], font=f["tiny"],
                             fill=t["text"], width=sw, justify="center", tags=(tag,))
            clickable(self, tag, lambda k=key: self._set(theme=k))

        # right: helpers and hand colour
        card(self, rx0, y0, rx1, y1, t)
        self.create_text(rx0 + 30, y0 + 34, text="Typing helpers", anchor="w", font=f["h2"],
                         fill=t["text"])
        yy = y0 + 72
        for key, label in TOGGLES:
            on = (u.get("level") == "advanced") if key == "level" else u["settings"][key]
            toggle(self, rx0 + 30, yy - 17, on, lambda k=key: self._flip(k), t)
            self.create_text(rx0 + 110, yy, text=label, anchor="w", font=f["body"],
                             fill=t["text"], width=rx1 - rx0 - 130)
            yy += 44
        self.create_text(rx0 + 30, yy + 10, text="Helper hand colour", anchor="w",
                         font=f["h2"], fill=t["text"])
        for i, tone in enumerate(themes.SKIN_TONES):
            cx = rx0 + 56 + i * 64
            tag = "skin%d" % i
            sel = tone == u["settings"]["skin"]
            art.oval(self, cx, yy + 62, 26, 26, fill=tone, tags=(tag,),
                     outline=t["accent"] if sel else shade(tone, -0.25), width=5 if sel else 2)
            clickable(self, tag, lambda c=tone: self._set_setting(skin=c))
        by = yy + 110
        if by + 50 < y1:
            button(self, rx0 + 30, by, 240, 46, "Start over (reset)", self._reset, t, "plain",
                   font=f["bodyb"])

    # ----- actions ---------------------------------------------------------
    def _set(self, **changes):
        self.app.store.update_settings(self.app.user_id, **changes)
        self.redraw()

    def _set_setting(self, **changes):
        self._set(**changes)

    def _flip(self, key):
        u = self.app.user
        if key == "level":
            self._set(level="beginner" if u.get("level") == "advanced" else "advanced")
        else:
            self._set(**{key: not u["settings"][key]})

    def _save_name(self):
        name = self.name_var.get().strip()[:16]
        if name:
            self._set(name=name)
            self.focus_set()

    def _reset(self):
        u = self.app.user
        if messagebox.askyesno("Start over?",
                               f"Erase all of {u['name']}'s stars, stickers and history?\n\n"
                               "This cannot be undone.", icon="warning", parent=self):
            self.app.store.reset_progress(u["id"])
            self.redraw()

    def _back(self):
        name = self.name_var.get().strip()[:16]
        if name and name != self.app.user["name"]:
            self.app.store.update_settings(self.app.user_id, name=name)
        self.app.show("home")

    def on_key(self, event):
        if event.keysym in ("Return", "KP_Enter") and self.focus_get() is self.entry:
            self._save_name()
        elif event.keysym == "Escape":
            self._back()
