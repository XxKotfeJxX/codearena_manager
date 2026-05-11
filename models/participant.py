"""Participant domain model."""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class Participant:
    """Represents a single competition participant."""

    id: int
    first_name: str
    last_name: str
    telegram: str
    skill_level: str
    status: str
    group_id: int | None = None
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Participant":
        return cls(
            id=int(data.get("id", 0)),
            first_name=str(data.get("first_name", "")).strip(),
            last_name=str(data.get("last_name", "")).strip(),
            telegram=str(data.get("telegram", "")).strip(),
            skill_level=str(data.get("skill_level", "Beginner")),
            status=str(data.get("status", "Active")),
            group_id=data.get("group_id"),
            notes=str(data.get("notes", "")).strip(),
        )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()
