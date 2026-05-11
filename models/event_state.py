"""Event aggregate state model."""

from __future__ import annotations

from dataclasses import dataclass, field

from models.participant import Participant
from models.round import CompetitionRound
from models.score import Score
from utils.constants import DEFAULT_LANGUAGE, DEFAULT_THEME


@dataclass
class EventState:
    """Holds all mutable data of the application."""

    participants: list[Participant] = field(default_factory=list)
    rounds: list[CompetitionRound] = field(default_factory=list)
    scores: list[Score] = field(default_factory=list)
    settings: dict = field(default_factory=dict)
    current_language: str = DEFAULT_LANGUAGE
    current_theme: str = DEFAULT_THEME

    def to_dict(self) -> dict:
        return {
            "participants": [item.to_dict() for item in self.participants],
            "rounds": [item.to_dict() for item in self.rounds],
            "scores": [item.to_dict() for item in self.scores],
            "settings": dict(self.settings),
            "current_language": self.current_language,
            "current_theme": self.current_theme,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EventState":
        return cls(
            participants=[Participant.from_dict(item) for item in data.get("participants", [])],
            rounds=[CompetitionRound.from_dict(item) for item in data.get("rounds", [])],
            scores=[Score.from_dict(item) for item in data.get("scores", [])],
            settings=dict(data.get("settings", {})),
            current_language=str(data.get("current_language", DEFAULT_LANGUAGE)),
            current_theme=str(data.get("current_theme", DEFAULT_THEME)),
        )
