"""Validation rules for user inputs and loaded data."""

from __future__ import annotations

import re

from utils.constants import (
    PARTICIPANT_STATUSES,
    PENALTY_MAX,
    PENALTY_MIN,
    ROUND_DIFFICULTIES,
    ROUND_STATUSES,
    SCORE_MAX,
    SCORE_MIN,
    SKILL_LEVELS,
)


class ValidationService:
    """Centralized validation logic for entities and score values."""

    TELEGRAM_RE = re.compile(r"^@[A-Za-z0-9_]{2,32}$")

    def validate_participant(self, data: dict) -> tuple[bool, str | None]:
        first_name = str(data.get("first_name", "")).strip()
        last_name = str(data.get("last_name", "")).strip()
        telegram = str(data.get("telegram", "")).strip()
        skill = str(data.get("skill_level", ""))
        status = str(data.get("status", ""))

        if not first_name or not last_name:
            return False, "error.required_name"
        if telegram and not self.TELEGRAM_RE.match(telegram):
            return False, "error.telegram"
        if skill not in SKILL_LEVELS:
            return False, "error.validation"
        if status not in PARTICIPANT_STATUSES:
            return False, "error.validation"
        return True, None

    def validate_round(self, data: dict) -> tuple[bool, str | None]:
        name = str(data.get("name", "")).strip()
        difficulty = str(data.get("difficulty", ""))
        status = str(data.get("status", ""))

        try:
            duration = int(data.get("duration_minutes", 0))
        except (TypeError, ValueError):
            return False, "error.duration"

        if len(name) < 3 or len(name) > 60:
            return False, "error.round_name"
        if duration < 5 or duration > 240:
            return False, "error.duration"
        if difficulty not in ROUND_DIFFICULTIES:
            return False, "error.validation"
        if status not in ROUND_STATUSES:
            return False, "error.validation"
        return True, None

    def validate_score_values(self, values: dict) -> tuple[bool, str | None]:
        criteria = [
            "visual_match",
            "html_structure",
            "css_quality",
            "responsiveness",
            "speed",
        ]
        for key in criteria:
            try:
                current = int(values.get(key, 0))
            except (TypeError, ValueError):
                return False, "error.score_range"
            if current < SCORE_MIN or current > SCORE_MAX:
                return False, "error.score_range"

        try:
            penalty = int(values.get("penalty", 0))
        except (TypeError, ValueError):
            return False, "error.penalty_range"
        if penalty < PENALTY_MIN or penalty > PENALTY_MAX:
            return False, "error.penalty_range"
        return True, None

    def validate_state_payload(self, payload: dict) -> bool:
        required = {
            "participants": list,
            "rounds": list,
            "scores": list,
            "settings": dict,
            "current_language": str,
            "current_theme": str,
        }
        for key, value_type in required.items():
            if key not in payload or not isinstance(payload[key], value_type):
                return False
        return True
