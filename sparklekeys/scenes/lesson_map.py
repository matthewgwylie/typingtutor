"""Lesson picker: course tabs, units on the left, lessons on the right."""

import math

from .. import art
from .. import lessons as L
from .. import storage as S
from ..art import mix, shade, rounded_rect
from ..ui import Scene, button, card, clickable, stars_row


class LessonMapScene(Scene):
    def __init__(self, app, unit_id=None, course=None):
        super().__init__(app)
        u = app.user
        if unit_id and unit_id in L.UNIT_BY_ID:
            course = L.UNIT_BY_ID[unit_id].lessons[0].course
        self.course = course or S.preferred_course(u)
        self.unit_id = unit_id or S.next_lesson(u, self.course).unit_id

    def draw(self, w, h):
        t, f, u = self.theme, self.fonts, self.app.user
        self.header(w, "Lessons", back=lambda: self.app.show("home"))
        weak = S.weak_keys(u)
        if weak:
            keys = " ".join(k.upper() if k.isalpha() else k for k in weak)
            button(self, w - 300, 20, 270, 46, f"Tricky keys: {keys}", self._practice, t,
                   "secondary", font=f["bodyb"])

        lx0, lx1 = 30, 362
        # course tabs
        tw = (lx1 - lx0 - 10) / 2
        for i, course in enumerate(("beginner", "advanced")):
            label = "Beginner" if course == "beginner" else "Advanced"
            style = "primary" if course == self.course else "plain"
            bx = lx0 + i * (tw + 10)
            button(self, bx, 88, tw, 44, label,
                   lambda c=course: self._set_course(c), t, style, font=f["bodyb"])
            if not S.course_available(u, course):
                art.padlock(self, bx + tw - 22, 110, 14)

        units = L.COURSES[self.course]
        top = 150
        uh = min(76, (h - top - 30) / len(units) - 8)
        available = S.course_available(u, self.course)
        for i, unit in enumerate(units):
            y0 = top + i * (uh + 8)
            unlocked = S.is_unlocked(u, unit.lessons[0])
            sel = unit.id == self.unit_id
            tag = "unit_" + unit.id
            fill = t["accent"] if sel else (t["card"] if unlocked else mix(t["card"], "#bbbbbb", 0.3))
            rounded_rect(self, lx0 + 3, y0 + 4, lx1 + 3, y0 + uh + 4, 18, outline="",
                         fill=mix(t["bg_bottom"], "#000000", 0.12), tags=(tag,))
            rounded_rect(self, lx0, y0, lx1, y0 + uh, 18, fill=fill, outline=t["card_outline"],
                         width=2, tags=(tag,))
            art.draw_thing(self, unit.icon, lx0 + 36, y0 + uh / 2, uh * 0.26, tags=(tag,))
            fg = "#ffffff" if sel else t["text"]
            self.create_text(lx0 + 70, y0 + uh / 2 - 10, text=unit.title, anchor="w",
                             font=f["bodyb"], fill=fg, tags=(tag,))
            done = sum(1 for l in unit.lessons if S.lesson_record(u, l.id)["completed"])
            stars = sum(S.lesson_record(u, l.id)["stars"] for l in unit.lessons)
            info = f"{done}/{len(unit.lessons)} done   {stars} stars" if unlocked else "Locked"
            if unit.id in u.get("tested_out", []):
                info += "   tested out"
            self.create_text(lx0 + 70, y0 + uh / 2 + 13, text=info, anchor="w",
                             font=f["small"], fill=fg if sel else t["subtext"], tags=(tag,))
            if not unlocked:
                art.padlock(self, lx1 - 26, y0 + uh / 2, 18, tags=(tag,))
            clickable(self, tag, lambda uid=unit.id: self._select(uid))

        # lessons in the selected unit
        unit = L.UNIT_BY_ID[self.unit_id]
        px0, px1, py0, py1 = lx1 + 30, w - 30, 88, h - 30
        card(self, px0, py0, px1, py1, t)
        self.create_text(px0 + 30, py0 + 34, text=unit.title, anchor="w", font=f["h1"],
                         fill=t["accent"])
        self.create_text(px0 + 30, py0 + 70, text=unit.blurb, anchor="w", font=f["body"],
                         fill=t["subtext"])
        if not available:
            self._draw_course_locked(px0, py0, px1, py1)
            return
        if not S.unit_completed(u, unit.id):
            button(self, px1 - 200, py0 + 22, 176, 46, "Test out", self._test_out, t,
                   "secondary", font=f["bodyb"], icon="star")
        n = len(unit.lessons)
        cols = 3 if n <= 6 else 4
        rows = math.ceil(n / cols)
        gap = 18
        gx0, gy0 = px0 + 24, py0 + 100
        tw = (px1 - px0 - 48 - (cols - 1) * gap) / cols
        th = min(170, (py1 - gy0 - 20 - (rows - 1) * gap) / rows)
        for i, lesson in enumerate(unit.lessons):
            r, c = divmod(i, cols)
            x0 = gx0 + c * (tw + gap)
            y0 = gy0 + r * (th + gap)
            self._lesson_tile(lesson, x0, y0, tw, th)

    def _draw_course_locked(self, x0, y0, x1, y1):
        t, f = self.theme, self.fonts
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        art.padlock(self, cx, cy - 60, 50)
        self.create_text(cx, cy + 20, text="The Advanced Course is for confident typists.",
                         font=f["h2"], fill=t["text"])
        self.create_text(cx, cy + 64, font=f["body"], fill=t["subtext"], width=x1 - x0 - 80,
                         justify="center",
                         text="It opens when you finish Bottom Row Butterflies (or test out of "
                              "it), or when a grown-up sets your level to Advanced in Settings.")

    def _lesson_tile(self, lesson, x, y, w, h):
        t, f, u = self.theme, self.fonts, self.app.user
        rec = S.lesson_record(u, lesson.id)
        unlocked = S.is_unlocked(u, lesson)
        is_next = S.next_lesson(u, lesson.course).id == lesson.id and not rec["completed"]
        tag = "lesson_" + lesson.id
        base = mix(t["bg_top"], t["card"], 0.55) if unlocked else mix(t["card"], "#c9c3cf", 0.45)
        rounded_rect(self, x + 2, y + 4, x + w + 2, y + h + 4, 18, outline="",
                     fill=shade(base, -0.12), tags=(tag,))
        rounded_rect(self, x, y, x + w, y + h, 18, fill=base,
                     outline=t["accent"] if is_next else shade(base, -0.15),
                     width=4 if is_next else 2, tags=(tag,))
        num = lesson.index + 1
        art.oval(self, x + 30, y + 30, 18, 18, fill=t["accent"] if unlocked else "#b5aebb",
                 outline="", tags=(tag,))
        self.create_text(x + 30, y + 30, text=str(num), font=f["smallb"], fill="#ffffff",
                         tags=(tag,))
        self.create_text(x + w / 2, y + h * 0.48, text=lesson.title, font=f["bodyb"],
                         fill=t["text"] if unlocked else shade(t["subtext"], 0.2), width=w - 20,
                         justify="center", tags=(tag,))
        if unlocked:
            stars_row(self, x + w / 2, y + h - 28, rec["stars"], size=11, tags=(tag,))
            if rec["completed"]:
                self.create_text(x + w - 12, y + 22, anchor="e",
                                 text=f"{rec['best_wpm']:.0f} wpm", font=f["small"],
                                 fill=t["subtext"], tags=(tag,))
            elif is_next:
                self.create_text(x + w - 14, y + 22, anchor="e", text="Next!",
                                 font=f["smallb"], fill=t["accent"], tags=(tag,))
            clickable(self, tag, lambda l=lesson: self.app.show("typing", lesson=l))
        else:
            art.padlock(self, x + w / 2, y + h - 30, 20, tags=(tag,))

    def _set_course(self, course):
        self.course = course
        self.unit_id = S.next_lesson(self.app.user, course).unit_id
        self.redraw()

    def _select(self, unit_id):
        self.unit_id = unit_id
        self.redraw()

    def _test_out(self):
        self.app.show("typing", lesson=L.unit_test_lesson(L.UNIT_BY_ID[self.unit_id]))

    def _practice(self):
        u = self.app.user
        lesson = L.practice_lesson(S.weak_keys(u), S.learned_letters(u))
        self.app.show("typing", lesson=lesson)

    def on_key(self, event):
        if event.keysym == "Escape":
            self.app.show("home")
