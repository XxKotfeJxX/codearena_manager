"""Scores tab view."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from utils.constants import PENALTY_MAX, SCORE_MAX


class ScoresView(ttk.Frame):
    """Allows entering criteria scores and lists saved score records."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, style="App.TFrame", padding=12)

        self.round_var = tk.StringVar()
        self.participant_var = tk.StringVar()
        self.comment_var = tk.StringVar()
        self.total_var = tk.StringVar(value="0")
        self.penalty_slider_var = tk.DoubleVar(value=0)
        self.penalty_slider_text_var = tk.StringVar(value="0")
        self._syncing_penalty = False

        self.score_vars = {
            "visual_match": tk.IntVar(value=0),
            "html_structure": tk.IntVar(value=0),
            "css_quality": tk.IntVar(value=0),
            "responsiveness": tk.IntVar(value=0),
            "speed": tk.IntVar(value=0),
            "penalty": tk.IntVar(value=0),
        }
        self._sort_callback = None

        self.columns = ("id", "participant", "total", "penalty", "comment")
        self._build_layout()

    def _build_layout(self) -> None:
        top = ttk.Frame(self, style="TopBar.TFrame")
        top.pack(fill=tk.X, pady=(0, 12))

        self.round_label = ttk.Label(top)
        self.round_label.grid(row=0, column=0, padx=(0, 8), sticky="w")

        self.round_combo = ttk.Combobox(top, textvariable=self.round_var, width=24, state="readonly")
        self.round_combo.grid(row=0, column=1, padx=(0, 16), sticky="w")

        self.participant_label = ttk.Label(top)
        self.participant_label.grid(row=0, column=2, padx=(0, 8), sticky="w")

        self.participant_combo = ttk.Combobox(top, textvariable=self.participant_var, width=26, state="readonly")
        self.participant_combo.grid(row=0, column=3, padx=(0, 16), sticky="w")

        form = ttk.LabelFrame(self, style="StatusCard.TLabelframe")
        form.pack(fill=tk.X, pady=(0, 10))
        form.grid_columnconfigure(1, weight=1)

        self.criteria_labels: dict[str, ttk.Label] = {}
        self.score_spins: dict[str, ttk.Spinbox] = {}
        validate_cmd = (self.register(self._validate_score_input), "%P")
        row_map = [
            "visual_match",
            "html_structure",
            "css_quality",
            "responsiveness",
            "speed",
            "penalty",
        ]

        for index, key in enumerate(row_map):
            label = ttk.Label(form)
            label.grid(row=index, column=0, padx=(10, 8), pady=4, sticky="w")
            self.criteria_labels[key] = label

            spin = ttk.Spinbox(
                form,
                from_=0,
                to=20,
                textvariable=self.score_vars[key],
                width=8,
                justify="center",
                validate="key",
                validatecommand=validate_cmd,
            )
            spin.grid(row=index, column=1, padx=(0, 8), pady=4, sticky="w")
            self.score_spins[key] = spin

        self.penalty_slider_label = ttk.Label(form)
        self.penalty_slider_label.grid(row=6, column=0, padx=(10, 8), pady=(2, 8), sticky="w")

        self.penalty_scale = ttk.Scale(
            form,
            from_=0,
            to=PENALTY_MAX,
            orient=tk.HORIZONTAL,
            variable=self.penalty_slider_var,
            command=self._on_penalty_slider_changed,
        )
        self.penalty_scale.grid(row=6, column=1, padx=(0, 8), pady=(2, 8), sticky="ew")

        self.penalty_scale_value = ttk.Label(form, textvariable=self.penalty_slider_text_var, style="Muted.TLabel")
        self.penalty_scale_value.grid(row=6, column=2, padx=(20, 8), pady=(2, 8), sticky="w")

        self.comment_label = ttk.Label(form)
        self.comment_label.grid(row=0, column=2, padx=(20, 8), pady=4, sticky="w")

        self.comment_entry = ttk.Entry(form, textvariable=self.comment_var, width=42)
        self.comment_entry.grid(row=1, column=2, padx=(20, 10), pady=4, sticky="w")

        self.total_label = ttk.Label(form)
        self.total_label.grid(row=3, column=2, padx=(20, 8), pady=(8, 4), sticky="w")

        self.total_value = ttk.Label(form, textvariable=self.total_var, style="CardValue.TLabel")
        self.total_value.grid(row=4, column=2, padx=(20, 8), pady=4, sticky="w")

        self.save_button = ttk.Button(form, style="Accent.TButton")
        self.save_button.grid(row=5, column=2, padx=(20, 8), pady=(10, 10), sticky="w")

        table_frame = ttk.Frame(self, style="Panel.TFrame", padding=2)
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="tree headings", selectmode="browse")
        for col in self.columns:
            self.tree.heading(col, text="")

        self.tree.heading("#0", text="")
        self.tree.column("#0", width=220, minwidth=180, anchor="w")
        self.tree.column("id", width=70, anchor="center")
        self.tree.column("participant", width=240)
        self.tree.column("total", width=110, anchor="center")
        self.tree.column("penalty", width=100, anchor="center")
        self.tree.column("comment", width=360)

        y_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=y_scroll.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.tag_configure("summary", font=("Segoe UI Semibold", 10))

    def update_texts(self, t) -> None:
        self.round_label.configure(text=f"{t('scores.round')}: ")
        self.participant_label.configure(text=f"{t('scores.participant')}: ")

        self.criteria_labels["visual_match"].configure(text=f"{t('scores.visual')}: ")
        self.criteria_labels["html_structure"].configure(text=f"{t('scores.html')}: ")
        self.criteria_labels["css_quality"].configure(text=f"{t('scores.css')}: ")
        self.criteria_labels["responsiveness"].configure(text=f"{t('scores.responsive')}: ")
        self.criteria_labels["speed"].configure(text=f"{t('scores.speed')}: ")
        self.criteria_labels["penalty"].configure(text=f"{t('scores.penalty')}: ")
        self.penalty_slider_label.configure(text=f"{t('scores.penalty_slider')}: ")

        self.comment_label.configure(text=f"{t('scores.comment')}: ")
        self.total_label.configure(text=f"{t('scores.total')}: ")
        self.save_button.configure(text=t("scores.save"))

        headings = {
            "id": t("scores.col.id"),
            "participant": t("scores.col.participant"),
            "total": t("scores.col.total"),
            "penalty": t("scores.col.penalty"),
            "comment": t("scores.col.comment"),
        }
        if self._sort_callback:
            self.tree.heading("#0", text=t("scores.col.round"), command=lambda: self._sort_callback("round"))
        else:
            self.tree.heading("#0", text=t("scores.col.round"))
        for key, value in headings.items():
            if self._sort_callback:
                self.tree.heading(key, text=value, command=lambda column=key: self._sort_callback(column))
            else:
                self.tree.heading(key, text=value)

    def set_actions(self, on_save, on_selection_changed, on_values_changed) -> None:
        self.save_button.configure(command=on_save)
        self.round_combo.bind("<<ComboboxSelected>>", lambda _: on_selection_changed())
        self.participant_combo.bind("<<ComboboxSelected>>", lambda _: on_selection_changed())
        for var in self.score_vars.values():
            var.trace_add("write", lambda *_: on_values_changed())
        self.score_vars["penalty"].trace_add("write", self._sync_penalty_slider)
        self._sync_penalty_slider()

    def set_sort_callback(self, callback) -> None:
        self._sort_callback = callback
        self.tree.heading("#0", command=lambda: callback("round"))
        for column in self.columns:
            self.tree.heading(column, command=lambda col=column: callback(col))

    def set_round_options(self, options: list[str]) -> None:
        self.round_combo.configure(values=options)
        if options and self.round_var.get() not in options:
            self.round_var.set(options[0])

    def set_participant_options(self, options: list[str]) -> None:
        self.participant_combo.configure(values=options)
        if options and self.participant_var.get() not in options:
            self.participant_var.set(options[0])

    def get_form_data(self) -> dict:
        payload = {
            "round_label": self.round_var.get(),
            "participant_label": self.participant_var.get(),
            "comment": self.comment_var.get().strip(),
        }
        for key, var in self.score_vars.items():
            try:
                payload[key] = var.get()
            except tk.TclError:
                payload[key] = ""
        return payload

    def set_total(self, total: int) -> None:
        self.total_var.set(str(total))

    def set_form_values(self, values: dict | None) -> None:
        if not values:
            for var in self.score_vars.values():
                var.set(0)
            self.comment_var.set("")
            self.total_var.set("0")
            self._sync_penalty_slider()
            return

        for key, var in self.score_vars.items():
            try:
                var.set(int(values.get(key, 0)))
            except (TypeError, ValueError, tk.TclError):
                var.set(0)

        self.comment_var.set(str(values.get("comment", "")).strip())
        try:
            self.total_var.set(str(int(values.get("total_score", 0))))
        except (TypeError, ValueError):
            self.total_var.set("0")
        self._sync_penalty_slider()

    def populate(self, rows: list[dict]) -> None:
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            children = row.get("children")
            if not children:
                self.tree.insert(
                    "",
                    tk.END,
                    iid=f"s_{row['id']}",
                    text=row["round"],
                    values=(
                        row["id"],
                        row["participant"],
                        row["total"],
                        row["penalty"],
                        row["comment"],
                    ),
                )
                continue

            parent_iid = f"p_{row['participant_id']}"
            self.tree.insert(
                "",
                tk.END,
                iid=parent_iid,
                text=row["round"],
                values=(
                    row["id"],
                    row["participant"],
                    row["total"],
                    row["penalty"],
                    row["comment"],
                ),
                open=False,
                tags=("summary",),
            )
            for child in children:
                self.tree.insert(
                    parent_iid,
                    tk.END,
                    iid=f"s_{child['id']}",
                    text=child["round"],
                    values=(
                        child["id"],
                        "",
                        child["total"],
                        child["penalty"],
                        child["comment"],
                    ),
                )

    def clear_form(self) -> None:
        for var in self.score_vars.values():
            var.set(0)
        self.comment_var.set("")
        self.total_var.set("0")
        self._sync_penalty_slider()

    def _validate_score_input(self, proposed: str) -> bool:
        if not proposed:
            return False
        if not proposed.isdigit():
            return False
        try:
            value = int(proposed)
        except ValueError:
            return False
        return 0 <= value <= max(SCORE_MAX, PENALTY_MAX)

    def _on_penalty_slider_changed(self, raw_value: str) -> None:
        if self._syncing_penalty:
            return
        try:
            value = int(round(float(raw_value)))
        except (TypeError, ValueError):
            return

        value = max(0, min(PENALTY_MAX, value))
        self._syncing_penalty = True
        self.score_vars["penalty"].set(value)
        self.penalty_slider_var.set(value)
        self.penalty_slider_text_var.set(str(value))
        self._syncing_penalty = False

    def _sync_penalty_slider(self, *_args) -> None:
        if self._syncing_penalty:
            return
        try:
            value = int(self.score_vars["penalty"].get())
        except (TypeError, ValueError, tk.TclError):
            value = 0

        value = max(0, min(PENALTY_MAX, value))
        self._syncing_penalty = True
        self.penalty_slider_var.set(value)
        self.penalty_slider_text_var.set(str(value))
        self._syncing_penalty = False
