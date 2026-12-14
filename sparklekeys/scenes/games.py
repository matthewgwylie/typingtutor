"""Typing games: Bubble Pop and Rainbow Race."""

import random
import time

from .. import art, rewards
from .. import lessons as L
from .. import storage as S
from ..art import mix, shade, rounded_rect
from ..stats import TypingSession
from ..ui import Scene, button, card, clickable
from .results import Confetti

BUBBLE_COLORS = ["#ff8cc6", "#b59cff", "#7fd6ff", "#8be3b0", "#ffd36e", "#ffa98a"]


class GamesScene(Scene):
    """Menu of fun games and the harder challenges with leaderboards."""

    def draw(self, w, h):
        t, f, u = self.theme, self.fonts, self.app.user
        self.header(w, "Games & Races", back=lambda: self.app.show("home"))
        button(self, w - 230, 20, 200, 46, "Leaderboards", lambda: self.app.show("leaderboard"),
               t, "secondary", font=f["bodyb"], icon="trophy")
        g = u["games"]
        sections = [
            ("Just for fun", [
                ("Bubble Pop", "bubble", "Pop the letter bubbles before they float away.",
                 f"Best score: {g['bubble_best']}", "bubble"),
                ("Rainbow Race", "rainbow", "Race your animal buddies by typing words.",
                 f"Wins: {g['race_wins']}", "race"),
            ]),
            ("Challenges - with leaderboards!", [
                ("Pro Race", "trophy", "Race real passages against leaderboard ghosts.",
                 f"Best: {g.get('pro_best_wpm', 0):.0f} wpm", "prorace"),
                ("Speed Test", "star", "How many words can you type in 1 or 3 minutes?",
                 f"Best: {g.get('test_best_wpm', 0):.0f} wpm", "speedtest"),
                ("Word Storm", "cloud", "Type the falling words before they hit the ground.",
                 f"Best score: {g.get('storm_best', 0)}", "wordstorm"),
            ]),
        ]
        y = 92
        avail = h - y - 30
        for title, tiles in sections:
            th = min(240, avail / 2 - 56)
            self.create_text(50, y + 16, text=title, anchor="w", font=f["h2"], fill=t["text"])
            y += 40
            n = len(tiles)
            tw = min(360, (w - 100 - (n - 1) * 24) / n)
            x = w / 2 - (n * tw + (n - 1) * 24) / 2
            for name, icon, blurb, best, scene in tiles:
                self._tile(x, y, tw, th, name, icon, blurb, best, scene)
                x += tw + 24
            y += th + 20

    def _tile(self, x0, y0, tw, th, title, icon, blurb, best, scene):
        t, f = self.theme, self.fonts
        tag = "game_" + scene
        card(self, x0, y0, x0 + tw, y0 + th, t, tags=(tag,))
        art.oval(self, x0 + 60, y0 + th / 2, 42, 42, fill=mix(t["bg_top"], t["card"], 0.3),
                 outline="", tags=(tag,))
        art.draw_thing(self, icon, x0 + 60, y0 + th / 2, 28, tags=(tag,))
        tx = x0 + 118
        self.create_text(tx, y0 + th * 0.28, text=title, anchor="w", font=f["h2"],
                         fill=t["accent"], tags=(tag,))
        self.create_text(tx, y0 + th * 0.52, text=blurb, anchor="w", font=f["small"],
                         fill=t["text"], width=tw - 135, tags=(tag,))
        self.create_text(tx, y0 + th * 0.8, text=best, anchor="w", font=f["smallb"],
                         fill=t["subtext"], tags=(tag,))
        clickable(self, tag, lambda s=scene: self.app.show(s))

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("home")


class GameOver:
    """Mixin that draws the shared game-over panel."""

    def draw_game_over(self, w, h, title, lines, replay):
        t, f = self.theme, self.fonts
        cw, ch = 560, 420
        x0, y0 = (w - cw) / 2, (h - ch) / 2
        card(self, x0, y0, x0 + cw, y0 + ch, t, tags=("over",))
        self.create_text(w / 2, y0 + 50, text=title, font=f["h1"], fill=t["accent"],
                         tags=("over",))
        y = y0 + 106
        for line in lines:
            self.create_text(w / 2, y, text=line, font=f["h2"], fill=t["text"], tags=("over",))
            y += 40
        new = self.result_info.get("new_stickers") if self.result_info else None
        if new:
            sid = new[0]
            _id, name, kind, _how, _t = rewards.STICKER_BY_ID[sid]
            art.oval(self, w / 2 - 90, y + 34, 30, 30, fill="#ffffff", outline=t["accent"],
                     width=3, tags=("over",))
            art.draw_thing(self, kind, w / 2 - 90, y + 34, 20, tags=("over",))
            self.create_text(w / 2 - 48, y + 34, text=f"New sticker: {name}!", anchor="w",
                             font=f["bodyb"], fill=t["accent"], tags=("over",))
        button(self, w / 2 - 230, y0 + ch - 80, 200, 54, "Games",
               lambda: self.app.show("games"), t, "plain", tags=("over",))
        button(self, w / 2 + 30, y0 + ch - 80, 200, 54, "Play again", replay, t, icon="heart",
               tags=("over",))


# ---------------------------------------------------------------------------
class BubbleScene(GameOver, Scene):
    LIVES = 5

    def __init__(self, app):
        super().__init__(app)
        self.letters = S.learned_letters(app.user)
        self.state = "ready"
        self.bubbles = []
        self.pops = []
        self.score = 0
        self.lives = self.LIVES
        self.misses = 0
        self.result_info = None
        self._last = None
        self._spawn_timer = 0.0

    def draw(self, w, h):
        t, f = self.theme, self.fonts
        button(self, 24, 20, 120, 46, "Games", lambda: self.app.show("games"), t, "plain")
        self.create_text(w / 2, 40, text="Bubble Pop", font=f["h1"], fill=t["text"])
        if self.state == "ready":
            cw, ch = 600, 360
            x0, y0 = (w - cw) / 2, (h - ch) / 2
            card(self, x0, y0, x0 + cw, y0 + ch, t)
            art.draw_thing(self, "bubble", w / 2, y0 + 70, 40)
            self.create_text(w / 2, y0 + 150, font=f["body"], fill=t["text"], width=cw - 60,
                             justify="center",
                             text="Type the letter inside a bubble to pop it.\n"
                                  f"Don't let {self.LIVES} bubbles float away!")
            letters = " ".join(self.letters.upper())
            self.create_text(w / 2, y0 + 215, text=f"Letters: {letters}", font=f["smallb"],
                             fill=t["subtext"], width=cw - 60, justify="center")
            button(self, w / 2 - 110, y0 + ch - 86, 220, 58, "Start!", self.start, t,
                   icon="heart")
            self.create_text(w / 2, y0 + ch - 16, text="or press the space bar",
                             font=f["small"], fill=t["subtext"])
        elif self.state == "over":
            self.draw_frame()
            best = self.app.user["games"]["bubble_best"]
            title = "New high score!" if self.result_info.get("new_best") else "Game over!"
            self.draw_game_over(w, h, title, [f"You popped {self.score} bubbles!",
                                              f"Best: {best}"], self.restart)
        else:
            self.draw_frame()

    def start(self):
        self.state = "playing"
        self._last = time.monotonic()
        self._spawn_timer = 0.0
        self.redraw()
        self.later(30, self.step)

    def restart(self):
        self.app.show("bubble")

    def spawn(self):
        w = self.winfo_width()
        r = random.uniform(32, 44)
        avoid = {b["letter"] for b in self.bubbles}
        choices = [c for c in self.letters if c not in avoid] or list(self.letters)
        self.bubbles.append({
            "letter": random.choice(choices), "x": random.uniform(r + 40, w - r - 40),
            "y": self.winfo_height() - r * 0.5, "r": r, "phase": random.uniform(0, 6.28),
            "speed": 55 + self.score * 1.8 + random.uniform(0, 12),
            "color": random.choice(BUBBLE_COLORS),
        })

    def step(self):
        if self.state != "playing":
            return
        now = time.monotonic()
        dt = min(0.1, now - self._last)
        self._last = now
        self._spawn_timer -= dt
        if self._spawn_timer <= 0:
            self.spawn()
            self._spawn_timer = max(0.55, 1.7 - self.score * 0.035)
        for b in list(self.bubbles):
            b["y"] -= b["speed"] * dt
            b["phase"] += dt * 2
            if b["y"] + b["r"] < 96:
                self.bubbles.remove(b)
                self.lives -= 1
        for p in list(self.pops):
            p["t"] += dt
            if p["t"] > 0.45:
                self.pops.remove(p)
        if self.lives <= 0:
            self.end()
            return
        self.draw_frame()
        self.later(30, self.step)

    def draw_frame(self):
        import math
        self.delete("game")
        t, f = self.theme, self.fonts
        w = self.winfo_width()
        for b in self.bubbles:
            x = b["x"] + math.sin(b["phase"]) * 8
            art.bubble(self, x, b["y"], b["r"], shade(b["color"], -0.1),
                       fill=mix(b["color"], "#ffffff", 0.55), tags=("game",))
            self.create_text(x, b["y"], text=b["letter"], font=f["bubble"], fill="#3a2a5a", tags=("game",))
        for p in self.pops:
            k = p["t"] / 0.45
            for i in range(6):
                a = i * 1.047 + p["t"]
                art.sparkle(self, p["x"] + math.cos(a) * 50 * k, p["y"] + math.sin(a) * 50 * k,
                            12 * (1 - k) + 2, p["color"], tags=("game",))
        self.create_text(w - 30, 30, anchor="e", text=f"Score: {self.score}", font=f["h2"],
                         fill=t["text"], tags=("game",))
        for i in range(self.LIVES):
            art.heart(self, w - 40 - i * 34, 70, 13,
                      fill="#ff5f8f" if i < self.lives else "#e4dcea", tags=("game",))
        self.create_line(0, 96, w, 96, fill=t["card_outline"], dash=(6, 6), tags=("game",))

    def end(self):
        self.state = "over"
        self.bubbles = []
        self.result_info = self.app.store.record_game(self.app.user_id, "bubble",
                                                      score=self.score)
        self.redraw()
        if self.result_info.get("new_best") and self.score > 0:
            Confetti(self)

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("games")
            return
        if self.state == "ready" and event.keysym == "space":
            self.start()
            return
        if self.state != "playing" or not event.char:
            return
        ch = event.char.lower()
        hits = [b for b in self.bubbles if b["letter"] == ch]
        if hits:
            b = min(hits, key=lambda bb: bb["y"])
            self.bubbles.remove(b)
            self.pops.append({"x": b["x"], "y": b["y"], "t": 0.0, "color": b["color"]})
            self.score += 1
        else:
            self.misses += 1


# ---------------------------------------------------------------------------
class RaceScene(GameOver, Scene):
    title = "Rainbow Race"

    def __init__(self, app):
        super().__init__(app)
        u = app.user
        letters = S.learned_letters(u)
        words = L.matching_words(letters)
        rng = random.Random()
        if len(words) < 6:
            words = ["".join(rng.choice(letters) for _ in range(rng.randint(2, 4)))
                     for _ in range(20)]
        text, length = [], 0
        while length < 95:
            wd = rng.choice(words)
            text.append(wd)
            length += len(wd) + 1
        self.text = " ".join(text)
        self.session = TypingSession(
            self.text, backspace_mode=u["settings"].get("backspace_mode", False))
        base = max(6.0, S.recent_wpm(u) or 8.0)
        buddies = [a for a in art.AVATARS if a != u["avatar"]]
        rng.shuffle(buddies)
        self.rivals = [{"avatar": buddies[i], "wpm": base * m, "progress": 0.0}
                       for i, m in enumerate((0.7, 0.9, 1.08))]
        self.state = "ready"
        self.count = 3
        self.go_time = None
        self.result_info = None
        self.finish_place = None

    def draw(self, w, h):
        t, f = self.theme, self.fonts
        button(self, 24, 20, 120, 46, "Games", lambda: self.app.show("games"), t, "plain")
        self.create_text(w / 2, 40, text=self.title, font=f["h1"], fill=t["text"])
        self.draw_track()
        self.draw_typing()
        if self.state == "ready":
            self.create_text(w / 2, h * 0.86, text="Press the space bar or click Start!",
                             font=f["bodyb"], fill=t["subtext"])
            button(self, w / 2 - 100, h * 0.86 - 90, 200, 56, "Start!", self.countdown, t,
                   icon="heart")
        elif self.state == "over":
            self.draw_over()

    def track_box(self):
        w = self.winfo_width()
        return 60, 90, w - 60, 90 + 4 * 74

    def draw_track(self):
        self.delete("track")
        t, f, u = self.theme, self.fonts, self.app.user
        x0, y0, x1, y1 = self.track_box()
        lane_h = (y1 - y0) / 4
        racers = [{"avatar": u["avatar"], "progress": self.session.progress(), "me": True}]
        racers += [dict(r, me=False) for r in self.rivals]
        card(self, x0 - 20, y0 - 14, x1 + 20, y1 + 14, t, tags=("track",))
        for i, racer in enumerate(racers):
            ly = y0 + i * lane_h
            color = art.RAINBOW[i * 2 % len(art.RAINBOW)] if not racer["me"] else t["accent"]
            rounded_rect(self, x0, ly + 6, x1, ly + lane_h - 6, (lane_h - 12) / 2,
                         fill=mix(color, "#ffffff", 0.6), outline="", tags=("track",))
            fx = x1 - 50
            for k in range(int((lane_h - 12) / 10)):
                for j in range(2):
                    c = "#4a3a55" if (k + j) % 2 else "#ffffff"
                    self.create_rectangle(fx + j * 10, ly + 6 + k * 10, fx + j * 10 + 10,
                                          ly + 16 + k * 10, fill=c, outline="", tags=("track",))
            sx = x0 + 120
            px = sx + (fx - 30 - sx) * min(1.0, racer["progress"])
            # sparkle trail
            for k in range(1, 4):
                if px - k * 26 > sx - 10:
                    art.sparkle(self, px - k * 26, ly + lane_h / 2, 9 - k * 2, color,
                                tags=("track",))
            art.avatar(self, racer["avatar"], px, ly + lane_h / 2 + 3, lane_h * 0.3,
                       tags=("track",))
            label = "You" if racer["me"] else racer.get("name")
            if label:
                self.create_text(x0 + 14, ly + 18, text=label, anchor="w",
                                 font=f["smallb"], fill="#4a3a55", tags=("track",))
                if racer.get("wpm") and not racer["me"]:
                    self.create_text(x0 + 14, ly + lane_h - 18, text=f"{racer['wpm']:.0f} wpm",
                                     anchor="w", font=f["tiny"], fill="#6a5a75", tags=("track",))

    def draw_typing(self):
        self.delete("rtype")
        t, f = self.theme, self.fonts
        w, h = self.winfo_width(), self.winfo_height()
        _x0, _y0, _x1, ty1 = self.track_box()
        y0 = ty1 + 40
        cw = min(w - 120, 1000)
        x0 = (w - cw) / 2
        card(self, x0, y0, x0 + cw, y0 + 110, t, tags=("rtype",))
        font = f["typing"]
        chw = font.measure("M")
        n = int((cw - 40) / chw)
        pos = self.session.pos
        start = max(0, pos - n // 4)
        seg = self.text[start:start + n]
        typos = self.session.typos
        for i, ch in enumerate(seg):
            idx = start + i
            cx = x0 + 20 + i * chw + chw / 2
            cy = y0 + 55
            if typos and pos <= idx < pos + len(typos):
                rounded_rect(self, cx - chw / 2, cy - 20, cx + chw / 2, cy + 20, 6,
                             fill="#ffb3c1", outline="", tags=("rtype",))
                wrong = typos[idx - pos]
                self.create_text(cx, cy, text=wrong if wrong.strip() else "_", font=font,
                                 fill="#c2183f", tags=("rtype",))
                continue
            if idx < pos:
                color = t["good"]
            elif idx == pos and not typos:
                rounded_rect(self, cx - chw / 2 - 2, cy - 22, cx + chw / 2 + 2, cy + 22, 8,
                             fill=t["accent"], outline="", tags=("rtype",))
                color = "#ffffff"
            else:
                color = t["text"]
            if ch != " ":
                self.create_text(cx, cy, text=ch, font=font, fill=color, tags=("rtype",))
        self.create_text(w / 2, y0 + 140, tags=("rtype",), font=f["bodyb"], fill=t["text"],
                         text=f"{self.session.wpm():.0f} words/min     "
                              f"{self.session.accuracy():.0f}% accurate")
        if self.state == "countdown":
            self.create_text(w / 2 + 3, h * 0.84 + 3, text=str(self.count) if self.count else
                             "GO!", font=f["huge"], fill="#ffffff", tags=("rtype",))
            self.create_text(w / 2, h * 0.84, text=str(self.count) if self.count else "GO!",
                             font=f["huge"], fill=t["accent"], tags=("rtype",))

    def countdown(self):
        if self.state != "ready":
            return
        self.state = "countdown"
        self.count = 3
        self.redraw()
        self.later(800, self._count_step)

    def _count_step(self):
        self.count -= 1
        if self.count <= 0:
            self.count = 0
            self.state = "racing"
            self.go_time = time.monotonic()
            self.draw_typing()
            self.later(600, lambda: self.draw_typing())
            self.later(30, self.step)
        else:
            self.draw_typing()
            self.later(800, self._count_step)

    def step(self):
        if self.state != "racing":
            return
        elapsed = time.monotonic() - self.go_time
        for r in self.rivals:
            r["progress"] = min(1.0, elapsed * r["wpm"] * 5 / 60 / len(self.text))
        self.draw_track()
        self.later(40, self.step)

    def finish(self):
        self.state = "over"
        elapsed = time.monotonic() - self.go_time
        my_wpm = (len(self.text) / 5) / (elapsed / 60) if elapsed > 0 else 0
        rivals_ahead = sum(1 for r in self.rivals
                           if len(self.text) / (r["wpm"] * 5 / 60) < elapsed)
        self.finish_place = rivals_ahead + 1
        self.my_wpm = my_wpm
        self.result_info = self.app.store.record_game(
            self.app.user_id, "race", wpm=my_wpm, won=self.finish_place == 1, seconds=elapsed)
        self.redraw()
        if self.finish_place == 1:
            Confetti(self)

    def draw_over(self):
        w, h = self.winfo_width(), self.winfo_height()
        names = {1: "1st place!", 2: "2nd place!", 3: "3rd place!", 4: "4th place"}
        title = "You won the race!" if self.finish_place == 1 else names[self.finish_place]
        lines = [f"{self.my_wpm:.0f} words per minute",
                 f"{self.session.accuracy():.0f}% accurate"]
        self.draw_game_over(w, h, title, lines, lambda: self.app.show("race"))
        art.medal(self, w / 2 + 230, h / 2 - 150, 40, self.finish_place, tags=("over",))

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("games")
            return
        if self.state == "ready" and event.keysym == "space":
            self.countdown()
            return
        if self.state == "racing" and event.keysym == "BackSpace":
            if self.session.backspace():
                self.draw_typing()
            return
        if self.state != "racing" or not event.char or event.state & 0x4:
            return
        if event.char in ("\r", "\t", "\x08", "\x1b"):
            return
        result = self.session.type_char(event.char)
        if result == "wrong" and self.app.user["settings"]["sound"]:
            self.bell()
        if result == "done":
            self.finish()
            return
        self.draw_typing()
        self.draw_track()
