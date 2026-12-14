"""Colour themes. Each player picks their own."""

THEMES = {
    "unicorn": {
        "name": "Unicorn Rainbow", "seed": 11,
        "bg_top": "#ffd6f0", "bg_bottom": "#e3d4ff",
        "card": "#ffffff", "card_outline": "#f3a6d8",
        "text": "#5b2a6e", "subtext": "#9a6fae",
        "accent": "#ff5fae", "accent2": "#9b7bff",
        "button": "#ff7fc0", "button_hover": "#ff5fae", "button_text": "#ffffff",
        "button2": "#b59cff", "button2_hover": "#9b7bff",
        "good": "#22a861", "bad": "#ff3d64", "target": "#ffe14d",
        "decor": ["star", "heart", "rainbow", "cloud", "sparkle"],
        "decor_colors": ["#ff8cc6", "#ffd34d", "#b59cff", "#7fd6ff", "#ffffff"],
        "sleeve": "#b59cff",
    },
    "mermaid": {
        "name": "Mermaid Lagoon", "seed": 22,
        "bg_top": "#c9f6ff", "bg_bottom": "#86d9ea",
        "card": "#ffffff", "card_outline": "#7ee0e6",
        "text": "#0d4f6b", "subtext": "#3d8aa3",
        "accent": "#0fb0ac", "accent2": "#7b6cf6",
        "button": "#22c2bc", "button_hover": "#11a39e", "button_text": "#ffffff",
        "button2": "#9a8cff", "button2_hover": "#7b6cf6",
        "good": "#159a5a", "bad": "#ff3d64", "target": "#ffd966",
        "decor": ["bubble", "fish", "sparkle", "bubble", "shell"],
        "decor_colors": ["#ffffff", "#ff9ec7", "#ffd966", "#b28dff"],
        "sleeve": "#7b6cf6",
    },
    "kitty": {
        "name": "Kitty Cafe", "seed": 33,
        "bg_top": "#fff1dc", "bg_bottom": "#ffd3c4",
        "card": "#ffffff", "card_outline": "#ffc1a8",
        "text": "#6b3a2e", "subtext": "#a76a58",
        "accent": "#ff7a50", "accent2": "#f06292",
        "button": "#ff9572", "button_hover": "#ff7a50", "button_text": "#ffffff",
        "button2": "#f48fb1", "button2_hover": "#f06292",
        "good": "#22a861", "bad": "#ff3d64", "target": "#fff176",
        "decor": ["paw", "heart", "cupcake", "paw"],
        "decor_colors": ["#f8a5c2", "#e0a07a", "#ffffff", "#ffb3a7"],
        "sleeve": "#f06292",
    },
    "fairy": {
        "name": "Fairy Garden", "seed": 44,
        "bg_top": "#e3ffe7", "bg_bottom": "#e5d9ff",
        "card": "#ffffff", "card_outline": "#c5e1a5",
        "text": "#2e5a3a", "subtext": "#5f8a6b",
        "accent": "#6fb52c", "accent2": "#ba68c8",
        "button": "#8cc653", "button_hover": "#6fb52c", "button_text": "#ffffff",
        "button2": "#ce93d8", "button2_hover": "#ba68c8",
        "good": "#22a861", "bad": "#ff3d64", "target": "#fff176",
        "decor": ["flower", "butterfly", "flower", "sparkle"],
        "decor_colors": ["#f48fb1", "#ce93d8", "#fff59d", "#81d4fa"],
        "sleeve": "#ba68c8",
    },
    "space": {
        "name": "Starry Night", "seed": 55,
        "bg_top": "#1b1446", "bg_bottom": "#4a2680",
        "card": "#2f2569", "card_outline": "#7c6cf0",
        "text": "#fff6ff", "subtext": "#c9bdf5",
        "accent": "#ff7ad9", "accent2": "#7cdcff",
        "button": "#8a5cf6", "button_hover": "#a37bff", "button_text": "#ffffff",
        "button2": "#ff7ad9", "button2_hover": "#ff9be3",
        "good": "#6ef0a5", "bad": "#ff6b8a", "target": "#ffe066",
        "decor": ["star", "sparkle", "moon", "star", "sparkle"],
        "decor_colors": ["#fff6a8", "#ffffff", "#ff9be0", "#9be7ff"],
        "sleeve": "#ff7ad9",
    },
}
THEME_ORDER = ["unicorn", "mermaid", "kitty", "fairy", "space"]

SKIN_TONES = ["#ffe0cc", "#f6c7a4", "#d9a077", "#a8714a", "#6e4630"]


def get(name):
    return THEMES.get(name, THEMES["unicorn"])
