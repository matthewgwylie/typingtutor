"""Challenges for older / experienced typists, each with a leaderboard:
Pro Race, Speed Test and Word Storm."""

import math
import random
import time

from .. import art, rewards
from .. import advanced_content as A
from .. import lessons as L
from .. import storage as S
from ..art import mix, rounded_rect
from ..stats import TypingSession
from ..ui import Scene, button, card, clickable
from .games import RaceScene
from .results import Confetti

RACE_KINDS = [
    ("sprint", "Sprint", "One or two quick sentences. Pure speed!"),
    ("classic", "Classic", "A full passage from a classic book or fact file."),
    ("marathon", "Marathon", "Several passages back to back. Stamina counts!"),
]
BOTS = [("Pixel Bot", "penguin"), ("Comet Bot", "fox"), ("Turbo Bot", "bear"),
        ("Nova Bot", "panda")]


def draw_challenge_result(scene, title, lines, lb, board, replay):
    """Shared end-of-challenge panel with the leaderboard outcome."""
    t, f = scene.theme, scene.fonts
    w, h = scene.winfo_width(), scene.winfo_height()
    cw, ch = min(640, w - 60), 470
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    card(scene, x0, y0, x0 + cw, y0 + ch, t, tags=("over",))
    scene.create_text(w / 2, y0 + 48, text=title, font=f["h1"], fill=t["accent"], tags=("over",))
    y = y0 + 102
    for line in lines:
        scene.create_text(w / 2, y, text=line, font=f["h2"], fill=t["text"], tags=("over",))
        y += 38
    y += 6
    if not lb["qualified"]:
        msg = f"Leaderboard runs need {S.LEADERBOARD_MIN_ACCURACY}% accuracy. Try again!"
    elif lb["personal_best"]:
        msg = f"New personal best!  You're #{lb['rank']} on the leaderboard."
    else:
        msg = f"Your best is still #{lb['rank']} on the leaderboard."
    if lb.get("rank") and lb["rank"] <= 3 and lb["personal_best"]:
        art.medal(scene, x0 + 60, y0 + 60, 34, lb["rank"], tags=("over",))
    scene.create_text(w / 2, y, text=msg, font=f["bodyb"], fill=t["accent2"], width=cw - 60,
                      justify="center", tags=("over",))
    new = lb.get("new_stickers") or []
    if new:
        _id, name, kind, _how, _t = rewards.STICKER_BY_ID[new[0]]
        art.oval(scene, w / 2 - 110, y + 58, 28, 28, fill="#ffffff", outline=t["accent"], width=3,
                 tags=("over",))
        art.draw_thing(scene, kind, w / 2 - 110, y + 58, 19, tags=("over",))
        scene.create_text(w / 2 - 70, y + 58, text=f"New sticker: {name}!", anchor="w",
                          font=f["bodyb"], fill=t["accent"], tags=("over",))
    by = y0 + ch - 76
    button(scene, w / 2 - 290, by, 180, 52, "Games", lambda: scene.app.show("games"), t, "plain",
           tags=("over",))
    button(scene, w / 2 - 90, by, 180, 52, "Leaderboard",
           lambda: scene.app.show("leaderboard", board=board), t, "secondary", tags=("over",))
    button(scene, w / 2 + 110, by, 180, 52, "Play again", replay, t, icon="heart", tags=("over",))


# ---------------------------------------------------------------------------
class ProRaceScene(RaceScene):
    """Race a real passage against ghosts of leaderboard runs (and bots)."""
    title = "Pro Race"

    def __init__(self, app, kind=None):
        Scene.__init__(self, app)
        self.kind = kind
        self.result_info = None
        self.lb = None
        self.finish_place = None
        self.count = 3
        self.go_time = None
        self.state = "pick" if kind is None else "ready"
        if kind:
            self._prepare(kind)

    @property
    def board(self):
        return "race_" + self.kind

    def _prepare(self, kind):
        u = self.app.user
        self.kind = kind
        self.text = L.race_text(kind)
        self.session = TypingSession(self.text, backspace_mode=True)
        entries = self.app.store.leaderboard(self.board)
        rivals = []
        mine = next((e for e in entries if e["uid"] == u["id"]), None)
        if mine:
            rivals.append({"name": "Your ghost", "avatar": u["avatar"], "wpm": mine["wpm"]})
        for e in entries:
            if len(rivals) >= 3:
                break
            if e["uid"] != u["id"]:
                rivals.append({"name": e["name"], "avatar": e["avatar"], "wpm": e["wpm"]})
        base = max(15.0, u["games"].get("pro_best_wpm", 0) or S.recent_wpm(u) or 20.0)
        bots = list(BOTS)
        random.shuffle(bots)
        mults = [0.8, 1.0, 1.2]
        while len(rivals) < 3:
            name, avatar = bots.pop()
            rivals.append({"name": name, "avatar": avatar,
                           "wpm": round(base * mults[len(rivals)], 0)})
        for r in rivals:
            r["progress"] = 0.0
        self.rivals = rivals
        self.state = "ready"

    def draw(self, w, h):
        if self.state != "pick":
            RaceScene.draw(self, w, h)
            return
        t, f = self.theme, self.fonts
        self.header(w, "Pro Race", back_text="Games", back=lambda: self.app.show("games"),
                    subtitle="Race real passages. Mistakes must be fixed with Backspace.")
        cw = min(340, (w - 120) / 3)
        x = w / 2 - (3 * cw + 40) / 2
        for kind, name, blurb in RACE_KINDS:
            entries = self.app.store.leaderboard("race_" + kind)
            mine = next((i for i, e in enumerate(entries) if e["uid"] == self.app.user_id), None)
            tag = "race_" + kind
            y0, y1 = 130, min(h - 40, 520)
            card(self, x, y0, x + cw, y1, t, tags=(tag,))
            self.create_text(x + cw / 2, y0 + 44, text=name, font=f["h1"], fill=t["accent"],
                             tags=(tag,))
            self.create_text(x + cw / 2, y0 + 90, text=blurb, font=f["body"], fill=t["text"],
                             width=cw - 40, justify="center", tags=(tag,))
            self.create_text(x + cw / 2, y0 + 140, text=f"about {L.RACE_LENGTHS[kind]} characters",
                             font=f["small"], fill=t["subtext"], tags=(tag,))
            if entries:
                top = entries[0]
                rec = f"Record: {top['wpm']:.0f} wpm by {top['name']}"
            else:
                rec = "No record yet - set one!"
            self.create_text(x + cw / 2, y0 + 190, text=rec, font=f["bodyb"], fill=t["text"],
                             width=cw - 30, justify="center", tags=(tag,))
            if mine is not None:
                self.create_text(x + cw / 2, y0 + 222,
                                 text=f"Your best: {entries[mine]['wpm']:.0f} wpm (#{mine + 1})",
                                 font=f["small"], fill=t["subtext"], tags=(tag,))
            clickable(self, tag, lambda k=kind: self._choose(k))
            button(self, x + cw / 2 - 80, y1 - 74, 160, 50, "Race!",
                   lambda k=kind: self._choose(k), t, icon="heart")
            x += cw + 20

    def _choose(self, kind):
        self._prepare(kind)
        self.redraw()

    def finish(self):
        self.state = "over"
        elapsed = time.monotonic() - self.go_time
        n = len(self.text)
        my_wpm = (n / 5) / (elapsed / 60) if elapsed > 0 else 0
        ahead = sum(1 for r in self.rivals if n / (r["wpm"] * 5 / 60) < elapsed)
        self.finish_place = ahead + 1
        self.my_wpm = my_wpm
        self.lb = self.app.store.submit_score(self.app.user_id, self.board, wpm=my_wpm,
                                              accuracy=self.session.accuracy(), seconds=elapsed)
        self.redraw()
        if self.finish_place == 1 or self.lb.get("personal_best"):
            Confetti(self, count=60)

    def draw_over(self):
        places = {1: "1st place!", 2: "2nd place", 3: "3rd place", 4: "4th place"}
        draw_challenge_result(
            self, places[self.finish_place],
            [f"{self.my_wpm:.0f} words per minute", f"{self.session.accuracy():.0f}% accurate"],
            self.lb, self.board, lambda: self.app.show("prorace", kind=self.kind))

    def on_key(self, event):
        if self.state == "pick":
            if event.keysym == "Escape":
                self.app.show("games")
            return
        RaceScene.on_key(self, event)


# ---------------------------------------------------------------------------
class SpeedTestScene(Scene):
    """Type as much as you can in 1 or 3 minutes."""
    DURATIONS = {"test1": 60, "test3": 180}

    def __init__(self, app, board=None):
        super().__init__(app)
        self.board = board
        self.state = "pick" if board is None else "ready"
        self.lb = None
        if board:
            self._prepare(board)

    def _prepare(self, board):
        self.board = board
        self.duration = self.DURATIONS[board]
        self.text = L.speed_test_text()
        self.session = TypingSession(self.text, backspace_mode=True)
        self.start = None
        self.state = "ready"

    def remaining(self):
        if self.start is None:
            return self.duration
        return max(0.0, self.duration - (time.monotonic() - self.start))

    def draw(self, w, h):
        t, f = self.theme, self.fonts
        if self.state == "pick":
            self.header(w, "Speed Test", back_text="Games", back=lambda: self.app.show("games"),
                        subtitle="Common words, a ticking clock, and Backspace to fix mistakes.")
            cw = min(380, (w - 100) / 2)
            x = w / 2 - cw - 15
            for board, mins in (("test1", 1), ("test3", 3)):
                entries = self.app.store.leaderboard(board)
                tag = "pick_" + board
                card(self, x, 140, x + cw, 470, t, tags=(tag,))
                self.create_text(x + cw / 2, 200, text=f"{mins} minute{'s' if mins > 1 else ''}",
                                 font=f["title"], fill=t["accent"], tags=(tag,))
                rec = (f"Record: {entries[0]['wpm']:.0f} wpm by {entries[0]['name']}" if entries
                       else "No record yet - set one!")
                self.create_text(x + cw / 2, 270, text=rec, font=f["bodyb"], fill=t["text"],
                                 width=cw - 30, justify="center", tags=(tag,))
                clickable(self, tag, lambda b=board: self._choose(b))
                button(self, x + cw / 2 - 80, 390, 160, 52, "Start",
                       lambda b=board: self._choose(b), t, icon="heart")
                x += cw + 30
            return
        mins = self.duration // 60
        button(self, 24, 20, 120, 46, "Games", lambda: self.app.show("games"), t, "plain")
        self.create_text(w / 2, 40, text=f"{mins}-Minute Speed Test", font=f["h1"],
                         fill=t["text"])
        self.draw_live()
        if self.state == "over":
            self.draw_result()

    def draw_live(self):
        self.delete("live")
        t, f = self.theme, self.fonts
        w, h = self.winfo_width(), self.winfo_height()
        left = self.remaining()
        m, s = divmod(int(math.ceil(left)), 60)
        tag = ("live",)
        self.create_text(w - 40, 40, anchor="e", text=f"{m}:{s:02d}", font=f["title"],
                         fill=t["bad"] if left < 10 and self.start else t["accent"], tags=tag)
        cw = min(w - 80, 1060)
        x0, y0 = (w - cw) / 2, 110
        card(self, x0, y0, x0 + cw, y0 + 250, t, tags=tag)
        font = f["typing"]
        chw = font.measure("M")
        lh = font.metrics("linespace")
        lines = L.wrap_text(self.text, int((cw - 50) / chw))
        pos = self.session.pos
        li = next((i for i, (a, b) in enumerate(lines) if a <= pos < b), len(lines) - 1)
        typos = self.session.typos
        for row in range(3):
            if li + row >= len(lines):
                break
            a, b = lines[li + row]
            ly = y0 + 60 + row * (lh + 26)
            for i in range(a, b):
                ch = self.text[i]
                cx = x0 + 26 + (i - a) * chw + chw / 2
                if typos and pos <= i < pos + len(typos):
                    rounded_rect(self, cx - chw / 2, ly - lh / 2, cx + chw / 2, ly + lh / 2, 6,
                                 fill="#ffb3c1", outline="", tags=tag)
                    wrong = typos[i - pos]
                    self.create_text(cx, ly, text=wrong if wrong.strip() else "_", font=font,
                                     fill="#c2183f", tags=tag)
                    continue
                if i < pos:
                    color = t["bad"] if i in self.session.error_positions else t["good"]
                elif i == pos and not typos:
                    rounded_rect(self, cx - chw / 2 - 2, ly - lh / 2 - 2, cx + chw / 2 + 2,
                                 ly + lh / 2 + 2, 8, fill=t["accent"], outline="", tags=tag)
                    color = "#ffffff"
                else:
                    color = t["text"] if row == 0 else t["subtext"]
                if ch.strip():
                    self.create_text(cx, ly, text=ch, font=font, fill=color, tags=tag)
        elapsed = self.duration - left
        wpm = (pos / 5) / (elapsed / 60) if elapsed > 1 else 0
        hint = ("Start typing to start the clock!" if self.start is None else
                "Oops - press Backspace to fix it." if typos else
                f"{wpm:.0f} words/min     {self.session.accuracy():.0f}% accurate")
        self.create_text(w / 2, y0 + 290, text=hint, font=f["h2"], fill=t["text"], tags=tag)

    def tick(self):
        if self.state != "running":
            return
        if self.remaining() <= 0:
            self.end()
            return
        self.draw_live()
        self.later(200, self.tick)

    def end(self):
        self.state = "over"
        self.wpm = (self.session.pos / 5) / (self.duration / 60)
        self.lb = self.app.store.submit_score(self.app.user_id, self.board, wpm=self.wpm,
                                              accuracy=self.session.accuracy(),
                                              seconds=self.duration)
        self.redraw()
        if self.lb.get("personal_best"):
            Confetti(self, count=60)

    def draw_result(self):
        words = self.session.pos / 5
        draw_challenge_result(
            self, "Time's up!",
            [f"{self.wpm:.0f} words per minute",
             f"{self.session.accuracy():.0f}% accurate   ({words:.0f} words typed)"],
            self.lb, self.board, lambda: self.app.show("speedtest", board=self.board))

    def _choose(self, board):
        self._prepare(board)
        self.redraw()

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("games")
            return
        if self.state not in ("ready", "running") or event.state & 0x4:
            return
        if event.keysym == "BackSpace":
            if self.session.backspace():
                self.draw_live()
            return
        ch = event.char
        if not ch or ch in ("\r", "\t", "\x08", "\x1b") or len(ch) != 1:
            return
        if self.state == "ready":
            self.state = "running"
            self.start = time.monotonic()
            self.later(200, self.tick)
        self.session.type_char(ch)
        if self.session.done:
            self.end()
            return
        self.draw_live()


# ---------------------------------------------------------------------------
class WordStormScene(Scene):
    """Words fall from the sky; type each one before it lands."""
    LIVES = 3

    def __init__(self, app):
        super().__init__(app)
        self.state = "ready"
        self.words = []
        self.target = None
        self.score = 0
        self.cleared = 0
        self.lives = self.LIVES
        self.keystrokes = 0
        self.mistakes = 0
        self.chars = 0
        self.effects = []
        self.lb = None
        self.start_time = None
        self._last = None
        self._spawn = 0.0
        pool = set(A.COMMON_WORDS + A.BIGRAM_WORDS + A.ALTERNATING_WORDS + L.WORDS)
        self.pool = sorted(w for w in pool if w.isalpha() and w.islower() and len(w) >= 2)

    @property
    def level(self):
        return 1 + self.cleared // 8

    def draw(self, w, h):
        t, f = self.theme, self.fonts
        button(self, 24, 20, 120, 46, "Games", lambda: self.app.show("games"), t, "plain")
        self.create_text(w / 2, 40, text="Word Storm", font=f["h1"], fill=t["text"])
        if self.state == "ready":
            cw, ch = 620, 380
            x0, y0 = (w - cw) / 2, (h - ch) / 2
            card(self, x0, y0, x0 + cw, y0 + ch, t)
            art.draw_thing(self, "cloud", w / 2, y0 + 70, 40, "#cfd8ea")
            self.create_text(w / 2, y0 + 170, font=f["body"], fill=t["text"], width=cw - 60,
                             justify="center",
                             text="Words rain down from the clouds. Type a word to zap it - "
                                  "the first letter picks the word.\nLonger words and higher "
                                  f"levels score more. You have {self.LIVES} lives.")
            entries = self.app.store.leaderboard("wordstorm")
            rec = (f"Record: {entries[0]['score']} by {entries[0]['name']}" if entries
                   else "No record yet - set one!")
            self.create_text(w / 2, y0 + 250, text=rec, font=f["bodyb"], fill=t["subtext"])
            button(self, w / 2 - 110, y0 + ch - 84, 220, 56, "Start!", self.start, t,
                   icon="heart")
            return
        self.draw_frame()
        if self.state == "over":
            draw_challenge_result(
                self, "Storm's over!",
                [f"Score: {self.score}   (level {self.level})",
                 f"{self.cleared} words   {self.wpm():.0f} wpm   {self.accuracy():.0f}% accurate"],
                self.lb, "wordstorm", lambda: self.app.show("wordstorm"))

    def wpm(self):
        if not self.start_time:
            return 0.0
        mins = max(1e-6, (time.monotonic() if self.state != "over" else self.end_time)
                   - self.start_time) / 60
        return (self.chars / 5) / mins

    def accuracy(self):
        return 100.0 if not self.keystrokes else 100.0 * (self.keystrokes - self.mistakes) / \
            self.keystrokes

    def start(self):
        self.state = "playing"
        self.start_time = self._last = time.monotonic()
        self.redraw()
        self.later(30, self.step)

    def spawn(self):
        w = self.winfo_width()
        lvl = self.level
        lo, hi = (2, 5) if lvl == 1 else (3, 7) if lvl <= 3 else (4, 11)
        taken = {wd["text"][0] for wd in self.words}
        choices = [x for x in self.pool if lo <= len(x) <= hi and x[0] not in taken] or \
            [x for x in self.pool if lo <= len(x) <= hi]
        text = random.choice(choices)
        width = self.fonts["typing_next"].measure(text) + 30
        self.words.append({"text": text, "typed": 0, "y": 80.0,
                           "x": random.uniform(40 + width / 2, w - 40 - width / 2),
                           "speed": 24 + lvl * 7 + random.uniform(0, 8)})

    def step(self):
        if self.state != "playing":
            return
        now = time.monotonic()
        dt = min(0.1, now - self._last)
        self._last = now
        self._spawn -= dt
        if self._spawn <= 0:
            self.spawn()
            self._spawn = max(0.9, 2.8 - self.level * 0.22)
        ground = self.winfo_height() - 70
        for wd in list(self.words):
            wd["y"] += wd["speed"] * dt
            if wd["y"] >= ground:
                self.words.remove(wd)
                if self.target is wd:
                    self.target = None
                self.lives -= 1
                self.effects.append({"x": wd["x"], "y": ground, "t": 0.0, "color": "#ff5a7a"})
        for e in list(self.effects):
            e["t"] += dt
            if e["t"] > 0.5:
                self.effects.remove(e)
        if self.lives <= 0:
            self.end()
            return
        self.draw_frame()
        self.later(30, self.step)

    def draw_frame(self):
        self.delete("game")
        t, f = self.theme, self.fonts
        w, h = self.winfo_width(), self.winfo_height()
        tag = ("game",)
        ground = h - 70
        rounded_rect(self, 20, ground, w - 20, h - 20, 16, fill=mix(t["card"], t["bg_bottom"], 0.4),
                     outline=t["card_outline"], width=2, tags=tag)
        for i in range(self.LIVES):
            art.heart(self, 50 + i * 36, ground + 25, 13,
                      fill="#ff5f8f" if i < self.lives else "#c9c3cf", tags=tag)
        self.create_text(w / 2, ground + 25, text=f"Score {self.score}     Level {self.level}",
                         font=f["h2"], fill=t["text"], tags=tag)
        self.create_text(w - 40, ground + 25, anchor="e", text=f"{self.wpm():.0f} wpm",
                         font=f["bodyb"], fill=t["subtext"], tags=tag)
        font = f["typing_next"]
        for wd in self.words:
            text = wd["text"]
            tw = font.measure(text) + 24
            x, y = wd["x"], wd["y"]
            art.cloud(self, x, y - 22, 16, fill=mix(t["card"], "#cfd8ea", 0.5), tags=tag)
            is_target = wd is self.target
            rounded_rect(self, x - tw / 2, y - 18, x + tw / 2, y + 18, 18,
                         fill=t["card"], outline=t["accent"] if is_target else t["card_outline"],
                         width=4 if is_target else 2, tags=tag)
            done, rest = text[:wd["typed"]], text[wd["typed"]:]
            dw = font.measure(done)
            left = x - font.measure(text) / 2
            if done:
                self.create_text(left, y, text=done, anchor="w", font=font, fill=t["good"],
                                 tags=tag)
            self.create_text(left + dw, y, text=rest, anchor="w", font=font, fill=t["text"],
                             tags=tag)
        for e in self.effects:
            k = e["t"] / 0.5
            for i in range(6):
                a = i * 1.047
                art.sparkle(self, e["x"] + math.cos(a) * 40 * k, e["y"] + math.sin(a) * 40 * k,
                            10 * (1 - k) + 2, e["color"], tags=tag)

    def end(self):
        self.state = "over"
        self.end_time = time.monotonic()
        self.words = []
        self.lb = self.app.store.submit_score(
            self.app.user_id, "wordstorm", wpm=self.wpm(), accuracy=self.accuracy(),
            score=self.score, seconds=self.end_time - self.start_time)
        self.redraw()
        if self.lb.get("personal_best"):
            Confetti(self, count=60)

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("games")
            return
        if self.state == "ready" and event.keysym in ("space", "Return"):
            self.start()
            return
        if self.state != "playing" or event.state & 0x4:
            return
        ch = event.char
        if not ch or len(ch) != 1 or not ch.isprintable() or ch == " ":
            return
        self.keystrokes += 1
        if self.target is None:
            options = [wd for wd in self.words if wd["text"].startswith(ch)]
            if not options:
                self.mistakes += 1
                return
            self.target = max(options, key=lambda wd: wd["y"])
            self.target["typed"] = 1
        elif self.target["text"][self.target["typed"]] == ch:
            self.target["typed"] += 1
        else:
            self.mistakes += 1
            return
        wd = self.target
        if wd["typed"] >= len(wd["text"]):
            self.words.remove(wd)
            self.target = None
            self.cleared += 1
            self.chars += len(wd["text"]) + 1
            self.score += len(wd["text"]) * self.level * 10
            self.effects.append({"x": wd["x"], "y": wd["y"], "t": 0.0, "color": self.theme["accent"]})
