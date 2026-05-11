"""Services for participant grouping logic."""

from __future__ import annotations

import math
import random
from collections import defaultdict

from models.participant import Participant


class GroupingService:
    """Generates groups and handles participant movement between groups."""

    def calculate_group_count(self, active_participants_count: int) -> int:
        if active_participants_count <= 0:
            return 0
        return max(1, round(math.sqrt(active_participants_count)))

    def generate_groups(self, participants: list[Participant]) -> int:
        active = [p for p in participants if p.status == "Active"]
        group_count = self.calculate_group_count(len(active))
        if group_count == 0:
            for participant in participants:
                participant.group_id = None
            return 0

        # Deterministic shuffle per generation keeps results fair and varied.
        shuffled = active[:]
        random.shuffle(shuffled)

        for index, participant in enumerate(shuffled):
            participant.group_id = (index % group_count) + 1

        # Non-active participants are not placed in active groups.
        for participant in participants:
            if participant.status != "Active":
                participant.group_id = None
        return group_count

    def move_participant(self, participants: list[Participant], participant_id: int, new_group_id: int) -> bool:
        for participant in participants:
            if participant.id == participant_id:
                participant.group_id = new_group_id
                return True
        return False

    def build_group_stats(self, participants: list[Participant]) -> dict[int, dict[str, int]]:
        stats: dict[int, dict[str, int]] = defaultdict(lambda: {"total": 0, "active": 0})
        for participant in participants:
            if participant.group_id is None:
                continue
            stats[participant.group_id]["total"] += 1
            if participant.status == "Active":
                stats[participant.group_id]["active"] += 1
        return dict(stats)

    def available_group_ids(self, participants: list[Participant]) -> list[int]:
        group_ids = sorted({p.group_id for p in participants if p.group_id is not None})
        return group_ids
