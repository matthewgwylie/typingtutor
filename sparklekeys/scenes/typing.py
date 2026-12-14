"""The main typing lesson screen: text, on-screen keyboard and guiding hands."""

import random

from .. import art
from .. import lessons as L
from .. import keyboard_view as KV
from ..art import mix, rounded_rect
from ..fingers import keys_for_char, fingers_for_char, describe_char, key_for_char
from ..stats import TypingSession, star_rating
from ..ui import Scene, button, card

IGNORED_CHARS = {"", "\r", "\t", "\x08", "\x1b", "\x7f"}


class TypingScene(Scene):
    def __init__(self, app, lesson, text=None):
        super().__init__(app)
        self.lesson = lesson
        self.text = text or L.build_text(lesson, random.Random())
        self.session = TypingSession(
            self.text, backspace_mode=app.user["settings"].get("backspace_mode", False))
        self.wrong_key = None
        self.flash = False
        self.finished = False
        self._flash_after = None
        self.layout = {}
        self.later(300, self._tick)

    # ----- layout --------------------------------------------------------
    def draw(self, w, h):
        t, f = self.theme, self.fonts
        s = self.app.user["settings"]
        button(self, 24, 20, 120, 46, "Stop", self._quit, t, "plain")
        unit_title = L.UNIT_BY_ID[self.lesson.unit_id].title if self.lesson.unit_id in \
            L.UNIT_BY_ID else "Practice"
        self.create_text(w / 2, 34, text=self.lesson.title, font=f["h1"], fill=t["text"])
        self.create_text(w / 2, 66, text=unit_title, font=f["small"], fill=t["subtext"])

        cw = min(w - 80, 1060)
        tx0 = (w - cw) / 2
        show_kb, show_hands = s["show_keyboard"], s["show_hands"]
        text_h = 150 if (show_kb or show_hands) else 220
        self.layout["progress"] = (tx0, 88, tx0 + cw, 100)
        self.layout["text"] = (tx0, 114, tx0 + cw, 114 + text_h)
        hint_y = 114 + text_h + 26
        self.layout["hint"] = (w / 2, hint_y)
        top = hint_y + 30
        rem = h - top - 14
        self.layout["kb"] = None
        self.layout["hands"] = None
        self.layout["hands_on"] = False
        if show_kb and show_hands and s.get("hands_on_keys", True):
            # hands drawn on top of the keyboard, palms underneath it
            ku = KV.keyboard_unit(min(w - 100, 940), rem * 5.6 / (5.6 + 2.7))
            kb_w = 15 * ku
            self.layout["kb"] = ((w - kb_w) / 2, top + ku * 0.3, ku)
            self.layout["hands_on"] = True
            show_hands = False
        elif show_kb:
            kb_h = rem * (0.58 if show_hands else 1.0)
            ku = KV.keyboard_unit(min(w - 100, 940), kb_h)
            kb_w = 15 * ku
            self.layout["kb"] = ((w - kb_w) / 2, top + ku * 0.3, ku)
            top = top + ku * 5.6 + 10
        if show_hands:
            hands_h = min(h - top - 6, 300)
            hands_w = min(w - 100, 940)
            if hands_h > 60:
                self.layout["hands"] = ((w - hands_w) / 2, top, hands_w, hands_h)
        self.draw_stats()
        self.draw_text()
        self.draw_guides()

    # ----- pieces ---------------------------------------------------------
    def draw_stats(self):
        self.delete("stats")
        t, f = self.theme, self.fonts
        w = self.winfo_width()
        ses = self.session
        self.create_text(w - 30, 30, anchor="e", text=f"{ses.wpm():.0f} words/min",
                         font=f["bodyb"], fill=t["text"], tags=("stats",))
        self.create_text(w - 30, 58, anchor="e", text=f"{ses.accuracy():.0f}% accurate",
                         font=f["bodyb"], fill=t["text"], tags=("stats",))
        x0, y0, x1, y1 = self.layout["progress"]
        rounded_rect(self, x0, y0, x1, y1, 6, fill=mix(t["card"], t["bg_bottom"], 0.5),
                     outline="", tags=("stats",))
        px = x0 + (x1 - x0) * ses.progress()
        if px - x0 > 12:
            rounded_rect(self, x0, y0, px, y1, 6, fill=t["accent"], outline="", tags=("stats",))
        art.star(self, max(x0 + 8, px), (y0 + y1) / 2, 11, tags=("stats",))

    def draw_text(self):
        self.delete("txt")
        t, f = self.theme, self.fonts
        x0, y0, x1, y1 = self.layout["text"]
        outline = t["bad"] if self.flash else t["card_outline"]
        card(self, x0, y0, x1, y1, t, outline=outline, width=5 if self.flash else 3,
             tags=("txt",))
        font = f["typing"]
        cw = font.measure("M")
        lines = L.wrap_text(self.text, int((x1 - x0 - 50) / cw))
        pos = self.session.pos
        li = len(lines) - 1
        for i, (s, e) in enumerate(lines):
            if s <= pos < e:
                li = i
                break
        s, e = lines[li]
        lx = x0 + 26
        ly = y0 + 52 if (y1 - y0) < 200 else y0 + 70
        lh = font.metrics("linespace")
        errors = self.session.error_positions
        typos = self.session.typos
        for k, wrong in enumerate(typos):
            cx = lx + (pos + k - s) * cw + cw / 2
            rounded_rect(self, cx - cw / 2, ly - lh / 2, cx + cw / 2, ly + lh / 2, 6,
                         fill="#ffb3c1", outline="", tags=("txt",))
            self.create_text(cx, ly, text=wrong if wrong.strip() else "_", font=font,
                             fill="#c2183f", tags=("txt",))
        for i in range(s, e):
            ch = self.text[i]
            cx = lx + (i - s) * cw + cw / 2
            if typos and pos <= i < pos + len(typos):
                continue
            if typos and i == pos + len(typos):
                self.create_line(cx - cw / 2, ly - lh / 2, cx - cw / 2, ly + lh / 2,
                                 fill=t["bad"], width=3, tags=("txt",))
                color = t["text"]
                shown = ch if ch != " " else "\u00b7"
                if shown.strip():
                    self.create_text(cx, ly, text=shown, font=font, fill=color, tags=("txt",))
                continue
            if i < pos:
                if i in errors:
                    rounded_rect(self, cx - cw / 2, ly - lh / 2, cx + cw / 2, ly + lh / 2, 6,
                                 fill="#ffe0e6", outline="", tags=("txt",))
                    color = t["bad"]
                else:
                    color = t["good"]
                shown = ch
            elif i == pos:
                rounded_rect(self, cx - cw / 2 - 2, ly - lh / 2 - 2, cx + cw / 2 + 2,
                             ly + lh / 2 + 2, 8, fill=t["accent"], outline="", tags=("txt",))
                self.create_line(cx - cw / 2 + 3, ly + lh / 2 + 6, cx + cw / 2 - 3,
                                 ly + lh / 2 + 6, fill=t["accent"], width=4, capstyle="round",
                                 tags=("txt",))
                color = "#ffffff"
                shown = ch
            else:
                color = t["text"]
                shown = ch if ch != " " else "·"
                if ch == " ":
                    color = mix(t["subtext"], t["card"], 0.35)
            if shown.strip():
                self.create_text(cx, ly, text=shown, font=font, fill=color, tags=("txt",))
        if li + 1 < len(lines):
            ns, ne = lines[li + 1]
            self.create_text(lx, ly + lh + 18, text=self.text[ns:ne], anchor="w",
                             font=f["typing_next"], fill=t["subtext"], tags=("txt",))
        self.create_text(x1 - 16, y1 - 14, anchor="e", text=f"line {li + 1} of {len(lines)}",
                         font=f["tiny"], fill=t["subtext"], tags=("txt",))

    def draw_guides(self):
        """Hint text, keyboard and hands - all redrawn on every key press."""
        self.delete("kb")
        t, f = self.theme, self.fonts
        s = self.app.user["settings"]
        ch = self.session.expected
        hx, hy = self.layout["hint"]
        if self.finished:
            hint = "All done! Great job!"
        elif self.session.typos:
            hint = "Oops! Press Backspace to fix the mistake."
        elif self.session.keystrokes == 0:
            hint = "Tip: " + (self.lesson.tip or "Sit up tall and keep your fingers on the home row.")
        else:
            hint = describe_char(ch) if ch is not None else ""
        self.create_text(hx, hy, text=hint, font=f["bodyb"], fill=t["accent"], tags=("kb",))
        if self.session.typos:
            keys, active = ["Backspace"], {"R5"}
        else:
            keys = keys_for_char(ch) if ch and not self.finished else []
            active = fingers_for_char(ch) if ch and not self.finished else set()
        if self.layout["kb"]:
            kx, ky, ku = self.layout["kb"]
            centers = KV.draw_keyboard(self, kx, ky, ku, t, f, highlight=keys,
                                       wrong=self.wrong_key, finger_colors=s["finger_colors"],
                                       tags=("kb",), labels_up=self.layout["hands_on"])
            if self.layout["hands_on"]:
                KV.draw_hands_on_keys(self, centers, ku, ky + 5 * ku + ku * 0.3, t,
                                      target_keys=keys, skin=s["skin"], tags=("kb",))
        if self.layout["hands"]:
            hx0, hy0, hw, hh = self.layout["hands"]
            KV.draw_hands(self, hx0, hy0, hw, hh, t, active=active, skin=s["skin"], tags=("kb",))

    # ----- input ----------------------------------------------------------
    def on_key(self, event):
        if event.keysym == "Escape":
            self._quit()
            return
        if self.finished:
            return
        if event.state & 0x4:  # Control held
            return
        if event.keysym == "BackSpace":
            if self.session.backspace():
                self.flash = False
                self.draw_text()
                self.draw_guides()
            return
        ch = event.char
        if ch in IGNORED_CHARS or len(ch) != 1:
            return
        result = self.session.type_char(ch)
        if result == "wrong":
            key, _shift = key_for_char(ch)
            self.wrong_key = key
            self.flash = True
            if self.app.user["settings"]["sound"]:
                self.bell()
            if self._flash_after:
                self.cancel(self._flash_after)
            self._flash_after = self.later(320, self._clear_flash)
        else:
            self.wrong_key = None
            self.flash = False
        if result == "done":
            self.finished = True
            self.later(700, self._finish)
        if not self.layout:
            return
        self.draw_text()
        self.draw_guides()
        self.draw_stats()

    def _clear_flash(self):
        self._flash_after = None
        self.wrong_key = None
        self.flash = False
        if not self.layout:
            return
        self.draw_text()
        self.draw_guides()

    def _tick(self):
        if not self.finished and self.layout:
            self.draw_stats()
        self.later(400, self._tick)

    def _quit(self):
        if self.lesson.id == "practice":
            self.app.show("lessons")
        else:
            self.app.show("lessons", unit_id=self.lesson.unit_id)

    def _finish(self):
        ses = self.session
        wpm, acc, secs = ses.wpm(), ses.accuracy(), ses.elapsed()
        if L.is_test(self.lesson):
            passed = acc >= L.TEST_ACCURACY and wpm >= self.lesson.goal_wpm
            info = self.app.store.test_out(
                self.app.user_id, self.lesson.unit_id, wpm, acc, secs, len(self.text), passed,
                ses.key_hits, ses.key_misses)
            info["test"] = True
            info["passed"] = passed
            self.app.show("results", lesson=self.lesson, wpm=wpm, accuracy=acc, seconds=secs,
                          stars=2 if passed else 0, info=info, tricky=ses.tricky_keys())
            return
        stars = star_rating(acc, wpm, self.lesson.goal_wpm)
        info = self.app.store.record_lesson(
            self.app.user_id, self.lesson.id, wpm, acc, secs, len(self.text), stars,
            ses.key_hits, ses.key_misses)
        self.app.show("results", lesson=self.lesson, wpm=wpm, accuracy=acc, seconds=secs,
                      stars=stars, info=info, tricky=ses.tricky_keys())
