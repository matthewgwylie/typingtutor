"""Saving and loading player profiles (several players per install)."""

import datetime
import json
import os
import sys
import tempfile
import uuid
from pathlib import Path

from . import lessons as L

FILE_VERSION = 1
MAX_HISTORY = 500

DEFAULT_SETTINGS = {
    "show_hands": True,
    "show_keyboard": True,
    "finger_colors": True,
    "sound": False,
    "unlock_all": False,
    "skin": "#ffd9c2",
    "hands_on_keys": True,     # draw the helper hands right on the keyboard
    "backspace_mode": False,   # mistakes must be erased with Backspace (advanced)
}

# Leaderboards shared by everyone on this computer: id -> (title, sorted by)
BOARDS = {
    "race_sprint": ("Pro Race: Sprint", "wpm"),
    "race_classic": ("Pro Race: Classic", "wpm"),
    "race_marathon": ("Pro Race: Marathon", "wpm"),
    "test1": ("1-Minute Speed Test", "wpm"),
    "test3": ("3-Minute Speed Test", "wpm"),
    "wordstorm": ("Word Storm", "score"),
}
LEADERBOARD_MIN_ACCURACY = 90
LEADERBOARD_SIZE = 50


def default_data_dir():
    env = os.environ.get("SPARKLEKEYS_HOME")
    if env:
        return Path(env)
    if sys.platform.startswith("win"):
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return base / "SparkleKeys"


def new_user(name, avatar="kitty", theme="unicorn", level="beginner"):
    settings = dict(DEFAULT_SETTINGS)
    if level == "advanced":
        settings.update(show_hands=False, backspace_mode=True)
    return {
        "id": uuid.uuid4().hex[:12],
        "name": name,
        "avatar": avatar,
        "theme": theme,
        "created": datetime.date.today().isoformat(),
        "level": level,
        "settings": settings,
        "lessons": {},
        "history": [],
        "key_stats": {},
        "stickers": [],
        "games": {"bubble_best": 0, "bubble_plays": 0, "race_best_wpm": 0.0,
                  "race_wins": 0, "race_plays": 0, "pro_races": 0, "pro_best_wpm": 0.0,
                  "test_best_wpm": 0.0, "storm_best": 0, "best_rank": 0},
        "tested_out": [],
        "total_seconds": 0.0,
        "total_chars": 0,
        "streak": {"last_day": "", "count": 0, "best": 0},
    }


def _upgrade_user(user):
    """Fill in any fields missing from older/partial save files."""
    template = new_user(user.get("name", "Player"))
    for key, value in template.items():
        if key not in user:
            user[key] = value
    for key, value in DEFAULT_SETTINGS.items():
        user["settings"].setdefault(key, value)
    for key, value in template["games"].items():
        user["games"].setdefault(key, value)
    return user


class ProfileStore:
    def __init__(self, data_dir=None):
        self.data_dir = Path(data_dir) if data_dir else default_data_dir()
        self.path = self.data_dir / "profiles.json"
        self.data = {"version": FILE_VERSION, "users": {}, "order": [], "last_user": None,
                     "leaderboards": {}}
        self.load_warning = None
        self.load()

    # ----- file handling -------------------------------------------------
    def load(self):
        if not self.path.exists():
            return
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if not isinstance(data, dict) or "users" not in data:
                raise ValueError("unexpected file format")
        except (OSError, ValueError) as exc:
            # Keep the damaged file so nothing is lost, then start fresh.
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            try:
                self.path.rename(self.path.with_name(f"profiles-damaged-{stamp}.json"))
            except OSError:
                pass
            self.load_warning = f"The save file could not be read ({exc}). A backup was kept."
            return
        data.setdefault("order", list(data["users"].keys()))
        data.setdefault("last_user", None)
        data.setdefault("leaderboards", {})
        for uid in list(data["users"]):
            _upgrade_user(data["users"][uid])
        data["order"] = [u for u in data["order"] if u in data["users"]] + [
            u for u in data["users"] if u not in data["order"]]
        self.data = data

    def save(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.data_dir, prefix=".profiles-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self.data, fh, indent=1)
            if self.path.exists():
                try:
                    os.replace(self.path, self.path.with_suffix(".bak"))
                except OSError:
                    pass
            os.replace(tmp, self.path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise

    # ----- users ---------------------------------------------------------
    def users(self):
        return [self.data["users"][u] for u in self.data["order"]]

    def get(self, uid):
        return self.data["users"].get(uid)

    def add_user(self, name, avatar="kitty", theme="unicorn", level="beginner"):
        user = new_user(name.strip()[:16] or "Player", avatar, theme, level)
        self.data["users"][user["id"]] = user
        self.data["order"].append(user["id"])
        self.save()
        return user

    def delete_user(self, uid):
        self.data["users"].pop(uid, None)
        self.data["order"] = [u for u in self.data["order"] if u != uid]
        self._drop_scores(uid)
        if self.data.get("last_user") == uid:
            self.data["last_user"] = None
        self.save()

    def reset_progress(self, uid):
        old = self.get(uid)
        fresh = new_user(old["name"], old["avatar"], old["theme"], old.get("level", "beginner"))
        fresh["id"] = uid
        fresh["settings"] = old["settings"]
        fresh["created"] = old["created"]
        self.data["users"][uid] = fresh
        self._drop_scores(uid)
        self.save()

    def _drop_scores(self, uid):
        for board, entries in self.data["leaderboards"].items():
            self.data["leaderboards"][board] = [e for e in entries if e["uid"] != uid]

    def set_last_user(self, uid):
        self.data["last_user"] = uid
        self.save()

    # ----- progress ------------------------------------------------------
    def _touch_streak(self, user, today=None):
        today = today or datetime.date.today()
        streak = user["streak"]
        last = streak.get("last_day")
        if last == today.isoformat():
            return
        if last == (today - datetime.timedelta(days=1)).isoformat():
            streak["count"] += 1
        else:
            streak["count"] = 1
        streak["last_day"] = today.isoformat()
        streak["best"] = max(streak.get("best", 0), streak["count"])

    def record_lesson(self, uid, lesson_id, wpm, accuracy, seconds, chars, stars,
                      key_hits=None, key_misses=None, today=None):
        """Store a finished lesson attempt; returns a dict describing what changed."""
        from . import rewards
        user = self.get(uid)
        rec = user["lessons"].setdefault(lesson_id, {
            "stars": 0, "best_wpm": 0.0, "best_acc": 0.0, "attempts": 0, "completed": False})
        info = {
            "first_completion": stars > 0 and not rec["completed"],
            "new_best_wpm": stars > 0 and wpm > rec["best_wpm"],
            "more_stars": stars > rec["stars"],
            "previous_stars": rec["stars"],
        }
        rec["attempts"] += 1
        if stars > 0:
            rec["completed"] = True
            rec["best_wpm"] = round(max(rec["best_wpm"], wpm), 1)
            rec["best_acc"] = round(max(rec["best_acc"], accuracy), 1)
        rec["stars"] = max(rec["stars"], stars)
        user["history"].append({
            "date": datetime.datetime.now().isoformat(timespec="seconds"),
            "lesson": lesson_id, "wpm": round(wpm, 1), "acc": round(accuracy, 1),
            "secs": round(seconds, 1), "chars": chars, "stars": stars,
        })
        del user["history"][:-MAX_HISTORY]
        for ch, n in (key_hits or {}).items():
            user["key_stats"].setdefault(ch, [0, 0])[0] += n
        for ch, n in (key_misses or {}).items():
            user["key_stats"].setdefault(ch, [0, 0])[1] += n
        user["total_seconds"] += seconds
        user["total_chars"] += chars
        self._touch_streak(user, today)
        info["new_stickers"] = rewards.award(user)
        self.save()
        return info

    def record_game(self, uid, game, score=0, wpm=0.0, won=False, seconds=0.0):
        from . import rewards
        user = self.get(uid)
        g = user["games"]
        info = {"new_best": False}
        if game == "bubble":
            g["bubble_plays"] += 1
            if score > g["bubble_best"]:
                g["bubble_best"] = score
                info["new_best"] = True
        elif game == "race":
            g["race_plays"] += 1
            if won:
                g["race_wins"] += 1
            if wpm > g["race_best_wpm"]:
                g["race_best_wpm"] = round(wpm, 1)
                info["new_best"] = True
        user["total_seconds"] += seconds
        self._touch_streak(user)
        info["new_stickers"] = rewards.award(user)
        self.save()
        return info

    def test_out(self, uid, unit_id, wpm, accuracy, seconds, chars, passed,
                 key_hits=None, key_misses=None):
        """Record a unit test-out attempt; passing completes every lesson in the unit."""
        from . import rewards
        user = self.get(uid)
        user["history"].append({
            "date": datetime.datetime.now().isoformat(timespec="seconds"),
            "lesson": "test-" + unit_id, "wpm": round(wpm, 1), "acc": round(accuracy, 1),
            "secs": round(seconds, 1), "chars": chars, "stars": 2 if passed else 0,
        })
        del user["history"][:-MAX_HISTORY]
        for ch, n in (key_hits or {}).items():
            user["key_stats"].setdefault(ch, [0, 0])[0] += n
        for ch, n in (key_misses or {}).items():
            user["key_stats"].setdefault(ch, [0, 0])[1] += n
        user["total_seconds"] += seconds
        user["total_chars"] += chars
        if passed:
            if unit_id not in user["tested_out"]:
                user["tested_out"].append(unit_id)
            for lesson in L.UNIT_BY_ID[unit_id].lessons:
                rec = user["lessons"].setdefault(lesson.id, {
                    "stars": 0, "best_wpm": 0.0, "best_acc": 0.0, "attempts": 0,
                    "completed": False})
                rec["completed"] = True
                rec["stars"] = max(rec["stars"], 2)
                rec["best_wpm"] = round(max(rec["best_wpm"], wpm), 1)
                rec["best_acc"] = round(max(rec["best_acc"], accuracy), 1)
        self._touch_streak(user)
        info = {"new_stickers": rewards.award(user)}
        self.save()
        return info

    # ----- leaderboards ----------------------------------------------------
    def leaderboard(self, board):
        """Entries best-first, each with the player's current name and avatar."""
        out = []
        for e in self.data["leaderboards"].get(board, []):
            u = self.get(e["uid"])
            if u:
                out.append(dict(e, name=u["name"], avatar=u["avatar"]))
        return out

    def submit_score(self, uid, board, wpm=0.0, accuracy=100.0, score=0, seconds=0.0):
        """Add a result to a leaderboard (one best entry per player).

        Returns {"qualified", "rank" (1-based or None), "personal_best", "previous"}.
        """
        from . import rewards
        user = self.get(uid)
        key = BOARDS[board][1]
        info = {"qualified": accuracy >= LEADERBOARD_MIN_ACCURACY and (wpm > 0 or score > 0),
                "rank": None, "personal_best": False, "previous": None}
        entries = self.data["leaderboards"].setdefault(board, [])
        mine = next((e for e in entries if e["uid"] == uid), None)
        if mine:
            info["previous"] = mine
        entry = {"uid": uid, "wpm": round(wpm, 1), "acc": round(accuracy, 1), "score": int(score),
                 "date": datetime.date.today().isoformat()}

        def sort_key(e):
            return (e[key], e["acc"]) if key == "wpm" else (e["score"], e["wpm"])

        if info["qualified"] and (mine is None or sort_key(entry) > sort_key(mine)):
            info["personal_best"] = True
            entries[:] = [e for e in entries if e["uid"] != uid] + [entry]
            entries.sort(key=sort_key, reverse=True)
            del entries[LEADERBOARD_SIZE:]
        for i, e in enumerate(entries):
            if e["uid"] == uid:
                info["rank"] = i + 1
        g = user["games"]
        if info["rank"] and (not g["best_rank"] or info["rank"] < g["best_rank"]):
            g["best_rank"] = info["rank"]
        if board.startswith("race_"):
            g["pro_races"] += 1
            if info["qualified"]:
                g["pro_best_wpm"] = round(max(g["pro_best_wpm"], wpm), 1)
        elif board.startswith("test"):
            if info["qualified"]:
                g["test_best_wpm"] = round(max(g["test_best_wpm"], wpm), 1)
        elif board == "wordstorm":
            g["storm_best"] = max(g["storm_best"], int(score))
        user["total_seconds"] += seconds
        self._touch_streak(user)
        info["new_stickers"] = rewards.award(user)
        self.save()
        return info

    def update_settings(self, uid, **changes):
        user = self.get(uid)
        for key, value in changes.items():
            if key in ("name", "avatar", "theme", "level"):
                user[key] = value
            else:
                user["settings"][key] = value
        self.save()


# ----- helpers that read a user record -----------------------------------
def lesson_record(user, lesson_id):
    return user["lessons"].get(lesson_id, {"stars": 0, "completed": False,
                                            "best_wpm": 0.0, "best_acc": 0.0, "attempts": 0})


def course_available(user, course):
    """The advanced course opens for advanced players, or once every letter is learned."""
    if course == "beginner":
        return True
    return (user.get("level") == "advanced" or user["settings"].get("unlock_all")
            or unit_completed(user, "bottom"))


def is_unlocked(user, lesson):
    if not course_available(user, lesson.course):
        return False
    if user["settings"].get("unlock_all") or lesson.index <= 0:
        return True
    prev = L.COURSE_LESSONS[lesson.course][lesson.index - 1]
    return lesson_record(user, prev.id)["completed"]


def preferred_course(user):
    if user.get("level") == "advanced":
        return "advanced"
    if all(lesson_record(user, l.id)["completed"] for l in L.ALL_LESSONS):
        return "advanced"
    return "beginner"


def next_lesson(user, course=None):
    """First lesson not yet completed in a course (or its last lesson if all done)."""
    lessons = L.COURSE_LESSONS[course or preferred_course(user)]
    for lesson in lessons:
        if not lesson_record(user, lesson.id)["completed"]:
            return lesson
    return lessons[-1]


def lesson_after(user, lesson):
    """The unlocked lesson following this one in its course, if any."""
    lessons = L.COURSE_LESSONS.get(lesson.course, [])
    if 0 <= lesson.index < len(lessons) - 1:
        nxt = lessons[lesson.index + 1]
        if is_unlocked(user, nxt):
            return nxt
    return None


def all_course_lessons():
    return L.ALL_LESSONS + L.ADV_LESSONS


def total_stars(user):
    return sum(user["lessons"].get(l.id, {}).get("stars", 0) for l in all_course_lessons())


def lessons_completed(user, course=None):
    lessons = L.COURSE_LESSONS[course] if course else all_course_lessons()
    return sum(1 for l in lessons if lesson_record(user, l.id)["completed"])


def best_wpm(user):
    vals = [h["wpm"] for h in user["history"] if h.get("stars", 1) > 0]
    return max(vals) if vals else 0.0


def recent_wpm(user, n=5):
    vals = [h["wpm"] for h in user["history"][-n:] if h["wpm"] > 0]
    return sum(vals) / len(vals) if vals else 0.0


def learned_letters(user):
    """Letters from every unlocked lesson (at least the home row)."""
    if user.get("level") == "advanced" or unit_completed(user, "bottom"):
        return L.ALL_LETTERS
    letters = set("asdfjkl")
    for lesson in L.ALL_LESSONS:
        if lesson_record(user, lesson.id)["completed"] or lesson.index == 0:
            letters |= {c for c in lesson.new_keys if c.isalpha()}
    nxt = next_lesson(user, "beginner")
    letters |= {c for c in nxt.new_keys if c.isalpha()}
    return "".join(sorted(letters))


def weak_keys(user, limit=5, min_tries=8):
    scored = []
    for ch, (hits, misses) in user["key_stats"].items():
        tries = hits + misses
        if tries >= min_tries and misses and ch.strip():
            scored.append((misses / tries, ch))
    scored.sort(reverse=True)
    return [ch for rate, ch in scored[:limit] if rate >= 0.04]


def unit_completed(user, unit_id):
    unit = L.UNIT_BY_ID[unit_id]
    return all(lesson_record(user, l.id)["completed"] for l in unit.lessons)
