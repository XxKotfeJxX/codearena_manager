"""Participants tab view."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class ParticipantsView(ttk.Frame):
    """Displays participant table and participant CRUD controls."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, style="App.TFrame", padding=12)
        self.search_var = tk.StringVar()
        self.level_var = tk.StringVar()
        self.status_var = tk.StringVar()
        self.active_only_var = tk.BooleanVar(value=False)
        self._sort_callback = None

        self.columns = (
            "id",
            "first_name",
            "last_name",
            "telegram",
            "level",
            "status",
            "group",
            "notes",
        )

        self._build_layout()

    def _build_layout(self) -> None:
        control_bar = ttk.Frame(self, style="TopBar.TFrame")
        control_bar.pack(fill=tk.X, pady=(0, 12))

        self.search_label = ttk.Label(control_bar)
        self.search_label.grid(row=0, column=0, padx=(0, 8), sticky="w")

        self.search_entry = ttk.Entry(control_bar, textvariable=self.search_var, width=28)
        self.search_entry.grid(row=0, column=1, padx=(0, 12), sticky="w")

        self.level_label = ttk.Label(control_bar)
        self.level_label.grid(row=0, column=2, padx=(0, 8), sticky="w")

        self.level_combo = ttk.Combobox(control_bar, textvariable=self.level_var, width=16, state="readonly")
        self.level_combo.grid(row=0, column=3, padx=(0, 12), sticky="w")

        self.status_label = ttk.Label(control_bar)
        self.status_label.grid(row=0, column=4, padx=(0, 8), sticky="w")

        self.status_combo = ttk.Combobox(control_bar, textvariable=self.status_var, width=16, state="readonly")
        self.status_combo.grid(row=0, column=5, padx=(0, 16), sticky="w")

        self.active_only_check = ttk.Checkbutton(control_bar, variable=self.active_only_var)
        self.active_only_check.grid(row=0, column=6, padx=(0, 16), sticky="w")

        self.add_button = ttk.Button(control_bar, style="Accent.TButton")
        self.add_button.grid(row=0, column=7, padx=(0, 6))

        self.edit_button = ttk.Button(control_bar)
        self.edit_button.grid(row=0, column=8, padx=(0, 6))

        self.delete_button = ttk.Button(control_bar, style="Danger.TButton")
        self.delete_button.grid(row=0, column=9)

        table_frame = ttk.Frame(self, style="Panel.TFrame", padding=2)
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="headings", selectmode="browse")
        for col in self.columns:
            self.tree.heading(col, text="")

        self.tree.column("id", width=60, anchor="center")
        self.tree.column("first_name", width=130)
        self.tree.column("last_name", width=130)
        self.tree.column("telegram", width=140)
        self.tree.column("level", width=120, anchor="center")
        self.tree.column("status", width=130, anchor="center")
        self.tree.column("group", width=80, anchor="center")
        self.tree.column("notes", width=320)

        y_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=y_scroll.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.context_menu = tk.Menu(self, tearoff=False)

    def update_texts(self, t) -> None:
        self.search_label.configure(text=f"{t('common.search')}:")
        self.level_label.configure(text=f"{t('participants.filter_level')}:")
        self.status_label.configure(text=f"{t('participants.filter_status')}:")
        self.active_only_check.configure(text=t("participants.only_active"))

        self.add_button.configure(text=t("common.add"))
        self.edit_button.configure(text=t("common.edit"))
        self.delete_button.configure(text=t("common.delete"))

        headings = {
            "id": t("participants.col.id"),
            "first_name": t("participants.col.first_name"),
            "last_name": t("participants.col.last_name"),
            "telegram": t("participants.col.telegram"),
            "level": t("participants.col.level"),
            "status": t("participants.col.status"),
            "group": t("participants.col.group"),
            "notes": t("participants.col.notes"),
        }
        for key, value in headings.items():
            if self._sort_callback:
                self.tree.heading(key, text=value, command=lambda column=key: self._sort_callback(column))
            else:
                self.tree.heading(key, text=value)

    def set_filter_values(self, level_values: list[str], status_values: list[str], all_label: str) -> None:
        level_options = [all_label] + level_values
        status_options = [all_label] + status_values
        self.level_combo.configure(values=level_options)
        self.status_combo.configure(values=status_options)
        if self.level_var.get() not in level_options:
            self.level_var.set(all_label)
        if self.status_var.get() not in status_options:
            self.status_var.set(all_label)

    def set_actions(
        self,
        on_add,
        on_edit,
        on_delete,
        on_disqualify,
        on_search_or_filter,
    ) -> None:
        self.add_button.configure(command=on_add)
        self.edit_button.configure(command=on_edit)
        self.delete_button.configure(command=on_delete)

        self.search_var.trace_add("write", lambda *_: on_search_or_filter())
        self.level_combo.bind("<<ComboboxSelected>>", lambda _: on_search_or_filter())
        self.status_combo.bind("<<ComboboxSelected>>", lambda _: on_search_or_filter())
        self.active_only_var.trace_add("write", lambda *_: on_search_or_filter())

        self.context_menu.delete(0, tk.END)
        self.context_menu.add_command(label="", command=on_edit)
        self.context_menu.add_command(label="", command=on_delete)
        self.context_menu.add_command(label="", command=on_disqualify)

        self.tree.bind("<Button-3>", self._show_context_menu)

    def set_sort_callback(self, callback) -> None:
        self._sort_callback = callback
        for column in self.columns:
            self.tree.heading(column, command=lambda col=column: callback(col))

    def set_context_labels(self, edit_label: str, delete_label: str, disqualify_label: str) -> None:
        self.context_menu.entryconfig(0, label=edit_label)
        self.context_menu.entryconfig(1, label=delete_label)
        self.context_menu.entryconfig(2, label=disqualify_label)

    def _show_context_menu(self, event) -> None:
        item_id = self.tree.identify_row(event.y)
        if item_id:
            self.tree.selection_set(item_id)
            self.context_menu.tk_popup(event.x_root, event.y_root)

    def populate(self, rows: list[dict]) -> None:
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert(
                "",
                tk.END,
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["first_name"],
                    row["last_name"],
                    row["telegram"],
                    row["level"],
                    row["status"],
                    row["group"],
                    row["notes"],
                ),
            )

    def get_selected_id(self) -> int | None:
        selected = self.tree.selection()
        if not selected:
            return None
        try:
            return int(selected[0])
        except ValueError:
            return None

    def get_filters(self) -> tuple[str, str, str, bool]:
        return self.search_var.get(), self.level_var.get(), self.status_var.get(), bool(self.active_only_var.get())
