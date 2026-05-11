"""Main application controller."""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from controllers.group_controller import GroupController
from controllers.participant_controller import ParticipantController
from controllers.round_controller import RoundController
from controllers.score_controller import ScoreController
from models.event_state import EventState
from repositories.json_repository import JsonRepository
from services.grouping_service import GroupingService
from services.localization_service import LocalizationService
from services.scoring_service import ScoringService
from services.theme_service import ThemeService
from services.validation_service import ValidationService
from utils.constants import (
    DEFAULT_DATA_PATH,
    DEFAULT_LANGUAGE,
    DEFAULT_THEME,
    PARTICIPANT_STATUSES,
    ROUND_DIFFICULTIES,
    ROUND_STATUSES,
    PENALTY_MAX,
    PENALTY_MIN,
    SCORE_MAX,
    SCORE_MIN,
    SKILL_LEVELS,
)
from views.app_view import AppView
from views.dialogs import ParticipantDialog, RoundDialog


class AppController:
    """Coordinates views, services and data controllers."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.repository = JsonRepository(DEFAULT_DATA_PATH)
        self.validator = ValidationService()
        self.grouping_service = GroupingService()
        self.scoring_service = ScoringService()
        self.theme_service = ThemeService()
        self.bootstrap_localization = LocalizationService(DEFAULT_LANGUAGE)

        self.state = self._load_initial_state()
        self.localization = LocalizationService(self.state.current_language)

        self.view = AppView(root, translator=self.localization.t)
        self.theme_service.apply_theme(self.root, self.state.current_theme)

        self.participant_controller = ParticipantController(self.state, self.validator)
        self.group_controller = GroupController(self.state, self.grouping_service)
        self.round_controller = RoundController(self.state, self.validator)
        self.score_controller = ScoreController(self.state, self.validator, self.scoring_service)

        self.current_file_path = DEFAULT_DATA_PATH

        self.score_round_map: dict[str, int] = {}
        self.score_participant_map: dict[str, int] = {}
        self.lb_round_map: dict[str, int | None] = {}
        self.theme_label_to_value: dict[str, str] = {}
        self.theme_value_to_label: dict[str, str] = {}
        self.participants_sort_column: str | None = None
        self.participants_sort_reverse: bool = False
        self.groups_sort_column: str | None = None
        self.groups_sort_reverse: bool = False
        self.rounds_sort_column: str | None = None
        self.rounds_sort_reverse: bool = False
        self.scores_sort_column: str | None = None
        self.scores_sort_reverse: bool = False

        self._bind_actions()
        self._apply_language(self.state.current_language)
        self._apply_theme(self.state.current_theme)
        self.refresh_all()

    def _load_initial_state(self) -> EventState:
        try:
            state = self.repository.load(DEFAULT_DATA_PATH)
        except ValueError:
            messagebox.showerror(
                self.bootstrap_localization.t("app.title"),
                self.bootstrap_localization.t("msg.bootstrap_corrupted"),
            )
            state = EventState()
            self.repository.save(state, DEFAULT_DATA_PATH)

        if state.current_language not in ("uk", "en"):
            state.current_language = DEFAULT_LANGUAGE
        if state.current_theme not in self.theme_service.get_theme_names():
            state.current_theme = DEFAULT_THEME
        return state

    def _bind_actions(self) -> None:
        self.view.participants_view.set_actions(
            on_add=self.on_add_participant,
            on_edit=self.on_edit_participant,
            on_delete=self.on_delete_participant,
            on_disqualify=self.on_disqualify_participant,
            on_search_or_filter=self.refresh_participants,
        )
        self.view.participants_view.set_sort_callback(self.on_participants_sort)

        self.view.groups_view.set_actions(
            on_generate=self.on_generate_groups,
            on_move=self.on_move_participant_group,
            on_select=self.on_group_row_selected,
            on_drag_move=self.on_drag_participant_group,
        )
        self.view.groups_view.set_sort_callback(self.on_groups_sort)

        self.view.rounds_view.set_actions(
            on_add=self.on_add_round,
            on_edit=self.on_edit_round,
            on_delete=self.on_delete_round,
            on_change_status=self.on_change_round_status,
        )
        self.view.rounds_view.set_sort_callback(self.on_rounds_sort)

        self.view.scores_view.set_actions(
            on_save=self.on_save_score,
            on_selection_changed=self.on_score_selection_changed,
            on_values_changed=self.on_score_values_changed,
        )
        self.view.scores_view.set_sort_callback(self.on_scores_sort)

        self.view.leaderboard_view.set_actions(
            on_refresh=self.refresh_leaderboard,
            on_mark_finalists=self.on_mark_finalists,
        )

        self.view.settings_view.set_actions(
            on_save=self.on_save_settings,
            on_theme_change=self.on_settings_theme_preview,
        )

        self.view.bind_shortcuts(
            on_save=self.save_event,
            on_open=self.open_event,
            on_new=self.new_event,
            on_delete_selected=self.delete_selected,
        )

    def _build_menu(self) -> None:
        theme_options = []
        self.theme_label_to_value = {}
        self.theme_value_to_label = {}
        for value in self.localization.enum_values("theme"):
            label = self.localization.enum_label("theme", value)
            theme_options.append((label, value))
            self.theme_label_to_value[label] = value
            self.theme_value_to_label[value] = label

        language_options = []
        for code in self.localization.enum_values("language"):
            label = self.localization.enum_label("language", code)
            language_options.append((label, code))

        self.view.build_menus(
            t=self.localization.t,
            callbacks={
                "new": self.new_event,
                "open": self.open_event,
                "save": self.save_event,
                "save_as": self.save_event_as,
                "exit": self.root.destroy,
                "about": self.show_about,
                "select_theme": self.on_select_theme_from_menu,
                "select_language": self.on_select_language_from_menu,
            },
            theme_options=theme_options,
            language_options=language_options,
            selected_theme=self.state.current_theme,
            selected_language=self.state.current_language,
        )

    def _apply_language(self, language_code: str) -> None:
        self.state.current_language = language_code
        self.localization.set_language(language_code)
        self.view.update_texts(self.localization.t)
        self._build_menu()
        self._refresh_setting_controls()
        self.view.settings_view.draw_preview(self.theme_service.get_theme(self.state.current_theme))

    def _apply_theme(self, theme_name: str) -> None:
        self.state.current_theme = theme_name
        palette = self.theme_service.apply_theme(self.root, theme_name)
        self.view.dashboard_view.apply_palette(palette)
        self.view.leaderboard_view.set_finalist_tag_colors(
            background=palette["finalist_bg"],
            foreground=palette["finalist_fg"],
        )
        self.view.settings_view.draw_preview(palette)
        self._refresh_setting_controls()

    def _refresh_setting_controls(self) -> None:
        language_options = [
            (code, self.localization.enum_label("language", code))
            for code in self.localization.enum_values("language")
        ]
        self.view.settings_view.set_language_options(language_options)
        self.view.settings_view.set_selected_language(self.state.current_language)

        theme_labels = [self.localization.enum_label("theme", value) for value in self.localization.enum_values("theme")]
        self.view.settings_view.set_theme_options(theme_labels)
        selected_theme_label = self.localization.enum_label("theme", self.state.current_theme)
        self.view.settings_view.set_selected_theme_label(selected_theme_label)

        self.view.participants_view.set_filter_values(
            level_values=[self.localization.enum_label("skill", value) for value in self.localization.enum_values("skill")],
            status_values=[self.localization.enum_label("participant_status", value) for value in self.localization.enum_values("participant_status")],
            all_label=self.localization.t("common.all"),
        )

        self.view.participants_view.set_context_labels(
            edit_label=self.localization.t("common.edit"),
            delete_label=self.localization.t("common.delete"),
            disqualify_label=self.localization.t("participants.disqualify"),
        )

        self.view.rounds_view.set_status_options(
            [self.localization.enum_label("round_status", value) for value in self.localization.enum_values("round_status")]
        )

        self._update_score_round_options()
        self._update_leaderboard_round_options()

    def refresh_all(self) -> None:
        self.refresh_participants()
        self.refresh_groups()
        self.refresh_rounds()
        self._update_score_round_options()
        self.refresh_score_participant_options()
        self.on_score_selection_changed()
        self.refresh_scores_table()
        self.refresh_leaderboard()
        self.refresh_dashboard()

    def refresh_dashboard(self) -> None:
        rounds_total = len(self.state.rounds)
        finished_rounds = sum(1 for item in self.state.rounds if item.status == "Finished")
        progress = (finished_rounds / rounds_total * 100) if rounds_total else 0

        metrics = {
            "total": len(self.state.participants),
            "active": sum(1 for item in self.state.participants if item.status == "Active"),
            "rounds": rounds_total,
            "finalists": sum(1 for item in self.state.participants if item.status == "Finalist"),
            "draft_rounds": sum(1 for item in self.state.rounds if item.status == "Draft"),
            "active_rounds": sum(1 for item in self.state.rounds if item.status == "Active"),
            "finished_rounds": finished_rounds,
            "disqualified": sum(1 for item in self.state.participants if item.status == "Disqualified"),
            "progress": progress,
        }
        self.view.dashboard_view.update_status_metrics(self.localization.t, metrics)

    def refresh_participants(self) -> None:
        query, level_label, status_label, active_only = self.view.participants_view.get_filters()
        all_label = self.localization.t("common.all")

        level_filter = None if level_label == all_label else self.localization.label_to_value("skill", level_label)
        status_filter = None if status_label == all_label else self.localization.label_to_value("participant_status", status_label)
        if active_only:
            status_filter = "Active"

        participants = self.participant_controller.list_filtered(query=query, level=level_filter, status=status_filter)
        if self.participants_sort_column:
            participants = sorted(
                participants,
                key=self._participant_sort_key,
                reverse=self.participants_sort_reverse,
            )

        rows = []
        for participant in participants:
            rows.append(
                {
                    "id": participant.id,
                    "first_name": participant.first_name,
                    "last_name": participant.last_name,
                    "telegram": participant.telegram,
                    "level": self.localization.enum_label("skill", participant.skill_level),
                    "status": self.localization.enum_label("participant_status", participant.status),
                    "group": participant.group_id if participant.group_id is not None else "-",
                    "notes": participant.notes,
                }
            )
        self.view.participants_view.populate(rows)

    def on_participants_sort(self, column: str) -> None:
        if self.participants_sort_column == column:
            self.participants_sort_reverse = not self.participants_sort_reverse
        else:
            self.participants_sort_column = column
            self.participants_sort_reverse = False
        self.refresh_participants()

    def _participant_sort_key(self, participant) -> tuple:
        column = self.participants_sort_column
        if column == "id":
            return (participant.id,)
        if column == "first_name":
            return (participant.first_name.lower(), participant.id)
        if column == "last_name":
            return (participant.last_name.lower(), participant.id)
        if column == "telegram":
            return (participant.telegram.lower(), participant.id)
        if column == "level":
            try:
                index = SKILL_LEVELS.index(participant.skill_level)
            except ValueError:
                index = len(SKILL_LEVELS)
            return (index, participant.id)
        if column == "status":
            try:
                index = PARTICIPANT_STATUSES.index(participant.status)
            except ValueError:
                index = len(PARTICIPANT_STATUSES)
            return (index, participant.id)
        if column == "group":
            group = participant.group_id
            return (group is None, group if group is not None else 0, participant.id)
        if column == "notes":
            return (participant.notes.lower(), participant.id)
        return (participant.id,)

    def refresh_groups(self) -> None:
        rows = self.group_controller.rows()
        if self.groups_sort_column:
            rows = sorted(rows, key=self._group_sort_key, reverse=self.groups_sort_reverse)

        display_rows = []
        for row in rows:
            display_rows.append(
                {
                    "group_id": row["group_id"],
                    "participant_id": row["participant_id"],
                    "participant": row["participant"],
                    "level": self.localization.enum_label("skill", row["level"]),
                    "status": self.localization.enum_label("participant_status", row["status"]),
                }
            )
        self.view.groups_view.populate(display_rows)

        group_ids = self.group_controller.available_group_ids()
        self.view.groups_view.set_group_options(group_ids)

        stats = self.group_controller.stats()
        if not stats:
            self.view.groups_view.set_stats_text(f"{self.localization.t('groups.stats')}: -")
            return

        parts = []
        for group_id in sorted(stats):
            group_stats = stats[group_id]
            parts.append(
                self.localization.t(
                    "groups.stats_item",
                    group_id=group_id,
                    total=group_stats["total"],
                    active=group_stats["active"],
                )
            )
        self.view.groups_view.set_stats_text(f"{self.localization.t('groups.stats')}: " + " | ".join(parts))

    def on_groups_sort(self, column: str) -> None:
        if self.groups_sort_column == column:
            self.groups_sort_reverse = not self.groups_sort_reverse
        else:
            self.groups_sort_column = column
            self.groups_sort_reverse = False
        self.refresh_groups()

    def _group_sort_key(self, row: dict) -> tuple:
        column = self.groups_sort_column
        if column == "group":
            group = row["group_id"]
            return (group is None, group if group is not None else 0, row["participant_id"])
        if column == "pid":
            return (row["participant_id"],)
        if column == "participant":
            return (row["participant"].lower(), row["participant_id"])
        if column == "level":
            try:
                index = SKILL_LEVELS.index(row["level"])
            except ValueError:
                index = len(SKILL_LEVELS)
            return (index, row["participant_id"])
        if column == "status":
            try:
                index = PARTICIPANT_STATUSES.index(row["status"])
            except ValueError:
                index = len(PARTICIPANT_STATUSES)
            return (index, row["participant_id"])
        return (row["participant_id"],)

    def refresh_rounds(self) -> None:
        rounds = self.state.rounds
        if self.rounds_sort_column:
            rounds = sorted(
                rounds,
                key=self._round_sort_key,
                reverse=self.rounds_sort_reverse,
            )
        else:
            rounds = sorted(rounds, key=lambda item: item.id)

        rows = []
        for round_obj in rounds:
            rows.append(
                {
                    "id": round_obj.id,
                    "name": round_obj.name,
                    "difficulty": self.localization.enum_label("round_difficulty", round_obj.difficulty),
                    "duration": round_obj.duration_minutes,
                    "status": self.localization.enum_label("round_status", round_obj.status),
                    "description": round_obj.description,
                }
            )
        self.view.rounds_view.populate(rows)

    def on_rounds_sort(self, column: str) -> None:
        if self.rounds_sort_column == column:
            self.rounds_sort_reverse = not self.rounds_sort_reverse
        else:
            self.rounds_sort_column = column
            self.rounds_sort_reverse = False
        self.refresh_rounds()

    def _round_sort_key(self, round_obj) -> tuple:
        column = self.rounds_sort_column
        if column == "id":
            return (round_obj.id,)
        if column == "name":
            return (round_obj.name.lower(), round_obj.id)
        if column == "difficulty":
            try:
                index = ROUND_DIFFICULTIES.index(round_obj.difficulty)
            except ValueError:
                index = len(ROUND_DIFFICULTIES)
            return (index, round_obj.id)
        if column == "duration":
            return (round_obj.duration_minutes, round_obj.id)
        if column == "status":
            try:
                index = ROUND_STATUSES.index(round_obj.status)
            except ValueError:
                index = len(ROUND_STATUSES)
            return (index, round_obj.id)
        if column == "description":
            return (round_obj.description.lower(), round_obj.id)
        return (round_obj.id,)

    def _update_score_round_options(self) -> None:
        options = []
        self.score_round_map.clear()
        for round_obj in sorted(self.state.rounds, key=lambda item: item.id):
            label = f"[{round_obj.id}] {round_obj.name}"
            options.append(label)
            self.score_round_map[label] = round_obj.id
        self.view.scores_view.set_round_options(options)

    def refresh_score_participant_options(self) -> None:
        options = []
        self.score_participant_map.clear()
        for participant in sorted(self.state.participants, key=lambda item: (item.last_name.lower(), item.first_name.lower())):
            label = f"[{participant.id}] {participant.full_name}"
            options.append(label)
            self.score_participant_map[label] = participant.id
        self.view.scores_view.set_participant_options(options)

    def refresh_scores_table(self) -> None:
        grouped: dict[int, dict] = {}
        for score in self.state.scores:
            participant_id = score.participant_id
            if participant_id not in grouped:
                grouped[participant_id] = {
                    "participant_id": participant_id,
                    "id": "Σ",
                    "round": self.localization.t("scores.all_rounds"),
                    "participant": self.score_controller.participant_name(participant_id),
                    "total": 0,
                    "penalty": 0,
                    "comment": "",
                    "round_count": 0,
                    "first_score_id": score.id,
                    "children": [],
                }

            summary = grouped[participant_id]
            summary["total"] += score.total_score
            summary["penalty"] += score.penalty
            summary["round_count"] += 1
            summary["first_score_id"] = min(summary["first_score_id"], score.id)

            summary["children"].append(
                {
                    "id": score.id,
                    "round": self.score_controller.round_name(score.round_id),
                    "round_id": score.round_id,
                    "participant": summary["participant"],
                    "total": score.total_score,
                    "penalty": score.penalty,
                    "comment": score.comment,
                }
            )

        rows = list(grouped.values())
        for row in rows:
            if row["round_count"] == 1 and row["children"]:
                row["comment"] = row["children"][0]["comment"]

            if self.scores_sort_column:
                row["children"] = sorted(
                    row["children"],
                    key=self._score_detail_sort_key,
                    reverse=self.scores_sort_reverse,
                )
            else:
                row["children"] = sorted(row["children"], key=lambda item: (item["round_id"], item["id"]))

        if self.scores_sort_column:
            rows = sorted(
                rows,
                key=self._score_summary_sort_key,
                reverse=self.scores_sort_reverse,
            )
        else:
            rows = sorted(rows, key=lambda item: (item["participant"].lower(), item["participant_id"]))

        self.view.scores_view.populate(rows)

    def on_scores_sort(self, column: str) -> None:
        if self.scores_sort_column == column:
            self.scores_sort_reverse = not self.scores_sort_reverse
        else:
            self.scores_sort_column = column
            self.scores_sort_reverse = False
        self.refresh_scores_table()

    def _score_summary_sort_key(self, summary: dict) -> tuple:
        column = self.scores_sort_column
        if column == "id":
            return (summary["first_score_id"], summary["participant_id"])
        if column == "round":
            return (summary["round_count"], summary["participant"].lower(), summary["participant_id"])
        if column == "participant":
            return (summary["participant"].lower(), summary["participant_id"])
        if column == "total":
            return (summary["total"], summary["participant"].lower())
        if column == "penalty":
            return (summary["penalty"], summary["participant"].lower())
        if column == "comment":
            return (summary["comment"].lower(), summary["participant"].lower())
        return (summary["participant"].lower(), summary["participant_id"])

    def _score_detail_sort_key(self, row: dict) -> tuple:
        column = self.scores_sort_column
        if column == "id":
            return (row["id"],)
        if column == "round":
            return (row["round"].lower(), row["id"])
        if column == "participant":
            return (row["participant"].lower(), row["id"])
        if column == "total":
            return (row["total"], row["id"])
        if column == "penalty":
            return (row["penalty"], row["id"])
        if column == "comment":
            return (row["comment"].lower(), row["id"])
        return (row["round_id"], row["id"])

    def _update_leaderboard_round_options(self) -> None:
        all_rounds_label = self.localization.t("leaderboard.all_rounds")
        options = [all_rounds_label]
        self.lb_round_map = {all_rounds_label: None}

        for round_obj in sorted(self.state.rounds, key=lambda item: item.id):
            label = f"[{round_obj.id}] {round_obj.name}"
            options.append(label)
            self.lb_round_map[label] = round_obj.id

        self.view.leaderboard_view.set_round_filter_options(options)

    def refresh_leaderboard(self) -> None:
        self._update_leaderboard_round_options()
        selected_label = self.view.leaderboard_view.get_selected_round_label()
        round_id = self.lb_round_map.get(selected_label)

        leaderboard_rows = self.score_controller.leaderboard(round_id=round_id)
        rows = []
        for row in leaderboard_rows:
            rows.append(
                {
                    "rank": row["rank"],
                    "participant_id": row["participant_id"],
                    "participant": row["name"],
                    "group": row["group_id"] if row["group_id"] is not None else "-",
                    "total": row["total"],
                    "status": self.localization.enum_label("participant_status", row["status"]),
                    "is_finalist": row["status"] == "Finalist",
                }
            )
        self.view.leaderboard_view.populate(rows)

    def on_add_participant(self) -> None:
        dialog = ParticipantDialog(self.root, self.localization, "dialog.participant.add")
        self.root.wait_window(dialog)
        if not dialog.result:
            return

        ok, error_key, _ = self.participant_controller.create(dialog.result)
        if not ok:
            self._show_error(error_key)
            return

        self.refresh_all()

    def on_edit_participant(self) -> None:
        participant_id = self.view.participants_view.get_selected_id()
        if participant_id is None:
            self._show_warning("msg.select_participant")
            return

        participant = self.participant_controller.get_by_id(participant_id)
        if participant is None:
            self._show_warning("msg.select_participant")
            return

        dialog = ParticipantDialog(
            self.root,
            self.localization,
            "dialog.participant.edit",
            initial={
                "first_name": participant.first_name,
                "last_name": participant.last_name,
                "telegram": participant.telegram,
                "skill_level": participant.skill_level,
                "status": participant.status,
                "notes": participant.notes,
            },
        )
        self.root.wait_window(dialog)
        if not dialog.result:
            return

        ok, error_key = self.participant_controller.update(participant_id, dialog.result)
        if not ok:
            self._show_error(error_key)
            return
        self.refresh_all()

    def on_delete_participant(self) -> None:
        participant_id = self.view.participants_view.get_selected_id()
        if participant_id is None:
            self._show_warning("msg.select_participant")
            return
        if not messagebox.askyesno(self._dialog_title(), self.localization.t("msg.confirm_delete")):
            return
        self.participant_controller.delete(participant_id)
        self.refresh_all()

    def on_disqualify_participant(self) -> None:
        participant_id = self.view.participants_view.get_selected_id()
        if participant_id is None:
            self._show_warning("msg.select_participant")
            return
        self.participant_controller.disqualify(participant_id)
        self.refresh_all()

    def on_generate_groups(self) -> None:
        count = self.group_controller.generate_groups()
        if count == 0:
            self._show_warning("msg.no_active")
        else:
            messagebox.showinfo(self._dialog_title(), self.localization.t("msg.groups_generated", count=count))
        self.refresh_all()

    def on_group_row_selected(self) -> None:
        participant_id = self.view.groups_view.get_selected_participant_id()
        if participant_id is None:
            self.view.groups_view.set_selected_participant_text("-")
            return
        participant = self.participant_controller.get_by_id(participant_id)
        if participant is None:
            self.view.groups_view.set_selected_participant_text("-")
            return
        self.view.groups_view.set_selected_participant_text(f"[{participant.id}] {participant.full_name}")

    def on_move_participant_group(self) -> None:
        participant_id = self.view.groups_view.get_selected_participant_id()
        if participant_id is None:
            self._show_warning("msg.select_participant")
            return

        target_group_id = self.view.groups_view.get_target_group_id()
        if target_group_id is None:
            self._show_warning("msg.select_item")
            return

        moved = self.group_controller.move_participant(participant_id, target_group_id)
        if moved:
            messagebox.showinfo(self._dialog_title(), self.localization.t("msg.moved", group_id=target_group_id))
            self.refresh_all()

    def on_drag_participant_group(self, participant_id: int, target_group_id: int) -> None:
        moved = self.group_controller.move_participant(participant_id, target_group_id)
        if moved:
            self.refresh_all()

    def on_add_round(self) -> None:
        dialog = RoundDialog(self.root, self.localization, "dialog.round.add")
        self.root.wait_window(dialog)
        if not dialog.result:
            return

        ok, error_key, _ = self.round_controller.create(dialog.result)
        if not ok:
            self._show_error(error_key)
            return
        self.refresh_all()

    def on_edit_round(self) -> None:
        round_id = self.view.rounds_view.get_selected_id()
        if round_id is None:
            self._show_warning("msg.select_round")
            return

        round_obj = self.round_controller.get_by_id(round_id)
        if round_obj is None:
            self._show_warning("msg.select_round")
            return

        dialog = RoundDialog(
            self.root,
            self.localization,
            "dialog.round.edit",
            initial={
                "name": round_obj.name,
                "difficulty": round_obj.difficulty,
                "duration_minutes": round_obj.duration_minutes,
                "status": round_obj.status,
                "description": round_obj.description,
            },
        )
        self.root.wait_window(dialog)
        if not dialog.result:
            return

        ok, error_key = self.round_controller.update(round_id, dialog.result)
        if not ok:
            self._show_error(error_key)
            return
        self.refresh_all()

    def on_delete_round(self) -> None:
        round_id = self.view.rounds_view.get_selected_id()
        if round_id is None:
            self._show_warning("msg.select_round")
            return
        if not messagebox.askyesno(self._dialog_title(), self.localization.t("msg.confirm_delete")):
            return

        self.round_controller.delete(round_id)
        self.refresh_all()

    def on_change_round_status(self) -> None:
        round_id = self.view.rounds_view.get_selected_id()
        if round_id is None:
            self._show_warning("msg.select_round")
            return

        status_label = self.view.rounds_view.get_selected_status_label()
        status_value = self.localization.label_to_value("round_status", status_label)
        if self.round_controller.set_status(round_id, status_value):
            self.refresh_all()

    def on_score_values_changed(self) -> None:
        payload = self.view.scores_view.get_form_data()
        try:
            total = self.score_controller.calculate_total(payload)
        except Exception:
            total = 0
        self.view.scores_view.set_total(total)

    def on_score_selection_changed(self) -> None:
        payload = self.view.scores_view.get_form_data()
        round_id = self.score_round_map.get(payload.get("round_label", ""))
        participant_id = self.score_participant_map.get(payload.get("participant_label", ""))
        if not round_id or not participant_id:
            self.view.scores_view.set_form_values(None)
            return

        score = self.score_controller.get_score(participant_id=int(participant_id), round_id=int(round_id))
        if score is None:
            self.view.scores_view.set_form_values(None)
            return

        self.view.scores_view.set_form_values(
            {
                "visual_match": score.visual_match,
                "html_structure": score.html_structure,
                "css_quality": score.css_quality,
                "responsiveness": score.responsiveness,
                "speed": score.speed,
                "penalty": score.penalty,
                "comment": score.comment,
                "total_score": score.total_score,
            }
        )

    def on_save_score(self) -> None:
        payload = self.view.scores_view.get_form_data()
        payload["round_id"] = self.score_round_map.get(payload.get("round_label", ""))
        payload["participant_id"] = self.score_participant_map.get(payload.get("participant_label", ""))

        ok, error_key = self.score_controller.save_score(payload)
        if not ok:
            self._show_error(error_key)
            return

        messagebox.showinfo(self._dialog_title(), self.localization.t("msg.score_saved"))
        self.refresh_all()

    def on_mark_finalists(self) -> None:
        selected_label = self.view.leaderboard_view.get_selected_round_label()
        round_id = self.lb_round_map.get(selected_label)
        self.score_controller.mark_group_winners_as_finalists(round_id=round_id)
        messagebox.showinfo(self._dialog_title(), self.localization.t("msg.finalists_marked"))
        self.refresh_all()

    def on_save_settings(self) -> None:
        language_code = self.view.settings_view.get_selected_language()
        theme_label = self.view.settings_view.get_selected_theme_label()
        theme_value = self.localization.label_to_value("theme", theme_label)

        self._apply_language(language_code)
        self._apply_theme(theme_value)

        messagebox.showinfo(self._dialog_title(), self.localization.t("msg.settings_saved"))
        self.refresh_all()

    def on_settings_theme_preview(self) -> None:
        theme_label = self.view.settings_view.get_selected_theme_label()
        theme_value = self.localization.label_to_value("theme", theme_label)
        palette = self.theme_service.get_theme(theme_value)
        self.view.settings_view.draw_preview(palette)

    def on_select_theme_from_menu(self, theme_value: str) -> None:
        self._apply_theme(theme_value)
        self.refresh_all()

    def on_select_language_from_menu(self, language_code: str) -> None:
        self._apply_language(language_code)
        self.refresh_all()

    def show_about(self) -> None:
        messagebox.showinfo(self._dialog_title(), self.localization.t("msg.about"))

    def new_event(self) -> None:
        if not messagebox.askyesno(self._dialog_title(), self.localization.t("msg.confirm_new")):
            return

        self.state.participants.clear()
        self.state.rounds.clear()
        self.state.scores.clear()
        self.state.settings.clear()
        self.view.scores_view.clear_form()
        self.refresh_all()

    def open_event(self) -> None:
        path = filedialog.askopenfilename(
            title=self.localization.t("menu.open"),
            filetypes=[
                (self.localization.t("filetype.json"), "*.json"),
                (self.localization.t("filetype.all"), "*.*"),
            ],
            initialdir=os.path.dirname(self.current_file_path),
        )
        if not path:
            return

        try:
            new_state = self.repository.load(path)
        except ValueError:
            messagebox.showerror(self._dialog_title(), self.localization.t("msg.load_corrupted"))
            return

        self.state = new_state
        self.participant_controller.state = self.state
        self.group_controller.state = self.state
        self.round_controller.state = self.state
        self.score_controller.state = self.state

        if self.state.current_language not in ("uk", "en"):
            self.state.current_language = DEFAULT_LANGUAGE
        if self.state.current_theme not in self.theme_service.get_theme_names():
            self.state.current_theme = DEFAULT_THEME

        self.current_file_path = path

        self._apply_language(self.state.current_language)
        self._apply_theme(self.state.current_theme)
        self.refresh_all()

    def save_event(self) -> None:
        try:
            self.repository.save(self.state, self.current_file_path)
        except OSError:
            messagebox.showerror(self._dialog_title(), self.localization.t("error.file"))
            return
        messagebox.showinfo(self._dialog_title(), self.localization.t("msg.saved"))

    def save_event_as(self) -> None:
        path = filedialog.asksaveasfilename(
            title=self.localization.t("menu.save_as"),
            defaultextension=".json",
            filetypes=[
                (self.localization.t("filetype.json"), "*.json"),
                (self.localization.t("filetype.all"), "*.*"),
            ],
            initialdir=os.path.dirname(self.current_file_path),
            initialfile=os.path.basename(self.current_file_path),
        )
        if not path:
            return

        self.current_file_path = path
        self.save_event()

    def delete_selected(self) -> None:
        current_tab = self.view.notebook.index(self.view.notebook.select())
        if current_tab == 1:
            self.on_delete_participant()
        elif current_tab == 3:
            self.on_delete_round()

    def _show_warning(self, key: str) -> None:
        messagebox.showwarning(self._dialog_title(), self.localization.t(key))

    def _show_error(self, key: str | None) -> None:
        if key == "error.score_range":
            text = self.localization.t(key, min_value=SCORE_MIN, max_value=SCORE_MAX)
        elif key == "error.penalty_range":
            text = self.localization.t(key, min_value=PENALTY_MIN, max_value=PENALTY_MAX)
        else:
            text = self.localization.t(key or "error.validation")
        messagebox.showerror(self.localization.t("error.validation"), text)

    def _dialog_title(self) -> str:
        return self.localization.t("app.title")
