"""'Who's typing today?' - choose, add or remove players."""

import tkinter as tk
from tkinter import messagebox

from .. import APP_NAME, art, themes
from .. import storage as S
from ..art import mix, shade
from ..ui import Scene, button, card, clickable, rounded_rect, draw_background


class ProfilesScene(Scene):
    PER_PAGE = 8

    def __init__(self, app, mode="pick"):
        super().__init__(app)
        self.mode = mode
        self.page = 0
        self.new_avatar = "kitty"
        self.new_theme = "unicorn"
        self.new_level = "beginner"
        self.name_var = tk.StringVar()
        self.entry = tk.Entry(self, textvariable=self.name_var, font=self.fonts["h2"],
                              justify="center", relief="flat", bd=0, highlightthickness=3,
                              width=16)
        self.name_var.trace_add("write", self._limit_name)

    @property
    def theme(self):
        if self.mode == "create":
            return themes.get(self.new_theme)
        return themes.get("unicorn")

    def _limit_name(self, *_):
        v = self.name_var.get()
        if len(v) > 16:
            self.name_var.set(v[:16])

    def draw(self, w, h):
        if self.mode == "create":
            self.draw_create(w, h)
        else:
            self.draw_pick(w, h)

    # ----- choosing a player ---------------------------------------------
    def draw_pick(self, w, h):
        t = self.theme
        f = self.fonts
        self.create_text(w / 2 + 3, h * 0.11 + 3, text=APP_NAME, font=f["huge"], fill="#ffffff")
        self.create_text(w / 2, h * 0.11, text=APP_NAME, font=f["huge"], fill=t["accent"])
        tw = f["huge"].measure(APP_NAME)
        art.draw_thing(self, "sparkle", w / 2 - tw / 2 - 40, h * 0.1, 22)
        art.draw_thing(self, "sparkle", w / 2 + tw / 2 + 40, h * 0.1, 22)
        self.create_text(w / 2, h * 0.11 + 58, text="Who's typing today?", font=f["h2"],
                         fill=t["text"])

        users = self.app.store.users()
        items = users + [None]  # None = "new player" card
        pages = max(1, (len(items) + self.PER_PAGE - 1) // self.PER_PAGE)
        self.page = min(self.page, pages - 1)
        shown = items[self.page * self.PER_PAGE:(self.page + 1) * self.PER_PAGE]
        cols = 4
        cw, ch, gap = 200, 210, 26
        rows = (len(shown) + cols - 1) // cols
        top = h * 0.11 + 110
        for i, user in enumerate(shown):
            r, c = divmod(i, cols)
            in_row = min(cols, len(shown) - r * cols)
            x0 = w / 2 - (in_row * cw + (in_row - 1) * gap) / 2 + c * (cw + gap)
            y0 = top + r * (ch + gap)
            if user is None:
                self._new_card(x0, y0, cw, ch)
            else:
                self._user_card(user, x0, y0, cw, ch)
        if pages > 1:
            yb = top + rows * (ch + gap) + 4
            if self.page > 0:
                button(self, w / 2 - 190, yb, 160, 44, "< More", self._prev_page, t, "secondary")
            if self.page < pages - 1:
                button(self, w / 2 + 30, yb, 160, 44, "More >", self._next_page, t, "secondary")
        self.create_text(w / 2, h - 22, text="Each player's progress is saved automatically.",
                         font=f["small"], fill=t["subtext"])

    def _prev_page(self):
        self.page -= 1
        self.redraw()

    def _next_page(self):
        self.page += 1
        self.redraw()

    def _user_card(self, user, x, y, w, h):
        ut = themes.get(user["theme"])
        tag = "user_" + user["id"]
        card(self, x, y, x + w, y + h, ut, tags=(tag,))
        rounded_rect(self, x + 10, y + 10, x + w - 10, y + 120, 18, outline="", tags=(tag,),
                     fill=mix(ut["bg_top"], ut["bg_bottom"], 0.5))
        art.avatar(self, user["avatar"], x + w / 2, y + 72, 42, tags=(tag,))
        self.create_text(x + w / 2, y + 148, text=user["name"], font=self.fonts["h2"],
                         fill=ut["text"], tags=(tag,))
        stars = S.total_stars(user)
        art.star(self, x + w / 2 - 34, y + 184, 11, tags=(tag,))
        self.create_text(x + w / 2 - 18, y + 184, text=f"{stars} stars", anchor="w",
                         font=self.fonts["bodyb"], fill=ut["subtext"], tags=(tag,))
        clickable(self, tag, lambda uid=user["id"]: self.app.login(uid))
        # small delete button
        dtag = "del_" + user["id"]
        art.oval(self, x + w - 14, y + 14, 13, 13, fill="#ffffff", outline="#e0b0c8", width=2,
                 tags=(dtag,))
        self.create_text(x + w - 14, y + 13, text="x", font=self.fonts["smallb"],
                         fill="#c0607f", tags=(dtag,))
        clickable(self, dtag, lambda u=user: self._delete(u))

    def _new_card(self, x, y, w, h):
        t = self.theme
        tag = "newplayer"
        rounded_rect(self, x, y, x + w, y + h, 22, fill=mix(t["card"], t["bg_top"], 0.4),
                     outline=t["accent"], width=3, dash=(8, 6), tags=(tag,))
        art.oval(self, x + w / 2, y + 80, 40, 40, fill=t["accent"], outline="", tags=(tag,))
        self.create_text(x + w / 2, y + 78, text="+", font=self.fonts["title"], fill="#ffffff",
                         tags=(tag,))
        self.create_text(x + w / 2, y + 150, text="New Player", font=self.fonts["h2"],
                         fill=t["text"], tags=(tag,))
        self.create_text(x + w / 2, y + 182, text="Make a profile", font=self.fonts["body"],
                         fill=t["subtext"], tags=(tag,))
        clickable(self, tag, self._start_create)

    def _delete(self, user):
        ok = messagebox.askyesno(
            "Remove player?",
            f"Remove {user['name']} and all of their progress?\n\nThis cannot be undone.",
            icon="warning", parent=self)
        if ok:
            self.app.store.delete_user(user["id"])
            self.redraw()

    # ----- creating a player ---------------------------------------------
    def _start_create(self):
        self.mode = "create"
        self.name_var.set("")
        self.redraw()
        self.entry.focus_set()

    def _cancel_create(self):
        self.mode = "pick"
        self.focus_set()
        self.redraw()

    def draw_create(self, w, h):
        t = self.theme
        f = self.fonts
        cw, chh = min(900, w - 60), min(650, h - 40)
        x0, y0 = (w - cw) / 2, (h - chh) / 2
        card(self, x0, y0, x0 + cw, y0 + chh, t)
        self.create_text(w / 2, y0 + 38, text="Hello, new typist!", font=f["h1"], fill=t["accent"])
        self.create_text(w / 2, y0 + 84, text="What's your name?", font=f["h2"], fill=t["text"])
        self.entry.config(fg=t["text"], bg=mix(t["card"], t["bg_top"], 0.5),
                          highlightbackground=t["card_outline"], highlightcolor=t["accent"],
                          insertbackground=t["accent"])
        self.create_window(w / 2, y0 + 126, window=self.entry, width=340, height=48)

        self.create_text(w / 2, y0 + 180, text="Pick a buddy", font=f["h2"], fill=t["text"])
        n = len(art.AVATARS)
        step = min(96, (cw - 40) / n)
        for i, kind in enumerate(art.AVATARS):
            ax = w / 2 + (i - (n - 1) / 2) * step
            ay = y0 + 236
            tag = "av_" + kind
            sel = kind == self.new_avatar
            art.oval(self, ax, ay, step * 0.45, step * 0.45, tags=(tag,),
                     fill=mix(t["bg_top"], t["card"], 0.3) if sel else t["card"],
                     outline=t["accent"] if sel else t["card_outline"], width=4 if sel else 2)
            art.avatar(self, kind, ax, ay + 3, step * 0.27, tags=(tag,))
            clickable(self, tag, lambda k=kind: self._set_avatar(k))
        self.create_text(w / 2, y0 + 288, text=art.AVATAR_NAMES[self.new_avatar],
                         font=f["bodyb"], fill=t["subtext"])

        self.create_text(w / 2, y0 + 322, text="How much typing have you done?", font=f["h2"],
                         fill=t["text"])
        levels = [("beginner", "I'm just starting"), ("advanced", "I can already type")]
        for i, (key, label) in enumerate(levels):
            style = "primary" if key == self.new_level else "plain"
            button(self, w / 2 - 250 + i * 260, y0 + 344, 240, 44, label,
                   lambda k=key: self._set_level(k), t, style, font=f["bodyb"])

        self.create_text(w / 2, y0 + 418, text="Pick a theme", font=f["h2"], fill=t["text"])
        n = len(themes.THEME_ORDER)
        sw = min(150, (cw - 60) / n - 10)
        for i, key in enumerate(themes.THEME_ORDER):
            th = themes.THEMES[key]
            sx = w / 2 + (i - (n - 1) / 2) * (sw + 12) - sw / 2
            sy = y0 + 442
            tag = "th_" + key
            draw_theme_swatch(self, sx, sy, sw, 64, th, key == self.new_theme, tags=(tag,))
            self.create_text(sx + sw / 2, sy + 82, text=th["name"], font=f["smallb"],
                             fill=t["text"], tags=(tag,), width=sw + 8, justify="center")
            clickable(self, tag, lambda k=key: self._set_theme(k))

        button(self, w / 2 - 230, y0 + chh - 70, 200, 52, "Cancel", self._cancel_create, t,
               "plain")
        button(self, w / 2 + 30, y0 + chh - 70, 200, 52, "Let's go!", self._create_player, t,
               icon="heart")

    def _set_avatar(self, kind):
        self.new_avatar = kind
        self.redraw()

    def _set_level(self, key):
        self.new_level = key
        self.redraw()

    def _set_theme(self, key):
        self.new_theme = key
        self.redraw()

    def _create_player(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showinfo("Your name", "Please type your name first!", parent=self)
            self.entry.focus_set()
            return
        user = self.app.store.add_user(name, self.new_avatar, self.new_theme, self.new_level)
        self.app.login(user["id"])

    def on_key(self, event):
        if self.mode == "create":
            if event.keysym in ("Return", "KP_Enter"):
                self._create_player()
            elif event.keysym == "Escape":
                self._cancel_create()


def draw_theme_swatch(cv, x, y, w, h, theme, selected, tags=()):
    rounded_rect(cv, x - 4, y - 4, x + w + 4, y + h + 4, 18,
                 fill=theme["accent"] if selected else "", outline="", tags=tags)
    rounded_rect(cv, x, y, x + w, y + h, 15, fill=theme["bg_top"],
                 outline=shade(theme["card_outline"], -0.1), width=2, tags=tags)
    rounded_rect(cv, x + 4, y + h * 0.5, x + w - 4, y + h - 4, 12, fill=theme["bg_bottom"],
                 outline="", tags=tags)
    kinds = theme["decor"]
    for i in range(3):
        art.draw_thing(cv, kinds[i % len(kinds)], x + w * (0.22 + 0.28 * i), y + h * 0.5, h * 0.16,
                       theme["decor_colors"][i % len(theme["decor_colors"])] if kinds[i % len(kinds)]
                       not in ("rainbow",) else None, tags=tags)
    rounded_rect(cv, x + w * 0.3, y + h * 0.78, x + w * 0.7, y + h * 0.92, 6, fill=theme["button"],
                 outline="", tags=tags)
