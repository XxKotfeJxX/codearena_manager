"""Score operations controller."""

from __future__ import annotations

from models.event_state import EventState
from models.participant import Participant
from models.score import Score
from services.scoring_service import ScoringService
from services.validation_service import ValidationService


class ScoreController:
    """Coordinates score creation, update and ranking queries."""

    def __init__(self, state: EventState, validator: ValidationService, scoring_service: ScoringService) -> None:
        self.state = state
        self.validator = validator
        self.scoring_service = scoring_service

    def calculate_total(self, values: dict) -> int:
        return self.scoring_service.calculate_total(
            int(values.get("visual_match", 0)),
            int(values.get("html_structure", 0)),
            int(values.get("css_quality", 0)),
            int(values.get("responsiveness", 0)),
            int(values.get("speed", 0)),
            int(values.get("penalty", 0)),
        )

    def save_score(self, data: dict) -> tuple[bool, str | None]:
        round_id = data.get("round_id")
        participant_id = data.get("participant_id")
        if not round_id or not participant_id:
            return False, "error.no_round_participant"

        ok, error_key = self.validator.validate_score_values(data)
        if not ok:
            return False, error_key

        total = self.calculate_total(data)
        score = self._find_existing(participant_id=int(participant_id), round_id=int(round_id))
        if score is None:
            score = Score(
                id=self._next_id(),
                participant_id=int(participant_id),
                round_id=int(round_id),
                visual_match=int(data["visual_match"]),
                html_structure=int(data["html_structure"]),
                css_quality=int(data["css_quality"]),
                responsiveness=int(data["responsiveness"]),
                speed=int(data["speed"]),
                penalty=int(data["penalty"]),
                total_score=total,
                comment=str(data.get("comment", "")).strip(),
            )
            self.state.scores.append(score)
        else:
            score.visual_match = int(data["visual_match"])
            score.html_structure = int(data["html_structure"])
            score.css_quality = int(data["css_quality"])
            score.responsiveness = int(data["responsiveness"])
            score.speed = int(data["speed"])
            score.penalty = int(data["penalty"])
            score.total_score = total
            score.comment = str(data.get("comment", "")).strip()
        return True, None

    def leaderboard(self, round_id: int | None = None) -> list[dict]:
        return self.scoring_service.build_leaderboard(self.state.participants, self.state.scores, round_id=round_id)

    def get_score(self, participant_id: int, round_id: int) -> Score | None:
        return self._find_existing(participant_id=participant_id, round_id=round_id)

    def mark_group_winners_as_finalists(self, round_id: int | None = None) -> int:
        winner_ids = self.scoring_service.pick_group_winners(self.state.participants, self.state.scores, round_id=round_id)
        changed = 0
        for participant in self.state.participants:
            if participant.id in winner_ids and participant.status != "Finalist":
                participant.status = "Finalist"
                changed += 1
        return changed

    def participant_name(self, participant_id: int) -> str:
        participant = self._participant_by_id(participant_id)
        return participant.full_name if participant else str(participant_id)

    def round_name(self, round_id: int) -> str:
        for round_obj in self.state.rounds:
            if round_obj.id == round_id:
                return round_obj.name
        return str(round_id)

    def _participant_by_id(self, participant_id: int) -> Participant | None:
        for participant in self.state.participants:
            if participant.id == participant_id:
                return participant
        return None

    def _find_existing(self, participant_id: int, round_id: int) -> Score | None:
        for score in self.state.scores:
            if score.participant_id == participant_id and score.round_id == round_id:
                return score
        return None

    def _next_id(self) -> int:
        if not self.state.scores:
            return 1
        return max(item.id for item in self.state.scores) + 1
