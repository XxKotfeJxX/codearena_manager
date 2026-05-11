"""Group operations controller."""

from __future__ import annotations

from models.event_state import EventState
from services.grouping_service import GroupingService


class GroupController:
    """Coordinates group generation and participant movement."""

    def __init__(self, state: EventState, grouping_service: GroupingService) -> None:
        self.state = state
        self.grouping_service = grouping_service

    def generate_groups(self) -> int:
        return self.grouping_service.generate_groups(self.state.participants)

    def move_participant(self, participant_id: int, new_group_id: int) -> bool:
        return self.grouping_service.move_participant(self.state.participants, participant_id, new_group_id)

    def rows(self) -> list[dict]:
        rows = []
        for participant in sorted(self.state.participants, key=lambda item: (item.group_id or 999, item.last_name.lower(), item.first_name.lower())):
            rows.append(
                {
                    "group_id": participant.group_id,
                    "participant_id": participant.id,
                    "participant": participant.full_name,
                    "level": participant.skill_level,
                    "status": participant.status,
                }
            )
        return rows

    def stats(self) -> dict[int, dict[str, int]]:
        return self.grouping_service.build_group_stats(self.state.participants)

    def available_group_ids(self) -> list[int]:
        return self.grouping_service.available_group_ids(self.state.participants)
