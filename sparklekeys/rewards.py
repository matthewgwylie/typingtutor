"""Stickers earned for milestones. Each sticker has an art 'kind' drawn by art.py."""

from . import storage as S
from . import lessons as L


def _three_star_count(u):
    return sum(1 for l in L.ALL_LESSONS if S.lesson_record(u, l.id)["stars"] >= 3)


def _perfect(u):
    return any(h["acc"] >= 100 and h["chars"] >= 20 for h in u["history"])


def _stories_done(u):
    return sum(1 for l in L.UNIT_BY_ID["stories"].lessons if S.lesson_record(u, l.id)["completed"])


# (id, name, art kind, how to earn, test)
STICKERS = [
    ("first", "First Steps", "heart", "Finish your first lesson",
     lambda u: S.lessons_completed(u) >= 1),
    ("superstar", "Superstar", "star", "Get 3 stars on a lesson",
     lambda u: _three_star_count(u) >= 1),
    ("home_row", "Home Row Hero", "gem", "Finish Home Row Hearts",
     lambda u: S.unit_completed(u, "home")),
    ("five", "Butterfly Kisses", "butterfly", "Finish 5 lessons",
     lambda u: S.lessons_completed(u) >= 5),
    ("perfect", "Perfect Pearl", "pearl", "Type a lesson with 100% accuracy",
     _perfect),
    ("wpm10", "Speedy Bunny", "bunny", "Type 10 words per minute",
     lambda u: S.best_wpm(u) >= 10),
    ("top_row", "Rainbow Reacher", "rainbow", "Finish Top Row Rainbows",
     lambda u: S.unit_completed(u, "top")),
    ("bubble25", "Bubble Champ", "bubble", "Pop 25 bubbles in Bubble Pop",
     lambda u: u["games"]["bubble_best"] >= 25),
    ("race_win", "Race Winner", "trophy", "Win a Rainbow Race",
     lambda u: u["games"]["race_wins"] >= 1),
    ("wpm15", "Zoom Kitty", "kitty", "Type 15 words per minute",
     lambda u: S.best_wpm(u) >= 15),
    ("bottom_row", "Flower Power", "flower", "Finish Bottom Row Butterflies",
     lambda u: S.unit_completed(u, "bottom")),
    ("ten", "Cupcake Party", "cupcake", "Finish 10 lessons",
     lambda u: S.lessons_completed(u) >= 10),
    ("streak3", "Ice Cream Streak", "icecream", "Practice 3 days in a row",
     lambda u: u["streak"].get("best", 0) >= 3),
    ("practice30", "Practice Crown", "crown", "Practice for 30 minutes in all",
     lambda u: u["total_seconds"] >= 30 * 60),
    ("wpm20", "Unicorn Dash", "unicorn", "Type 20 words per minute",
     lambda u: S.best_wpm(u) >= 20),
    ("numbers", "Number Balloon", "balloon", "Finish Number Fun",
     lambda u: S.unit_completed(u, "numbers")),
    ("stories5", "Story Moon", "moon", "Finish 5 stories",
     lambda u: _stories_done(u) >= 5),
    ("stars20", "Galaxy Star", "sparkle", "Get 3 stars on 20 lessons",
     lambda u: _three_star_count(u) >= 20),
    ("wpm25", "Lightning Fox", "fox", "Type 25 words per minute",
     lambda u: S.best_wpm(u) >= 25),
    ("graduate", "Typing Graduate", "panda", "Finish every lesson",
     lambda u: S.lessons_completed(u) >= len(L.ALL_LESSONS)),
]
STICKER_BY_ID = {s[0]: s for s in STICKERS}


def award(user):
    """Give any newly earned stickers; returns the list of new sticker ids."""
    new = []
    for sid, _name, _kind, _how, test in STICKERS:
        if sid not in user["stickers"] and test(user):
            user["stickers"].append(sid)
            new.append(sid)
    return new
