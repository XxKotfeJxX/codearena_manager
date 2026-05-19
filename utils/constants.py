"""Application constants for CodeArena Manager."""

from __future__ import annotations

import os

APP_NAME = "CodeArena Manager"
DEFAULT_LANGUAGE = "uk"
DEFAULT_THEME = "Dark Arena"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA_PATH = os.path.join(BASE_DIR, "data", "codearena_data.json")

LANGUAGES = {
    "uk": "Українська",
    "en": "English",
}

THEMES = [
    "Dark Arena",
    "Light Control",
    "Neon Chaos",
    "Academic Green",
]

SKILL_LEVELS = ["Beginner", "Junior", "Middle", "Senior"]
PARTICIPANT_STATUSES = ["Active", "Disqualified", "Eliminated", "Finalist"]
ROUND_DIFFICULTIES = ["Easy", "Medium", "Hard", "Chaos"]
ROUND_STATUSES = ["Draft", "Active", "Finished"]

SCORE_MIN = 0
SCORE_MAX = 20
PENALTY_MIN = 0
PENALTY_MAX = 20

WINDOW_WIDTH = 1140
WINDOW_HEIGHT = 720
MIN_WIDTH = 1140
MIN_HEIGHT = 720
