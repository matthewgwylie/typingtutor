"""Lesson results: stars, speed, accuracy, new stickers and confetti."""

import random

from .. import art, rewards
from .. import lessons as L
from .. import storage as S
from ..art import mix
from ..stats import cheer, PASS_ACCURACY
from ..ui import Scene, button, card, stars_row

CONFETTI_COLORS = ["#ff6fa8", "#ffd34d", "#7fd6ff", "#b59cff", "#69db7c", "#ffa94d"]


class Confetti:
    """Falling confetti drawn on a scene, used by several screens."""

    def __init__(self, scene, count=90, shapes=("rect", "heart", "star")):
        self.scene = scene
        self.pieces = []
        w = max(scene.winfo_width(), 400)
        for _ in range(count):
            self.pieces.append([random.uniform(0, w), random.uniform(-500, -10),
                                random.uniform(-1.2, 1.2), random.uniform(2.5, 5.5),
                                random.choice(CONFETTI_COLORS), random.choice(shapes),
                                random.uniform(5, 10)])
        self.frames = 0
        self.step()

    def step(self):
        sc = self.scene
        sc.delete("confetti")
        h = sc.winfo_height()
        alive = False
        for p in self.pieces:
            p[0] += p[2]
            p[1] += p[3]
            if p[1] < h + 20:
                alive = True
            x, y, _, _, color, shape, size = p
            if shape == "heart":
                art.heart(sc, x, y, size, color, tags=("confetti",))
            elif shape == "star":
                art.star(sc, x, y, size, color, tags=("confetti",))
            else:
                sc.create_rectangle(x, y, x + size, y + size * 0.6, fill=color, outline="",
                                    tags=("confetti",))
        self.frames += 1
        if alive and self.frames < 400:
            sc.later(33, self.step)
        else:
            sc.delete("confetti")


class ResultsScene(Scene):
    def __init__(self, app, lesson, wpm, accuracy, seconds, stars, info, tricky):
        super().__init__(app)
        self.lesson, self.wpm, self.acc, self.secs = lesson, wpm, accuracy, seconds
        self.stars, self.info, self.tricky = stars, info, tricky
        self.is_test = bool(info.get("test"))
        if self.is_test:
            self.message = "You tested out!" if info.get("passed") else "Not quite yet!"
        else:
            self.message = cheer(stars)
        self.shown_stars = 0
        self.later(350, self._pop_star)
        if stars > 0:
            self.later(200, lambda: Confetti(self))

    def _pop_star(self):
        if self.shown_stars < self.stars:
            self.shown_stars += 1
            self.redraw()
            self.later(380, self._pop_star)

    def _next(self):
        u = self.app.user
        if self.is_test:
            unit = L.UNIT_BY_ID[self.lesson.unit_id]
            if self.info.get("passed"):
                return S.lesson_after(u, unit.lessons[-1])
            return unit.lessons[0] if S.is_unlocked(u, unit.lessons[0]) else None
        if self.lesson.index < 0 or self.stars == 0:
            return None
        return S.lesson_after(u, self.lesson)

    def draw(self, w, h):
        t, f = self.theme, self.fonts
        cw, chh = min(760, w - 60), min(640, h - 40)
        x0, y0 = (w - cw) / 2, (h - chh) / 2
        card(self, x0, y0, x0 + cw, y0 + chh, t)
        art.oval(self, w / 2, y0, 46, 46, fill=t["card"], outline=t["accent"], width=4)
        art.avatar(self, self.app.user["avatar"], w / 2, y0 + 4, 28)
        self.create_text(w / 2, y0 + 78, text=self.message, font=f["h1"], fill=t["accent"])
        self.create_text(w / 2, y0 + 116, text=self.lesson.title, font=f["body"],
                         fill=t["subtext"])
        stars_row(self, w / 2, y0 + 178, self.shown_stars, size=38, gap=100)

        stats = [("Speed", f"{self.wpm:.0f}", "words/min"),
                 ("Accuracy", f"{self.acc:.0f}%", "keys correct"),
                 ("Time", self._fmt_time(self.secs), "minutes")]
        bw = (cw - 80) / 3
        for i, (label, big, small) in enumerate(stats):
            bx = x0 + 40 + i * bw
            card(self, bx + 8, y0 + 240, bx + bw - 8, y0 + 340, t,
                 fill=mix(t["card"], t["bg_top"], 0.45), width=2)
            self.create_text(bx + bw / 2, y0 + 262, text=label, font=f["smallb"],
                             fill=t["subtext"])
            self.create_text(bx + bw / 2, y0 + 296, text=big, font=f["h1"], fill=t["text"])
            self.create_text(bx + bw / 2, y0 + 325, text=small, font=f["tiny"],
                             fill=t["subtext"])

        y = y0 + 372
        notes = []
        if self.is_test:
            unit = L.UNIT_BY_ID[self.lesson.unit_id]
            if self.info.get("passed"):
                notes.append(f"All {len(unit.lessons)} lessons in {unit.title} are done!")
            else:
                notes.append(f"To test out you need {L.TEST_ACCURACY}% accuracy and "
                             f"{self.lesson.goal_wpm} words/min.")
                notes.append("Practice the lessons, or try the test again.")
        elif self.stars == 0:
            notes.append(f"You need {PASS_ACCURACY}% accuracy to pass. Go slow - you can do it!")
        elif self.info.get("first_completion") and self._next():
            notes.append(f"You unlocked: {self._next().title}!")
        if self.info.get("new_best_wpm") and not self.info.get("first_completion"):
            notes.append("New best speed on this lesson!")
        if self.stars and self.stars < 3 and not self.is_test:
            if self.acc >= 96:
                notes.append(f"Reach {self.lesson.goal_wpm} words/min for 3 stars.")
            elif self.acc >= 90:
                notes.append("Get 96% accuracy and a little more speed for 3 stars.")
            else:
                notes.append("Get 90% accuracy for 2 stars.")
        if self.tricky:
            keys = "  ".join("space" if k == " " else k for k in self.tricky[:5])
            notes.append(f"Tricky keys this time:  {keys}")
        new = self.info.get("new_stickers") or []
        for note in notes[:2 if new else 3]:
            self.create_text(w / 2, y, text=note, font=f["bodyb"], fill=t["text"])
            y += 30

        if new:
            y += 10
            self.create_text(w / 2, y, text="New sticker!" if len(new) == 1 else "New stickers!",
                             font=f["h2"], fill=t["accent"])
            sx = w / 2 - (len(new) - 1) * 60
            for i, sid in enumerate(new[:5]):
                _id, name, kind, _how, _test = rewards.STICKER_BY_ID[sid]
                art.oval(self, sx + i * 120, y + 46, 30, 30, fill="#ffffff", outline=t["accent"],
                         width=3)
                art.draw_thing(self, kind, sx + i * 120, y + 46, 20)
                self.create_text(sx + i * 120, y + 88, text=name, font=f["smallb"],
                                 fill=t["text"])

        by = y0 + chh - 80
        nxt = self._next()
        if nxt:
            label = "Next lesson"
            if self.is_test and not self.info.get("passed"):
                label = "Start the unit"
            button(self, w / 2 - 330, by, 200, 54, "Lessons", self._lessons, t, "plain")
            button(self, w / 2 - 110, by, 200, 54, "Try again", self._again, t, "secondary")
            button(self, w / 2 + 110, by, 220, 54, label, lambda: self._start(nxt), t,
                   icon="heart")
        else:
            button(self, w / 2 - 230, by, 200, 54, "Lessons", self._lessons, t, "plain")
            button(self, w / 2 + 30, by, 200, 54, "Try again", self._again, t, icon="heart")

    @staticmethod
    def _fmt_time(secs):
        m, s = divmod(int(round(secs)), 60)
        return f"{m}:{s:02d}"

    def _again(self):
        if self.is_test:
            self.app.show("typing", lesson=L.unit_test_lesson(L.UNIT_BY_ID[self.lesson.unit_id]))
        else:
            self.app.show("typing", lesson=self.lesson)

    def _start(self, lesson):
        self.app.show("typing", lesson=lesson)

    def _lessons(self):
        if self.lesson.unit_id in L.UNIT_BY_ID:
            nxt = self._next()
            self.app.show("lessons", unit_id=(nxt or self.lesson).unit_id)
        else:
            self.app.show("lessons")

    def on_key(self, event):
        if event.keysym in ("Return", "KP_Enter"):
            nxt = self._next()
            self._start(nxt) if nxt else self._again()
        elif event.keysym == "Escape":
            self._lessons()
