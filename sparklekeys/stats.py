"""Typing session bookkeeping: speed, accuracy, stars."""

import time

PASS_ACCURACY = 80  # below this a lesson is not passed
IDLE_CAP = 4.0  # seconds; longer pauses (a break, a sneeze) don't count against speed


class TypingSession:
    """Tracks progress through a piece of text.

    Classic mode (default): the learner must press the correct key to move on,
    like the classic tutors; wrong keys are counted as mistakes.

    Backspace mode (for experienced typists, like real typing tests): wrong
    keys are typed into the text and must be erased with Backspace before
    continuing.
    """

    MAX_TYPOS = 12

    def __init__(self, text, clock=time.monotonic, backspace_mode=False):
        self.text = text
        self.backspace_mode = backspace_mode
        self.typos = []  # wrong characters waiting to be erased (backspace mode)
        self.pos = 0
        self.keystrokes = 0
        self.mistakes = 0
        self.error_positions = set()
        self.key_hits = {}
        self.key_misses = {}
        self._clock = clock
        self.start_time = None
        self.end_time = None
        self._last_time = None
        self._active = 0.0

    @property
    def done(self):
        return self.pos >= len(self.text)

    @property
    def expected(self):
        return None if self.done else self.text[self.pos]

    def type_char(self, ch):
        """Returns 'correct', 'wrong', 'done' (finished) or 'ignored'."""
        if self.done:
            return "ignored"
        now = self._clock()
        if self.start_time is None:
            self.start_time = now
        else:
            self._active += min(now - self._last_time, IDLE_CAP)
        self._last_time = now
        self.keystrokes += 1
        expected = self.text[self.pos]
        if self.typos:
            # must fix earlier mistakes first
            self.mistakes += 1
            if len(self.typos) < self.MAX_TYPOS:
                self.typos.append(ch)
            return "wrong"
        if ch == expected:
            self.key_hits[expected] = self.key_hits.get(expected, 0) + 1
            self.pos += 1
            if self.done:
                self.end_time = now
                return "done"
            return "correct"
        self.mistakes += 1
        self.error_positions.add(self.pos)
        self.key_misses[expected] = self.key_misses.get(expected, 0) + 1
        if self.backspace_mode:
            self.typos.append(ch)
        return "wrong"

    def backspace(self):
        """Erase one wrong character (backspace mode). Returns True if one was erased."""
        if self.typos:
            self.typos.pop()
            return True
        return False

    def correct_chars(self):
        return self.pos

    def elapsed(self):
        """Active typing time in seconds (long pauses are capped)."""
        if self.start_time is None:
            return 0.0
        if self.end_time is not None:
            return self._active
        return self._active + min(max(0.0, self._clock() - self._last_time), IDLE_CAP)

    def wpm(self):
        secs = self.elapsed()
        if secs < 1:
            return 0.0
        return (self.pos / 5.0) / (secs / 60.0)

    def accuracy(self):
        if self.keystrokes == 0:
            return 100.0
        return 100.0 * (self.keystrokes - self.mistakes) / self.keystrokes

    def progress(self):
        return self.pos / len(self.text) if self.text else 1.0

    def tricky_keys(self, limit=5):
        items = sorted(self.key_misses.items(), key=lambda kv: -kv[1])
        return [k for k, _ in items[:limit]]


def star_rating(accuracy, wpm, goal_wpm):
    """0 stars = try again, 1 = passed, 2 = great accuracy, 3 = accurate AND fast."""
    if accuracy < PASS_ACCURACY:
        return 0
    if accuracy >= 96 and wpm >= goal_wpm:
        return 3
    if accuracy >= 90:
        return 2
    return 1


def cheer(stars):
    import random
    msgs = {
        0: ["Good try! Practice makes perfect!", "Almost there - let's try again!",
            "Slow and steady wins the race!"],
        1: ["You did it! Nice work!", "Hooray, lesson complete!", "Way to go!"],
        2: ["Fantastic typing!", "You're getting so good!", "Wow, super accurate!"],
        3: ["You're a typing superstar!", "Amazing! Three stars!", "Sparkly perfect!"],
    }
    return random.choice(msgs[stars])
