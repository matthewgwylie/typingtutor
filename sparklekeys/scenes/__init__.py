"""All the screens of the app, by name."""

from .profiles import ProfilesScene
from .home import HomeScene
from .lesson_map import LessonMapScene
from .typing import TypingScene
from .results import ResultsScene
from .progress import ProgressScene
from .settings import SettingsScene
from .games import GamesScene, BubbleScene, RaceScene
from .challenges import ProRaceScene, SpeedTestScene, WordStormScene
from .leaderboard import LeaderboardScene

SCENES = {
    "profiles": ProfilesScene,
    "home": HomeScene,
    "lessons": LessonMapScene,
    "typing": TypingScene,
    "results": ResultsScene,
    "progress": ProgressScene,
    "settings": SettingsScene,
    "games": GamesScene,
    "bubble": BubbleScene,
    "race": RaceScene,
    "prorace": ProRaceScene,
    "speedtest": SpeedTestScene,
    "wordstorm": WordStormScene,
    "leaderboard": LeaderboardScene,
}
