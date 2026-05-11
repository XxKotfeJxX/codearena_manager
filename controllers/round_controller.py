"""Round operations controller."""

from __future__ import annotations

from models.event_state import EventState
from models.round import CompetitionRound
from services.validation_service import ValidationService


class RoundController:
    """Manages competition round CRUD operations."""

    def __init__(self, state: EventState, validator: ValidationService) -> None:
        self.state = state
        self.validator = validator

    def create(self, data: dict) -> tuple[bool, str | None, CompetitionRound | None]:
        ok, error_key = self.validator.validate_round(data)
        if not ok:
            return False, error_key, None

        round_obj = CompetitionRound(
            id=self._next_id(),
            name=data["name"].strip(),
            difficulty=data["difficulty"],
            duration_minutes=int(data["duration_minutes"]),
            status=data["status"],
            description=data.get("description", "").strip(),
        )
        self.state.rounds.append(round_obj)
        return True, None, round_obj

    def update(self, round_id: int, data: dict) -> tuple[bool, str | None]:
        round_obj = self.get_by_id(round_id)
        if round_obj is None:
            return False, "msg.select_round"

        ok, error_key = self.validator.validate_round(data)
        if not ok:
            return False, error_key

        round_obj.name = data["name"].strip()
        round_obj.difficulty = data["difficulty"]
        round_obj.duration_minutes = int(data["duration_minutes"])
        round_obj.status = data["status"]
        round_obj.description = data.get("description", "").strip()
        return True, None

    def delete(self, round_id: int) -> bool:
        before = len(self.state.rounds)
        self.state.rounds = [item for item in self.state.rounds if item.id != round_id]
        self.state.scores = [item for item in self.state.scores if item.round_id != round_id]
        return len(self.state.rounds) < before

    def set_status(self, round_id: int, status: str) -> bool:
        round_obj = self.get_by_id(round_id)
        if round_obj is None:
            return False
        round_obj.status = status
        return True

    def get_by_id(self, round_id: int) -> CompetitionRound | None:
        for round_obj in self.state.rounds:
            if round_obj.id == round_id:
                return round_obj
        return None

    def _next_id(self) -> int:
        if not self.state.rounds:
            return 1
        return max(item.id for item in self.state.rounds) + 1
