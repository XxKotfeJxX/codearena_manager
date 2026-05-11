"""Participant operations controller."""

from __future__ import annotations

from models.event_state import EventState
from models.participant import Participant
from services.validation_service import ValidationService


class ParticipantController:
    """Manages participant CRUD operations and filtering."""

    def __init__(self, state: EventState, validator: ValidationService) -> None:
        self.state = state
        self.validator = validator

    def list_filtered(self, query: str = "", level: str | None = None, status: str | None = None) -> list[Participant]:
        text = query.strip().lower()
        result = []
        for participant in self.state.participants:
            if level and participant.skill_level != level:
                continue
            if status and participant.status != status:
                continue
            if text:
                haystack = f"{participant.first_name} {participant.last_name} {participant.telegram}".lower()
                if text not in haystack:
                    continue
            result.append(participant)
        return result

    def create(self, data: dict) -> tuple[bool, str | None, Participant | None]:
        ok, error_key = self.validator.validate_participant(data)
        if not ok:
            return False, error_key, None

        participant = Participant(
            id=self._next_id(),
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            telegram=data.get("telegram", "").strip(),
            skill_level=data["skill_level"],
            status=data["status"],
            group_id=data.get("group_id"),
            notes=data.get("notes", "").strip(),
        )
        self.state.participants.append(participant)
        return True, None, participant

    def update(self, participant_id: int, data: dict) -> tuple[bool, str | None]:
        participant = self.get_by_id(participant_id)
        if participant is None:
            return False, "msg.select_participant"

        ok, error_key = self.validator.validate_participant(data)
        if not ok:
            return False, error_key

        participant.first_name = data["first_name"].strip()
        participant.last_name = data["last_name"].strip()
        participant.telegram = data.get("telegram", "").strip()
        participant.skill_level = data["skill_level"]
        participant.status = data["status"]
        participant.notes = data.get("notes", "").strip()
        return True, None

    def delete(self, participant_id: int) -> bool:
        before = len(self.state.participants)
        self.state.participants = [item for item in self.state.participants if item.id != participant_id]
        self.state.scores = [item for item in self.state.scores if item.participant_id != participant_id]
        return len(self.state.participants) < before

    def disqualify(self, participant_id: int) -> bool:
        participant = self.get_by_id(participant_id)
        if participant is None:
            return False
        participant.status = "Disqualified"
        participant.group_id = None
        return True

    def get_by_id(self, participant_id: int) -> Participant | None:
        for participant in self.state.participants:
            if participant.id == participant_id:
                return participant
        return None

    def _next_id(self) -> int:
        if not self.state.participants:
            return 1
        return max(item.id for item in self.state.participants) + 1
