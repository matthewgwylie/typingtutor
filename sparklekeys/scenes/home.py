"""Home screen for the signed-in player."""

import random

from .. import art, rewards
from .. import lessons as L
from .. import storage as S
from ..art import mix
from ..ui import Scene, button, card, clickable

GREETINGS = ["Ready to make your fingers dance?", "Let's type something sparkly today!",
             "Your keyboard missed you!", "Every key you press makes you stronger!",
             "Let's go on a typing adventure!"]


class HomeScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.greeting = random.choice(GREETINGS)

    def draw(self, w, h):
        t, f, u = self.theme, self.fonts, self.app.user
        # header
        art.oval(self, 74, 70, 48, 48, fill=t["card"], outline=t["accent"], width=4)
        art.avatar(self, u["avatar"], 74, 74, 30)
        self.create_text(138, 52, text=f"Hi, {u['name']}!", anchor="w", font=f["title"],
                         fill=t["text"])
        streak = u["streak"].get("count", 0)
        if streak >= 2 and u["streak"].get("last_day"):
            sub = f"You've practiced {streak} days in a row! Keep it up!"
        else:
            sub = self.greeting
        self.create_text(140, 96, text=sub, anchor="w", font=f["body"], fill=t["subtext"])
        button(self, w - 210, 28, 180, 48, "Switch player", self.app.logout, t, "plain",
               font=f["bodyb"])

        # stats tiles
        margin, gap = 50, 20
        tw = (w - 2 * margin - 3 * gap) / 4
        stats = [
            ("star", str(S.total_stars(u)), "stars earned"),
            ("heart", f"{S.lessons_completed(u)}/{len(S.all_course_lessons())}", "lessons done"),
            ("sparkle", f"{S.best_wpm(u):.0f}", "best words/min"),
            ("gem", f"{len(u['stickers'])}/{len(rewards.STICKERS)}", "stickers"),
        ]
        for i, (icon, big, small) in enumerate(stats):
            x0 = margin + i * (tw + gap)
            card(self, x0, 140, x0 + tw, 236, t)
            art.draw_thing(self, icon, x0 + 48, 188, 24)
            self.create_text(x0 + 88, 172, text=big, anchor="w", font=f["h1"], fill=t["text"])
            self.create_text(x0 + 89, 210, text=small, anchor="w", font=f["small"],
                             fill=t["subtext"])

        # continue card
        nxt = S.next_lesson(u)
        unit = L.UNIT_BY_ID[nxt.unit_id]
        cy0, cy1 = 262, 380
        card(self, margin, cy0, w - margin, cy1, t, fill=mix(t["card"], t["bg_top"], 0.35))
        art.draw_thing(self, unit.icon, margin + 70, (cy0 + cy1) / 2, 34)
        course = S.preferred_course(u)
        all_done = S.lessons_completed(u, course) == len(L.COURSE_LESSONS[course])
        label = "You finished every lesson! Play it again:" if all_done else \
            f"Next up in the {L.COURSE_NAMES[course]}"
        self.create_text(margin + 130, cy0 + 36, text=label, anchor="w", font=f["body"],
                         fill=t["subtext"])
        self.create_text(margin + 130, cy0 + 74, text=f"{unit.title}:  {nxt.title}", anchor="w",
                         font=f["h2"], fill=t["text"])
        button(self, w - margin - 260, cy0 + 32, 230, 58, "Start typing!",
               lambda: self.app.show("typing", lesson=nxt), t, icon="heart")

        # main menu tiles
        tiles = [
            ("Lessons", "rainbow", "Learn every key", lambda: self.app.show("lessons")),
            ("Games", "bubble", "Fun games, races & challenges",
             lambda: self.app.show("games")),
            ("Leaderboards", "trophy", "Who's the fastest?", lambda: self.app.show("leaderboard")),
            ("My Progress", "star", "Speed, stars & stickers", lambda: self.app.show("progress")),
            ("Settings", "flower", "Themes, level & more", lambda: self.app.show("settings")),
        ]
        tw = (w - 2 * margin - 4 * gap) / 5
        ty0 = 410
        ty1 = min(h - 40, ty0 + 260)
        for i, (title, icon, blurb, cmd) in enumerate(tiles):
            x0 = margin + i * (tw + gap)
            tag = "tile_" + title.replace(" ", "")
            card(self, x0, ty0, x0 + tw, ty1, t, tags=(tag,))
            midy = ty0 + (ty1 - ty0) * 0.38
            art.oval(self, x0 + tw / 2, midy, 56, 56, fill=mix(t["bg_top"], t["card"], 0.3),
                     outline="", tags=(tag,))
            art.draw_thing(self, icon, x0 + tw / 2, midy, 36, tags=(tag,))
            self.create_text(x0 + tw / 2, ty1 - 72, text=title, font=f["h2"], fill=t["text"],
                             tags=(tag,))
            self.create_text(x0 + tw / 2, ty1 - 40, text=blurb, font=f["small"],
                             fill=t["subtext"], width=tw - 20, justify="center", tags=(tag,))
            clickable(self, tag, cmd)

    def on_key(self, event):
        if event.keysym in ("Return", "KP_Enter"):
            self.app.show("typing", lesson=S.next_lesson(self.app.user))
