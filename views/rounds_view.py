"""Rounds tab view."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class RoundsView(ttk.Frame):
    """Displays competition rounds and status control."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, style="App.TFrame", padding=12)
        self.status_var = tk.StringVar()
        self._sort_callback = None
        self.columns = ("id", "name", "difficulty", "duration", "status", "description")
        self._build_layout()

    def _build_layout(self) -> None:
        top = ttk.Frame(self, style="TopBar.TFrame")
        top.pack(fill=tk.X, pady=(0, 12))

        self.add_button = ttk.Button(top, style="Accent.TButton")
        self.add_button.grid(row=0, column=0, padx=(0, 6))

        self.edit_button = ttk.Button(top)
        self.edit_button.grid(row=0, column=1, padx=(0, 6))

        self.delete_button = ttk.Button(top, style="Danger.TButton")
        self.delete_button.grid(row=0, column=2, padx=(0, 12))

        self.status_label = ttk.Label(top)
        self.status_label.grid(row=0, column=3, padx=(0, 8), sticky="w")

        self.status_combo = ttk.Combobox(top, textvariable=self.status_var, width=14, state="readonly")
        self.status_combo.grid(row=0, column=4, padx=(0, 6), sticky="w")

        self.status_button = ttk.Button(top)
        self.status_button.grid(row=0, column=5, sticky="w")

        table_frame = ttk.Frame(self, style="Panel.TFrame", padding=2)
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="headings", selectmode="browse")
        for col in self.columns:
            self.tree.heading(col, text="")

        self.tree.column("id", width=70, anchor="center")
        self.tree.column("name", width=200)
        self.tree.column("difficulty", width=130, anchor="center")
        self.tree.column("duration", width=130, anchor="center")
        self.tree.column("status", width=130, anchor="center")
        self.tree.column("description", width=420)

        y_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=y_scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def update_texts(self, t) -> None:
        self.add_button.configure(text=t("common.add"))
        self.edit_button.configure(text=t("common.edit"))
        self.delete_button.configure(text=t("common.delete"))
        self.status_label.configure(text=f"{t('rounds.status_change')}: ")
        self.status_button.configure(text=t("common.save"))

        headings = {
            "id": t("rounds.col.id"),
            "name": t("rounds.col.name"),
            "difficulty": t("rounds.col.difficulty"),
            "duration": t("rounds.col.duration"),
            "status": t("rounds.col.status"),
            "description": t("rounds.col.description"),
        }
        for key, value in headings.items():
            if self._sort_callback:
                self.tree.heading(key, text=value, command=lambda col=key: self._sort_callback(col))
            else:
                self.tree.heading(key, text=value)

    def set_actions(self, on_add, on_edit, on_delete, on_change_status) -> None:
        self.add_button.configure(command=on_add)
        self.edit_button.configure(command=on_edit)
        self.delete_button.configure(command=on_delete)
        self.status_button.configure(command=on_change_status)

    def set_sort_callback(self, callback) -> None:
        self._sort_callback = callback
        for column in self.columns:
            self.tree.heading(column, command=lambda col=column: callback(col))

    def set_status_options(self, options: list[str]) -> None:
        self.status_combo.configure(values=options)
        if options and self.status_var.get() not in options:
            self.status_var.set(options[0])

    def populate(self, rows: list[dict]) -> None:
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert(
                "",
                tk.END,
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["name"],
                    row["difficulty"],
                    row["duration"],
                    row["status"],
                    row["description"],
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

    def get_selected_status_label(self) -> str:
        return self.status_var.get().strip()
