"""Services for scoring and leaderboard logic."""

from __future__ import annotations

from collections import defaultdict

from models.participant import Participant
from models.score import Score


class ScoringService:
    """Calculates total score and ranking data."""

    @staticmethod
    def calculate_total(
        visual_match: int,
        html_structure: int,
        css_quality: int,
        responsiveness: int,
        speed: int,
        penalty: int,
    ) -> int:
        return visual_match + html_structure + css_quality + responsiveness + speed - penalty

    def totals_by_participant(self, scores: list[Score], round_id: int | None = None) -> dict[int, int]:
        totals = defaultdict(int)
        for score in scores:
            if round_id is not None and score.round_id != round_id:
                continue
            totals[score.participant_id] += score.total_score
        return dict(totals)

    def build_leaderboard(
        self,
        participants: list[Participant],
        scores: list[Score],
        round_id: int | None = None,
    ) -> list[dict]:
        totals = self.totals_by_participant(scores, round_id=round_id)
        rows = []
        for participant in participants:
            rows.append(
                {
                    "participant_id": participant.id,
                    "name": participant.full_name,
                    "group_id": participant.group_id,
                    "status": participant.status,
                    "total": totals.get(participant.id, 0),
                }
            )
        rows.sort(key=lambda item: (-item["total"], item["name"].lower(), item["participant_id"]))
        for index, row in enumerate(rows, start=1):
            row["rank"] = index
        return rows

    def pick_group_winners(
        self,
        participants: list[Participant],
        scores: list[Score],
        round_id: int | None = None,
    ) -> list[int]:
        leaderboard = self.build_leaderboard(participants, scores, round_id=round_id)
        winners: dict[int, int] = {}
        for row in leaderboard:
            group_id = row["group_id"]
            if group_id is None:
                continue
            if group_id not in winners:
                winners[group_id] = row["participant_id"]
        return list(winners.values())
