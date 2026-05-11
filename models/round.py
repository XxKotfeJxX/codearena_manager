"""Round domain model."""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class CompetitionRound:
    """Represents one competition round."""

    id: int
    name: str
    difficulty: str
    duration_minutes: int
    status: str
    description: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "CompetitionRound":
        return cls(
            id=int(data.get("id", 0)),
            name=str(data.get("name", "")).strip(),
            difficulty=str(data.get("difficulty", "Easy")),
            duration_minutes=int(data.get("duration_minutes", 30)),
            status=str(data.get("status", "Draft")),
            description=str(data.get("description", "")).strip(),
        )
