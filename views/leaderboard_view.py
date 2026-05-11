"""Leaderboard tab view."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class LeaderboardView(ttk.Frame):
    """Displays ranking table and finalist actions."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, style="App.TFrame", padding=12)
        self.round_filter_var = tk.StringVar()
        self.columns = ("rank", "participant", "group", "total", "status")
        self._build_layout()

    def _build_layout(self) -> None:
        top = ttk.Frame(self, style="TopBar.TFrame")
        top.pack(fill=tk.X, pady=(0, 10))

        self.filter_label = ttk.Label(top)
        self.filter_label.grid(row=0, column=0, padx=(0, 8), sticky="w")

        self.round_filter_combo = ttk.Combobox(top, textvariable=self.round_filter_var, width=26, state="readonly")
        self.round_filter_combo.grid(row=0, column=1, padx=(0, 8), sticky="w")

        self.refresh_button = ttk.Button(top)
        self.refresh_button.grid(row=0, column=2, padx=(0, 8), sticky="w")

        self.finalists_button = ttk.Button(top, style="Accent.TButton")
        self.finalists_button.grid(row=0, column=3, sticky="w")

        table_frame = ttk.Frame(self, style="Panel.TFrame", padding=2)
        table_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(table_frame, columns=self.columns, show="headings", selectmode="browse")
        for col in self.columns:
            self.tree.heading(col, text="")

        self.tree.column("rank", width=90, anchor="center")
        self.tree.column("participant", width=280)
        self.tree.column("group", width=120, anchor="center")
        self.tree.column("total", width=120, anchor="center")
        self.tree.column("status", width=180, anchor="center")

        y_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=y_scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.tag_configure("finalist")

    def update_texts(self, t) -> None:
        self.filter_label.configure(text=f"{t('leaderboard.round_filter')}: ")
        self.refresh_button.configure(text=t("common.refresh"))
        self.finalists_button.configure(text=t("leaderboard.mark_finalists"))

        self.tree.heading("rank", text=t("leaderboard.col.rank"))
        self.tree.heading("participant", text=t("leaderboard.col.participant"))
        self.tree.heading("group", text=t("leaderboard.col.group"))
        self.tree.heading("total", text=t("leaderboard.col.total"))
        self.tree.heading("status", text=t("leaderboard.col.status"))

    def set_actions(self, on_refresh, on_mark_finalists) -> None:
        self.refresh_button.configure(command=on_refresh)
        self.finalists_button.configure(command=on_mark_finalists)
        self.round_filter_combo.bind("<<ComboboxSelected>>", lambda _: on_refresh())

    def set_round_filter_options(self, options: list[str]) -> None:
        self.round_filter_combo.configure(values=options)
        if options and self.round_filter_var.get() not in options:
            self.round_filter_var.set(options[0])

    def get_selected_round_label(self) -> str:
        return self.round_filter_var.get().strip()

    def set_finalist_tag_colors(self, background: str, foreground: str) -> None:
        self.tree.tag_configure("finalist", background=background, foreground=foreground)

    def populate(self, rows: list[dict]) -> None:
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            tags = ("finalist",) if row.get("is_finalist") else ()
            self.tree.insert(
                "",
                tk.END,
                iid=f"lb-{row['rank']}-{row['participant_id']}",
                values=(
                    row["rank"],
                    row["participant"],
                    row["group"],
                    row["total"],
                    row["status"],
                ),
                tags=tags,
            )
