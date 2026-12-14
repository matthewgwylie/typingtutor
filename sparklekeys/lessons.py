"""The lesson curriculum and text generators."""

import random
import string
from dataclasses import dataclass, field

TARGET_LENGTH = 150  # characters per generated lesson

# Kid-friendly word bank. Drills pick words that only use keys learned so far.
WORDS = """
a add ads all as ask dad fad fall flag flash flask gal gas glad glass had hall half has
lad lass sad salad sash shall dash jag lag hash alfalfa gala
is it if in ill hi his hid hide side slide fish dish wish kiss sis lid lie life like
kid kids silk feel fee feed see seed seek she shed sell self jelly fresh field
ride red rug run fur sure fair hair air rise rides dear deer fruit
tea tree tie tail tall till that this the they them their there these year yes yet
toy try day days stay say ray hay play eyes ears key keys
we wet with will was way wear water wish wild wolf owl ow now wow how
oh old odd off ok so of or out our oil look look hook hood good food wood
pop pup pet pat pal pig pink pie pear peas paw pal lip lap top tip sip ship shop
quiet quilt quick queen quest square
up us use fun sun run puppy happy pretty party
for from frog fort form flower flowers fairy fairies feather
glitter sparkle sparkles kitten kitty kittens bunny bunnies unicorn unicorns
rainbow rainbows pony ponies mermaid mermaids castle crown jewel pearl pearls
butterfly cupcake cupcakes cookie cookies candy cake bake baker
star stars moon sky cloud clouds heart hearts friend friends love hug hugs
dance dancer dancing sing song songs music ballet twirl spin skip jump hop
garden rose roses daisy lily tulip petal petals bloom grow seed seeds
ocean sea shell shells wave waves beach sand swim splash fish dolphin
panda bear koala fox owl duck chick lamb horse horses pony saddle
magic wand wings fly flying float dream dreams wonder
book books read write story stories art paint color colors draw
soccer kick goal team ball run race fast win cheer
rocket planet space comet galaxy science robot code
snack picnic lemon lemonade berry berries apple apples peach plum
sweet treat treats sugar honey bee bees buzz
blue red pink purple green yellow orange gold silver
kind brave smart clever funny silly happy proud
hat cat bat mat rat sat fat vat van vet very vase vine vest
box fox six mix wax fix next ax
zoo zebra zip zap zig zag fizz buzz lazy cozy dizzy
cub cab cob crab club cubs cut cute cuddle
bib bob bun but bus bed bud big bag beg
nap nest net nut nine nice noon nose name
map mom mud mug man men milk mint mitten mittens
""".split()
WORDS = sorted(set(WORDS))


@dataclass
class Lesson:
    id: str
    title: str
    kind: str  # keys | words | sentences | story
    new_keys: str = ""
    words: list = None
    sentences: list = None
    story: str = ""
    goal_wpm: int = 8
    tip: str = ""
    unit_id: str = ""
    allowed: str = ""
    index: int = 0
    course: str = "beginner"
    length: int = 0  # target characters for generated text (0 = default)


@dataclass
class Unit:
    id: str
    title: str
    icon: str
    blurb: str
    lessons: list = field(default_factory=list)


def _k(id, title, keys, tip, goal=6):
    return Lesson(id=id, title=title, kind="keys", new_keys=keys, tip=tip, goal_wpm=goal)


UNITS = [
    Unit("home", "Home Row Hearts", "heart",
         "Where your fingers live! Learn A S D F and J K L ;", [
             _k("home1", "F and J", "fj",
                "Rest your pointer fingers on F and J. Feel the little bumps!", 5),
             _k("home2", "D and K", "dk",
                "Your middle fingers sit on D and K, right next door.", 5),
             _k("home3", "S and L", "sl",
                "Ring fingers go on S and L.", 5),
             _k("home4", "A and ;", "a;",
                "Your pinkies rest on A and ;. Now all 8 fingers are home!", 5),
             _k("home5", "G and H", "gh",
                "Stretch your pointer fingers to G and H, then hop back home.", 6),
             Lesson("home6", "Home Row Words", "words",
                    tip="Real words using only the home row. You can do it!", goal_wpm=6),
         ]),
    Unit("top", "Top Row Rainbows", "rainbow",
         "Reach up to the top row like a rainbow!", [
             _k("top1", "E and I", "ei", "Middle fingers reach up to E and I.", 7),
             _k("top2", "R and U", "ru", "Pointer fingers reach up to R and U.", 7),
             _k("top3", "T and Y", "ty", "Pointer fingers stretch up to T and Y.", 7),
             _k("top4", "W and O", "wo", "Ring fingers reach up to W and O.", 7),
             _k("top5", "Q and P", "qp", "Pinkies reach up to Q and P.", 7),
             Lesson("top6", "Top Row Words", "words",
                    tip="Mix the home row and top row together!", goal_wpm=8),
         ]),
    Unit("bottom", "Bottom Row Butterflies", "butterfly",
         "Flutter down to the bottom row.", [
             _k("bot1", "V and M", "vm", "Pointer fingers reach down to V and M.", 8),
             _k("bot2", "B and N", "bn", "Pointer fingers reach down and in to B and N.", 8),
             _k("bot3", "C and Comma", "c,", "Middle fingers reach down to C and the comma.", 8),
             _k("bot4", "X and Period", "x.", "Ring fingers reach down to X and the period.", 8),
             _k("bot5", "Z and Slash", "z/", "Pinkies reach down to Z and the slash.", 8),
             Lesson("bot6", "All the Letters!", "words",
                    tip="You know every letter now. Let's type lots of words!", goal_wpm=9),
         ]),
    Unit("shift", "Capital Sparkles", "sparkle",
         "Make BIG letters with the Shift keys.", [
             Lesson("shift1", "Left Shift", "words", words=[
                 "Hope", "Jade", "Kim", "Lily", "Luna", "Mia", "Nina", "Olivia", "Poppy",
                 "Uma", "Ivy", "Isla", "Nora", "Maya", "June", "Hana", "Kira", "Lola"],
                 tip="Capitals on the right side: hold LEFT Shift with your left pinky.",
                 goal_wpm=7),
             Lesson("shift2", "Right Shift", "words", words=[
                 "Ava", "Bella", "Cora", "Daisy", "Emma", "Faith", "Grace", "Rosa", "Sara",
                 "Tess", "Willow", "Zoe", "Quinn", "Rose", "Violet", "Aria", "Esme", "Ruby"],
                 tip="Capitals on the left side: hold RIGHT Shift with your right pinky.",
                 goal_wpm=7),
             Lesson("shift3", "Capital Sentences", "sentences", sentences=[
                 "My best friend is Lily.", "We went to the beach in June.",
                 "Ruby has a pink bike.", "Grace and Mia love to dance.",
                 "The puppy is named Biscuit.", "Zoe can do a cartwheel.",
                 "I live on Rainbow Lane.", "Olivia reads a book every night.",
                 "Hana plays soccer on Saturday.", "Daisy the cat likes to nap.",
             ], tip="Every sentence starts with a capital and ends with a period.",
                 goal_wpm=8),
         ]),
    Unit("punct", "Punctuation Party", "balloon",
         "Ask questions and shout hooray!", [
             Lesson("punct1", "? and !", "sentences", sentences=[
                 "Do you like unicorns?", "Yes, I love them!", "What is your name?",
                 "Hooray, it is my birthday!", "Can we go to the park?", "Wow, look at that!",
                 "Where did the kitten go?", "I found it!", "Is it time for cake?",
                 "Let's dance!", "Who wants a cupcake?", "That was so fun!",
             ], tip="? and ! need Shift too. Use the opposite pinky on Shift.", goal_wpm=8),
             Lesson("punct2", "Quotes and Apostrophes", "sentences", sentences=[
                 "\"Hello!\" said the bunny.", "It's a sunny day.", "I can't wait!",
                 "\"Let's play,\" said Mia.", "The cat's bow is pink.", "We're best friends.",
                 "\"Meow,\" said the kitten.", "Don't forget your hat.", "She's so kind.",
                 "\"Look up!\" said Ava.", "That's my favorite song.",
             ], tip="The ' key is next to ; and your right pinky presses it.", goal_wpm=8),
         ]),
    Unit("numbers", "Number Fun", "star",
         "Count up to the number row.", [
             _k("num1", "1 2 3 4 5", "12345",
                "Reach way up to the number row with your left hand.", 5),
             _k("num2", "6 7 8 9 0", "67890",
                "Reach way up to the number row with your right hand.", 5),
             Lesson("num3", "Counting Sentences", "sentences", sentences=[
                 "I have 3 kittens and 2 puppies.", "There are 12 eggs in the nest.",
                 "My birthday is on May 7.", "We saw 5 dolphins at the beach.",
                 "Lily is 8 years old.", "She ate 4 strawberries.",
                 "The party starts at 2 o'clock.", "We planted 10 sunflowers.",
                 "There are 365 days in a year.", "Our team scored 6 goals!",
             ], tip="Numbers and letters together. Take your time!", goal_wpm=7),
         ]),
    Unit("stories", "Story Time", "crown",
         "Type fun stories about magical friends.", [
             Lesson("story1", "The Unicorn Meadow", "story", story=(
                 "Once upon a time, a little unicorn named Stella lived in a meadow full "
                 "of flowers. Every morning she painted a rainbow across the sky. The "
                 "bunnies and birds would cheer when they saw the bright colors.")),
             Lesson("story2", "The Mermaid's Treasure", "story", story=(
                 "Marina the mermaid loved to explore the deep blue sea. One day she "
                 "found a shiny shell with a pearl inside. She gave the pearl to her "
                 "friend the dolphin, and they swam home together, singing a happy song.")),
             Lesson("story3", "The Kitty Bakery", "story", story=(
                 "Three little kittens opened a bakery on Maple Street. They baked "
                 "pink cupcakes, warm cookies, and a giant strawberry cake. Everyone in "
                 "town lined up for a treat, and the kittens purred with joy.")),
             Lesson("story4", "The Fairy Garden Party", "story", story=(
                 "In a tiny garden under the roses, the fairies were having a party. "
                 "They drank dew from acorn cups and danced on the lily pads. When the "
                 "moon came out, the fireflies lit up the night like sparkly stars.")),
             Lesson("story5", "Space Explorer", "story", story=(
                 "Captain Ivy zoomed her rocket past the moon. She waved at the shooting "
                 "stars and counted the rings around a purple planet. After her mission, "
                 "she flew back to Earth and wrote all about it in her space journal.")),
             Lesson("story6", "Soccer Superstar", "story", story=(
                 "Maya ran down the field with the ball at her feet. Her team cheered as "
                 "she passed to her friend Zoe. Zoe kicked the ball high into the net. "
                 "Goal! The whole team jumped and hugged. Teamwork is the best!")),
             Lesson("story7", "The Ballet Show", "story", story=(
                 "Grace laced up her pink ballet shoes. The music began, and she twirled "
                 "across the stage like a swan. When the show was over, the crowd clapped "
                 "and her little brother gave her a bunch of yellow daisies.")),
             Lesson("story8", "Puppy Playdate", "story", story=(
                 "Biscuit the puppy had a playdate with her best friend, a fluffy poodle "
                 "named Coco. They chased bubbles, rolled in the grass, and shared a "
                 "bowl of water. Then they both took a long, cozy nap in the sun.")),
             Lesson("story9", "My Friend the Dragon", "story", story=(
                 "Behind the castle lived a gentle dragon named Pip. Pip was afraid of "
                 "the dark, so the princess made him a lantern. Now every night they read "
                 "stories together, and Pip is not scared anymore.")),
             Lesson("story10", "The Science Fair", "story", story=(
                 "Nora built a robot for the science fair. It could wave, beep, and even "
                 "water her plants! The judges were amazed. Nora won a blue ribbon, and "
                 "she can't wait to invent something new next year.")),
         ]),
]
for _story in UNITS[-1].lessons:
    _story.goal_wpm = 12
    _story.tip = "Type the whole story. Remember to sit up tall and keep your eyes on the screen!"

# ----- advanced course (older / experienced typists) ---------------------
from . import advanced_content as A  # noqa: E402


def _adv(id, title, kind, goal, tip, words=None, sentences=None, story="", length=260):
    return Lesson(id=id, title=title, kind=kind, words=words, sentences=sentences, story=story,
                  goal_wpm=goal, tip=tip, length=length, course="advanced")


def _passage(id, key, goal):
    title, text = A.PASSAGES[key]
    return _adv(id, title, "story", goal, "Type the whole passage. Fix mistakes as you go.",
                story=text)


ADV_UNITS = [
    Unit("a-speed", "Speed Builders", "sparkle", "Common words and smooth rhythm.", [
        _adv("a-speed1", "Top 200 Words", "words", 20,
             "These words make up half of everything you read. Learn them by feel!",
             words=A.COMMON_WORDS),
        _adv("a-speed2", "Common Letter Pairs", "words", 20,
             "TH, ER, IN, ST... practice the pairs your fingers type most.",
             words=A.BIGRAM_WORDS),
        _adv("a-speed3", "Left-Right Rhythm", "words", 22,
             "These words switch hands on every letter. Find a steady beat.",
             words=A.ALTERNATING_WORDS),
        _adv("a-speed4", "Pangram Sprint", "sentences", 24,
             "Pangrams use every letter of the alphabet. Aim for smooth, even keystrokes.",
             sentences=A.SPEED_SENTENCES),
    ]),
    Unit("a-punct", "Punctuation Pro", "balloon", "Capitals, commas, quotes and more.", [
        _adv("a-punct1", "Capitals Everywhere", "sentences", 20,
             "Use the Shift key on the opposite hand from the letter.",
             sentences=A.CAPITAL_SENTENCES),
        _adv("a-punct2", "Commas, Colons & Semicolons", "sentences", 20,
             "Your right pinky handles ; and : - keep the other fingers home.",
             sentences=A.PUNCT_SENTENCES),
        _adv("a-punct3", "Quotes & Dialogue", "sentences", 18,
             "Quotes need Shift + the ' key. Watch where the period goes!",
             sentences=A.DIALOGUE_SENTENCES),
        _adv("a-punct4", "Hyphens & Parentheses", "sentences", 18,
             "Reach up with your right pinky for - and use Shift + 9 and 0 for ( ).",
             sentences=A.HYPHEN_SENTENCES),
    ]),
    Unit("a-num", "Numbers & Symbols", "star", "Dates, prices, emails and math.", [
        _adv("a-num1", "Number Row Mastery", "sentences", 16,
             "Reach for numbers without looking. Come back to the home row each time.",
             sentences=A.NUMBER_SENTENCES),
        _adv("a-num2", "Prices, Percents & Emails", "sentences", 15,
             "Symbols live on the number row with Shift: $ is Shift+4, % is Shift+5, @ is Shift+2.",
             sentences=A.SYMBOL_SENTENCES),
        _adv("a-num3", "Math Symbols", "sentences", 14,
             "+ and = share a key. * is Shift+8. / is next to the right Shift key.",
             sentences=A.MATH_SENTENCES),
    ]),
    Unit("a-code", "Code Club", "gem", "Type real code like a programmer.", [
        _adv("a-code1", "Brackets & Braces", "sentences", 12,
             "Coders type ( ) [ ] { } < > all day. Your right pinky does most of the work.",
             sentences=A.BRACKET_DRILLS),
        _adv("a-code2", "Python", "sentences", 14,
             "Python is a popular first programming language. Every symbol matters!",
             sentences=A.PYTHON_SNIPPETS),
        _adv("a-code3", "HTML", "sentences", 14,
             "HTML builds web pages with tags like <p> and </p>.",
             sentences=A.HTML_SNIPPETS),
        _adv("a-code4", "JavaScript", "sentences", 14,
             "JavaScript makes web pages interactive. Mind the semicolons;",
             sentences=A.JS_SNIPPETS),
    ]),
    Unit("a-read", "Great Passages", "crown", "Classic books and amazing facts.", [
        _passage("a-read1", "ocean", 24),
        _passage("a-read2", "alice", 24),
        _passage("a-read3", "space", 25),
        _passage("a-read4", "littlewomen", 25),
        _passage("a-read5", "inventors", 26),
        _passage("a-read6", "secretgarden", 26),
        _passage("a-read7", "animals", 27),
        _passage("a-read8", "oz", 28),
    ]),
    Unit("a-acc", "Accuracy Challenge", "trophy", "Tricky words and tongue twisters.", [
        _adv("a-acc1", "Tricky Spelling", "words", 18,
             "Slow down and get every letter right. Accuracy first!",
             words=A.TRICKY_WORDS, length=200),
        _adv("a-acc2", "Tongue Twisters", "sentences", 24,
             "Twisters are hard to say AND to type. Can you get 100%?",
             sentences=A.TONGUE_TWISTERS),
    ]),
]

COURSES = {"beginner": UNITS, "advanced": ADV_UNITS}
COURSE_NAMES = {"beginner": "Beginner Course", "advanced": "Advanced Course"}

ALL_LESSONS = []
_allowed = set()
for _unit in UNITS:
    for _lesson in _unit.lessons:
        _lesson.unit_id = _unit.id
        _lesson.index = len(ALL_LESSONS)
        _allowed |= set(_lesson.new_keys)
        _lesson.allowed = "".join(sorted(_allowed))
        ALL_LESSONS.append(_lesson)

ADV_LESSONS = []
for _unit in ADV_UNITS:
    for _lesson in _unit.lessons:
        _lesson.unit_id = _unit.id
        _lesson.index = len(ADV_LESSONS)
        _lesson.allowed = string.ascii_lowercase
        ADV_LESSONS.append(_lesson)

COURSE_LESSONS = {"beginner": ALL_LESSONS, "advanced": ADV_LESSONS}
LESSON_BY_ID = {l.id: l for l in ALL_LESSONS + ADV_LESSONS}
UNIT_BY_ID = {u.id: u for u in UNITS + ADV_UNITS}
ALL_LETTERS = string.ascii_lowercase


def matching_words(allowed, must_any=""):
    allowed = set(allowed)
    must = set(c for c in must_any if c.isalpha())
    return [w for w in WORDS if set(w) <= allowed and (not must or set(w) & must)]


def _fill(rng, make_item, target=TARGET_LENGTH):
    target = target or TARGET_LENGTH
    items, length = [], 0
    while length < target:
        item = make_item()
        items.append(item)
        length += len(item) + 1
    return " ".join(items)


def _keys_drill(lesson, rng):
    new = list(lesson.new_keys)
    allowed = [c for c in lesson.allowed]
    if all(c.isdigit() for c in new):
        allowed = [c for c in allowed if c.isdigit()]
    parts = []
    warm = []
    for k in new:
        warm.append(k * 3)
    parts.append(" ".join(warm * 2))
    parts.append(" ".join("".join(rng.choice(new) for _ in range(rng.randint(2, 4)))
                          for _ in range(6)))
    pool = new * 3 + allowed
    parts.append(" ".join("".join(rng.choice(pool) for _ in range(rng.randint(3, 5)))
                          for _ in range(6)))
    words = matching_words(lesson.allowed, lesson.new_keys)
    if len(words) >= 4:
        chosen = []
        for _ in range(8):
            w = rng.choice(words)
            if "," in new and rng.random() < 0.35:
                w += ","
            elif "." in new and rng.random() < 0.35:
                w += "."
            chosen.append(w)
        parts.append(" ".join(chosen))
    else:
        parts.append(" ".join("".join(rng.choice(pool) for _ in range(rng.randint(2, 5)))
                              for _ in range(6)))
    return " ".join(parts)


def build_text(lesson, rng=None):
    """Produce the practice text for a lesson (randomised per attempt)."""
    rng = rng or random.Random()
    if lesson.kind == "keys":
        return _keys_drill(lesson, rng)
    if lesson.kind == "words":
        words = lesson.words or matching_words(lesson.allowed or ALL_LETTERS)
        return _fill(rng, lambda: rng.choice(words), lesson.length)
    if lesson.kind == "sentences":
        pool = list(lesson.sentences)
        rng.shuffle(pool)
        out, length = [], 0
        for s in pool:
            out.append(s)
            length += len(s) + 1
            if length >= (lesson.length or TARGET_LENGTH):
                break
        return " ".join(out)
    return lesson.story


def practice_lesson(weak_keys, allowed=ALL_LETTERS):
    """A custom drill for the keys a learner finds tricky."""
    weak = "".join(k for k in weak_keys if k.strip())
    allowed_set = set(allowed) | set(weak)
    return Lesson(id="practice", title="Tricky Keys Practice", kind="keys",
                  new_keys=weak, allowed="".join(sorted(allowed_set)), goal_wpm=8,
                  tip="These are the keys that gave you trouble. Go slow and get them right!",
                  index=-1, unit_id="practice")


def wrap_text(text, width):
    """Split text into display lines; each line keeps its trailing space.

    Returns a list of (start, end) index pairs covering the whole text.
    """
    lines = []
    start = 0
    n = len(text)
    width = max(8, width)
    while start < n:
        end = start + width
        if end >= n:
            lines.append((start, n))
            break
        brk = text.rfind(" ", start, end)
        if brk <= start:
            brk = end - 1
        lines.append((start, brk + 1))
        start = brk + 1
    return lines or [(0, 0)]


# ----- testing out of a unit ------------------------------------------------
TEST_ACCURACY = 92


def _chunk(text, size, from_end=False):
    """A piece of text about `size` long, cut at word boundaries."""
    if len(text) <= size:
        return text
    if from_end:
        cut = text.find(" ", len(text) - size)
        return text[cut + 1:] if cut != -1 else text[-size:]
    ends = [text.rfind(p, 0, size + 1) for p in (". ", "! ", "? ")]
    best = max(ends)
    if best > size // 2:
        return text[:best + 1]
    nxt = [i for i in (text.find(p, size) for p in (". ", "! ", "? ")) if i != -1]
    if nxt and min(nxt) < size * 3:
        return text[:min(nxt) + 1]
    cut = text.rfind(" ", 0, size)
    return text[:cut] if cut > 0 else text[:size]


def unit_test_lesson(unit, rng=None):
    """A mixed check-up on everything in a unit; passing it skips the unit."""
    rng = rng or random.Random()
    lessons = list(unit.lessons)
    if len(lessons) > 5:
        lessons = sorted(rng.sample(lessons, 5), key=lambda l: l.index)
    per = max(40, 260 // len(lessons))
    parts = []
    for lesson in lessons:
        text = build_text(lesson, rng)
        parts.append(_chunk(text, per, from_end=lesson.kind == "keys"))
    goal = max(l.goal_wpm for l in unit.lessons)
    first = unit.lessons[0]
    return Lesson(id="test-" + unit.id, title=f"{unit.title}: Test Out", kind="story",
                  story=" ".join(parts), goal_wpm=goal, unit_id=unit.id, index=-1,
                  course=first.course, allowed=unit.lessons[-1].allowed,
                  tip=f"Pass with {TEST_ACCURACY}% accuracy and {goal} words/min to skip "
                      "this whole unit.")


def is_test(lesson):
    return lesson.id.startswith("test-")


# ----- text for races and speed tests ---------------------------------------
RACE_LENGTHS = {"sprint": 110, "classic": 280, "marathon": 650}


def race_text(kind, rng=None):
    rng = rng or random.Random()
    target = RACE_LENGTHS[kind]
    if kind == "sprint":
        pool = [s for s in A.SPEED_SENTENCES + A.CAPITAL_SENTENCES + A.TONGUE_TWISTERS]
        out = []
        while len(" ".join(out)) < target - 30:
            out.append(rng.choice(pool))
        return " ".join(out)
    passages = [t for _title, t in A.PASSAGES.values()]
    rng.shuffle(passages)
    if kind == "classic":
        return passages[0]
    out = []
    for p in passages:
        out.append(p)
        if len(" ".join(out)) >= target:
            break
    return " ".join(out)


def speed_test_text(rng=None, words=600):
    rng = rng or random.Random()
    return " ".join(rng.choice(A.COMMON_WORDS) for _ in range(words))
