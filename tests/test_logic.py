import random
import string
import tempfile
import unittest
import datetime

from sparklekeys import lessons as L
from sparklekeys import fingers as F
from sparklekeys import storage as S
from sparklekeys import rewards
from sparklekeys.stats import TypingSession, star_rating


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class FingerTests(unittest.TestCase):
    def test_every_printable_char_has_a_key_and_finger(self):
        for ch in string.ascii_letters + string.digits + string.punctuation + " ":
            keys = F.keys_for_char(ch)
            self.assertTrue(keys, ch)
            self.assertTrue(F.fingers_for_char(ch), ch)

    def test_capitals_use_opposite_shift(self):
        self.assertEqual(F.keys_for_char("A"), ["a", "RShift"])
        self.assertEqual(F.keys_for_char("J"), ["j", "LShift"])
        self.assertEqual(F.keys_for_char("?"), ["/", "LShift"])

    def test_home_row_fingers(self):
        self.assertEqual(F.fingers_for_char("f"), {"L2"})
        self.assertEqual(F.fingers_for_char(";"), {"R5"})
        self.assertEqual(F.fingers_for_char(" "), {"L1", "R1"})


class LessonTests(unittest.TestCase):
    def test_lessons_are_typeable_and_use_learned_keys(self):
        for lesson in L.ALL_LESSONS:
            for seed in range(10):
                text = L.build_text(lesson, random.Random(seed))
                self.assertTrue(text, lesson.id)
                self.assertTrue(all(F.is_typeable(c) for c in text), lesson.id)
                if lesson.kind == "keys":
                    self.assertLessEqual(set(text) - {" "}, set(lesson.allowed), lesson.id)

    def test_unique_ids(self):
        ids = [l.id for l in L.ALL_LESSONS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_wrap_covers_text(self):
        text = L.build_text(L.LESSON_BY_ID["story1"])
        lines = L.wrap_text(text, 30)
        self.assertEqual("".join(text[s:e] for s, e in lines), text)
        self.assertTrue(all(e - s <= 30 for s, e in lines))

    def test_practice_lesson(self):
        lesson = L.practice_lesson("eq", "asdfeq")
        text = L.build_text(lesson, random.Random(1))
        self.assertLessEqual(set(text) - {" "}, set("asdfeq"))


class SessionTests(unittest.TestCase):
    def test_typing_flow(self):
        clock = FakeClock()
        s = TypingSession("ab cd", clock=clock)
        for ch in "ab":
            self.assertIn(s.type_char(ch), ("correct",))
            clock.t += 1
        self.assertEqual(s.type_char("x"), "wrong")
        self.assertEqual(s.pos, 2)
        for ch in " cd":
            clock.t += 1
            r = s.type_char(ch)
        self.assertEqual(r, "done")
        self.assertEqual(s.mistakes, 1)
        self.assertAlmostEqual(s.accuracy(), 100 * 5 / 6)
        self.assertEqual(s.key_misses, {" ": 1})

    def test_long_pauses_are_capped(self):
        clock = FakeClock()
        s = TypingSession("abc", clock=clock)
        s.type_char("a")
        clock.t += 100  # went for a snack
        s.type_char("b")
        clock.t += 1
        s.type_char("c")
        self.assertLess(s.elapsed(), 6)

    def test_stars(self):
        self.assertEqual(star_rating(70, 30, 8), 0)
        self.assertEqual(star_rating(85, 30, 8), 1)
        self.assertEqual(star_rating(92, 30, 8), 2)
        self.assertEqual(star_rating(97, 5, 8), 2)
        self.assertEqual(star_rating(97, 9, 8), 3)


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def test_multiple_users_persist(self):
        store = S.ProfileStore(self.dir)
        a = store.add_user("Ava", "kitty", "unicorn")
        b = store.add_user("Mia", "bunny", "space")
        info = store.record_lesson(a["id"], "home1", 9, 95, 60, 150, 2, {"f": 10}, {"j": 2})
        self.assertTrue(info["first_completion"])
        self.assertIn("first", info["new_stickers"])
        reloaded = S.ProfileStore(self.dir)
        self.assertEqual([u["name"] for u in reloaded.users()], ["Ava", "Mia"])
        ua = reloaded.get(a["id"])
        self.assertEqual(ua["lessons"]["home1"]["stars"], 2)
        self.assertEqual(ua["key_stats"]["j"], [0, 2])
        self.assertTrue(S.is_unlocked(ua, L.LESSON_BY_ID["home2"]))
        self.assertFalse(S.is_unlocked(reloaded.get(b["id"]), L.LESSON_BY_ID["home2"]))
        reloaded.delete_user(b["id"])
        self.assertEqual(len(S.ProfileStore(self.dir).users()), 1)

    def test_failed_attempt_does_not_unlock(self):
        store = S.ProfileStore(self.dir)
        u = store.add_user("Zoe")
        store.record_lesson(u["id"], "home1", 9, 60, 60, 150, 0)
        self.assertFalse(S.is_unlocked(store.get(u["id"]), L.LESSON_BY_ID["home2"]))

    def test_damaged_file_is_kept_and_reset(self):
        store = S.ProfileStore(self.dir)
        store.add_user("Ava")
        store.path.write_text("{not json")
        fresh = S.ProfileStore(self.dir)
        self.assertEqual(fresh.users(), [])
        self.assertIsNotNone(fresh.load_warning)

    def test_streak(self):
        store = S.ProfileStore(self.dir)
        u = store.add_user("Ava")
        day = datetime.date(2026, 1, 1)
        for i in range(3):
            store.record_lesson(u["id"], "home1", 9, 95, 60, 150, 2,
                                today=day + datetime.timedelta(days=i))
        self.assertEqual(store.get(u["id"])["streak"]["count"], 3)
        self.assertIn("streak3", store.get(u["id"])["stickers"])

    def test_sticker_ids_unique(self):
        ids = [s[0] for s in rewards.STICKERS]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
