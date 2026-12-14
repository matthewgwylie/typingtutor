"""Keyboard layout (US QWERTY) and which finger presses which key."""

# Each row is a list of (key name, width in key units).
ROWS = [
    [("`", 1), ("1", 1), ("2", 1), ("3", 1), ("4", 1), ("5", 1), ("6", 1), ("7", 1),
     ("8", 1), ("9", 1), ("0", 1), ("-", 1), ("=", 1), ("Backspace", 2)],
    [("Tab", 1.5), ("q", 1), ("w", 1), ("e", 1), ("r", 1), ("t", 1), ("y", 1), ("u", 1),
     ("i", 1), ("o", 1), ("p", 1), ("[", 1), ("]", 1), ("\\", 1.5)],
    [("Caps", 1.75), ("a", 1), ("s", 1), ("d", 1), ("f", 1), ("g", 1), ("h", 1), ("j", 1),
     ("k", 1), ("l", 1), (";", 1), ("'", 1), ("Enter", 2.25)],
    [("LShift", 2.25), ("z", 1), ("x", 1), ("c", 1), ("v", 1), ("b", 1), ("n", 1), ("m", 1),
     (",", 1), (".", 1), ("/", 1), ("RShift", 2.75)],
    [("Space", 6.25)],
]
ROW_OFFSETS = [0, 0, 0, 0, 3.75]
KEYBOARD_UNITS_WIDE = 15
KEYBOARD_UNITS_TALL = 5

LABELS = {
    "Backspace": "back", "Tab": "tab", "Caps": "caps", "Enter": "enter",
    "LShift": "shift", "RShift": "shift", "Space": "",
}

SHIFT_MAP = {
    "~": "`", "!": "1", "@": "2", "#": "3", "$": "4", "%": "5", "^": "6", "&": "7",
    "*": "8", "(": "9", ")": "0", "_": "-", "+": "=", "{": "[", "}": "]", "|": "\\",
    ":": ";", '"': "'", "<": ",", ">": ".", "?": "/",
}

_FINGER_KEYS = {
    "L5": "` 1 q a z Tab Caps LShift",
    "L4": "2 w s x",
    "L3": "3 e d c",
    "L2": "4 5 r t f g v b",
    "R2": "6 7 y u h j n m",
    "R3": "8 i k ,",
    "R4": "9 o l .",
    "R5": "0 - = p [ ] \\ ; ' / Enter RShift Backspace",
}
FINGER_OF = {}
for _finger, _keys in _FINGER_KEYS.items():
    for _k in _keys.split():
        FINGER_OF[_k] = _finger
FINGER_OF["Space"] = "R1"

HOME_KEYS = {"L5": "a", "L4": "s", "L3": "d", "L2": "f",
             "R2": "j", "R3": "k", "R4": "l", "R5": ";"}

FINGER_NAMES = {
    "L5": "left pinky", "L4": "left ring finger", "L3": "left middle finger",
    "L2": "left pointer finger", "L1": "thumb", "R1": "thumb",
    "R2": "right pointer finger", "R3": "right middle finger",
    "R4": "right ring finger", "R5": "right pinky",
}

# (pastel key colour, bright "nail polish" colour) for each finger.
FINGER_COLORS = {
    "L5": ("#ffc2dc", "#ff5fa2"), "R5": ("#ffc2dc", "#ff5fa2"),
    "L4": ("#e0c8ff", "#a368ff"), "R4": ("#e0c8ff", "#a368ff"),
    "L3": ("#c2e4ff", "#3d9bff"), "R3": ("#c2e4ff", "#3d9bff"),
    "L2": ("#c4f3d6", "#22b86a"), "R2": ("#fff1b0", "#f2b600"),
    "L1": ("#ffe0c7", "#ff9b52"), "R1": ("#ffe0c7", "#ff9b52"),
}


def key_for_char(ch):
    """Return (key name, needs_shift) for a character, or (None, False)."""
    if ch == " ":
        return "Space", False
    if ch == "\n":
        return "Enter", False
    if "a" <= ch <= "z":
        return ch, False
    if "A" <= ch <= "Z":
        return ch.lower(), True
    if ch in SHIFT_MAP:
        return SHIFT_MAP[ch], True
    if ch in FINGER_OF:
        return ch, False
    return None, False


def keys_for_char(ch):
    """All keys that must be pressed for a character (including Shift)."""
    key, shift = key_for_char(ch)
    if key is None:
        return []
    keys = [key]
    if shift:
        # Use the Shift key on the opposite hand.
        keys.append("RShift" if FINGER_OF[key].startswith("L") else "LShift")
    return keys


def fingers_for_char(ch):
    fingers = set()
    for key in keys_for_char(ch):
        f = FINGER_OF.get(key)
        if f in ("R1", "L1"):
            fingers.update(("L1", "R1"))
        elif f:
            fingers.add(f)
    return fingers


def is_typeable(ch):
    return key_for_char(ch)[0] is not None


def describe_char(ch):
    """Kid-friendly description of how to type a character."""
    key, shift = key_for_char(ch)
    if key is None:
        return ""
    if key == "Space":
        return "Tap the space bar with your thumb"
    finger = FINGER_NAMES[FINGER_OF[key]]
    name = ch.upper() if ch.isalpha() else ch
    text = f"Type  {name}  with your {finger}"
    if shift:
        other = "right" if FINGER_OF[key].startswith("L") else "left"
        text += f" + {other} pinky on Shift"
    return text
