"""Score domain model."""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class Score:
    """Represents participant evaluation in a round."""

    id: int
    participant_id: int
    round_id: int
    visual_match: int
    html_structure: int
    css_quality: int
    responsiveness: int
    speed: int
    penalty: int
    total_score: int
    comment: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Score":
        return cls(
            id=int(data.get("id", 0)),
            participant_id=int(data.get("participant_id", 0)),
            round_id=int(data.get("round_id", 0)),
            visual_match=int(data.get("visual_match", 0)),
            html_structure=int(data.get("html_structure", 0)),
            css_quality=int(data.get("css_quality", 0)),
            responsiveness=int(data.get("responsiveness", 0)),
            speed=int(data.get("speed", 0)),
            penalty=int(data.get("penalty", 0)),
            total_score=int(data.get("total_score", 0)),
            comment=str(data.get("comment", "")).strip(),
        )
