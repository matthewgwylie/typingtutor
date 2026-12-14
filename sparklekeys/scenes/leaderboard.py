"""Leaderboards shared by everyone who plays on this computer."""

from .. import art
from .. import storage as S
from ..art import mix, rounded_rect
from ..ui import Scene, button, card

PLAY = {"race_sprint": ("prorace", {"kind": "sprint"}),
        "race_classic": ("prorace", {"kind": "classic"}),
        "race_marathon": ("prorace", {"kind": "marathon"}),
        "test1": ("speedtest", {"board": "test1"}),
        "test3": ("speedtest", {"board": "test3"}),
        "wordstorm": ("wordstorm", {})}


class LeaderboardScene(Scene):
    SHOW = 10

    def __init__(self, app, board="race_classic"):
        super().__init__(app)
        self.board = board

    def draw(self, w, h):
        t, f = self.theme, self.fonts
        self.header(w, "Leaderboards", back=lambda: self.app.show("home"))
        button(self, w - 200, 20, 170, 46, "Games", lambda: self.app.show("games"), t, "plain")
        # board list
        lx0, lx1, y = 30, 300, 100
        for board, (title, _key) in S.BOARDS.items():
            style = "primary" if board == self.board else "plain"
            button(self, lx0, y, lx1 - lx0, 50, title, lambda b=board: self._pick(b), t, style,
                   font=f["bodyb"], radius=16)
            y += 62
        self.create_text((lx0 + lx1) / 2, y + 30, width=lx1 - lx0, justify="center",
                         font=f["small"], fill=t["subtext"],
                         text="Leaderboards are shared by every player on this computer. "
                              f"Runs need {S.LEADERBOARD_MIN_ACCURACY}% accuracy to count, and "
                              "each player's best run is kept.")

        # table
        px0, px1, py0, py1 = lx1 + 30, w - 30, 100, h - 30
        card(self, px0, py0, px1, py1, t)
        title, key = S.BOARDS[self.board]
        self.create_text(px0 + 30, py0 + 36, text=title, anchor="w", font=f["h1"],
                         fill=t["accent"])
        scene, kwargs = PLAY[self.board]
        button(self, px1 - 170, py0 + 14, 146, 46, "Play", lambda: self.app.show(scene, **kwargs),
               t, icon="heart")
        entries = self.app.store.leaderboard(self.board)
        cols = [("Rank", 0.06), ("Player", 0.2),
                ("Score" if key == "score" else "Speed", 0.55), ("Accuracy", 0.72),
                ("Date", 0.88)]
        tw = px1 - px0
        hy = py0 + 86
        for label, fx in cols:
            self.create_text(px0 + tw * fx, hy, text=label, font=f["smallb"], fill=t["subtext"],
                             anchor="w" if label == "Player" else "center")
        if not entries:
            art.draw_thing(self, "trophy", (px0 + px1) / 2, (py0 + py1) / 2, 50)
            self.create_text((px0 + px1) / 2, (py0 + py1) / 2 + 80, font=f["h2"],
                             fill=t["text"], text="No scores yet. Be the first!")
            return
        rh = min(54, (py1 - hy - 70) / self.SHOW)
        me = self.app.user_id
        for i, e in enumerate(entries[:self.SHOW]):
            y = hy + 22 + i * rh
            mine = e["uid"] == me
            if mine:
                rounded_rect(self, px0 + 12, y, px1 - 12, y + rh - 6, 14,
                             fill=mix(t["accent"], t["card"], 0.8), outline=t["accent"], width=2)
            elif i % 2 == 0:
                rounded_rect(self, px0 + 12, y, px1 - 12, y + rh - 6, 14,
                             fill=mix(t["card"], t["bg_bottom"], 0.25), outline="")
            cy = y + (rh - 6) / 2
            if i < 3:
                art.medal(self, px0 + tw * 0.06, cy + 6, rh * 0.32, i + 1)
            else:
                self.create_text(px0 + tw * 0.06, cy, text=f"#{i + 1}", font=f["bodyb"],
                                 fill=t["text"])
            art.avatar(self, e["avatar"], px0 + tw * 0.2 - 4 + rh * 0.3, cy + 2, rh * 0.3)
            self.create_text(px0 + tw * 0.2 + rh * 0.75, cy, text=e["name"], anchor="w",
                             font=f["bodyb"], fill=t["text"])
            main = f"{e['score']:,}" if key == "score" else f"{e['wpm']:.0f} wpm"
            self.create_text(px0 + tw * 0.55, cy, text=main, font=f["h2"], fill=t["text"])
            self.create_text(px0 + tw * 0.72, cy, text=f"{e['acc']:.0f}%", font=f["body"],
                             fill=t["text"])
            self.create_text(px0 + tw * 0.88, cy, text=e["date"], font=f["small"],
                             fill=t["subtext"])
        rank = next((i for i, e in enumerate(entries) if e["uid"] == me), None)
        if rank is None:
            msg = "You're not on this board yet - play to get on it!"
        elif rank >= self.SHOW:
            e = entries[rank]
            main = f"{e['score']:,}" if key == "score" else f"{e['wpm']:.0f} wpm"
            msg = f"You're #{rank + 1} with {main}. Keep practicing to reach the top {self.SHOW}!"
        else:
            msg = f"You're #{rank + 1} on this board!"
        self.create_text((px0 + px1) / 2, py1 - 26, text=msg, font=f["bodyb"], fill=t["accent"])

    def _pick(self, board):
        self.board = board
        self.redraw()

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("home")
