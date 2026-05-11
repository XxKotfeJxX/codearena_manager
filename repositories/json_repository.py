"""JSON repository for event persistence."""

from __future__ import annotations

import json
import os

from models.event_state import EventState
from services.validation_service import ValidationService
from utils.constants import DEFAULT_DATA_PATH


class JsonRepository:
    """Handles load/save operations from a local JSON file."""

    def __init__(self, default_path: str = DEFAULT_DATA_PATH) -> None:
        self.default_path = default_path
        self.validator = ValidationService()

    def load(self, path: str | None = None) -> EventState:
        file_path = path or self.default_path
        if not os.path.exists(file_path):
            state = EventState()
            self.save(state, file_path)
            return state

        try:
            with open(file_path, "r", encoding="utf-8") as source:
                payload = json.load(source)
        except json.JSONDecodeError as exc:
            raise ValueError("invalid_json") from exc
        except OSError as exc:
            raise ValueError("file_error") from exc

        if not isinstance(payload, dict) or not self.validator.validate_state_payload(payload):
            raise ValueError("invalid_structure")

        try:
            return EventState.from_dict(payload)
        except Exception as exc:
            raise ValueError("invalid_structure") from exc

    def save(self, state: EventState, path: str | None = None) -> None:
        file_path = path or self.default_path
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        payload = state.to_dict()
        with open(file_path, "w", encoding="utf-8") as target:
            json.dump(payload, target, ensure_ascii=False, indent=2)
