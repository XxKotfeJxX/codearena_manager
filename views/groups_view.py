"""Groups tab view."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class GroupsView(ttk.Frame):
    """Shows generated groups and participant movement controls."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, style="App.TFrame", padding=12)
        self.target_group_var = tk.StringVar()
        self.selected_text_var = tk.StringVar(value="-")
        self._sort_callback = None
        self._drag_source_pid: int | None = None
        self._drag_source_group: int | None = None
        self._drag_source_name = ""
        self._drag_started = False
        self._drag_start = (0, 0)
        self._drag_ghost: tk.Toplevel | None = None

        self.columns = ("group", "pid", "participant", "level", "status")
        self._build_layout()

    def _build_layout(self) -> None:
        top = ttk.Frame(self, style="TopBar.TFrame")
        top.pack(fill=tk.X, pady=(0, 12))

        self.generate_button = ttk.Button(top, style="Accent.TButton")
        self.generate_button.pack(side=tk.LEFT)

        content = ttk.Frame(self, style="Panel.TFrame", padding=2)
        content.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(content, columns=self.columns, show="headings", selectmode="browse")
        for col in self.columns:
            self.tree.heading(col, text="")

        self.tree.column("group", width=80, anchor="center")
        self.tree.column("pid", width=110, anchor="center")
        self.tree.column("participant", width=230)
        self.tree.column("level", width=130, anchor="center")
        self.tree.column("status", width=130, anchor="center")

        y_scroll = ttk.Scrollbar(content, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=y_scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        bottom = ttk.Frame(self, style="TopBar.TFrame")
        bottom.pack(fill=tk.X, pady=(12, 0))

        self.selected_label = ttk.Label(bottom)
        self.selected_label.grid(row=0, column=0, sticky="w", padx=(0, 8))

        self.selected_value = ttk.Label(bottom, textvariable=self.selected_text_var, style="Muted.TLabel")
        self.selected_value.grid(row=0, column=1, sticky="w", padx=(0, 14))

        self.target_label = ttk.Label(bottom)
        self.target_label.grid(row=0, column=2, sticky="w", padx=(0, 8))

        self.target_combo = ttk.Combobox(bottom, textvariable=self.target_group_var, width=12, state="readonly")
        self.target_combo.grid(row=0, column=3, sticky="w", padx=(0, 8))

        self.move_button = ttk.Button(bottom)
        self.move_button.grid(row=0, column=4, sticky="w")

        self.stats_label = ttk.Label(self, style="Muted.TLabel")
        self.stats_label.pack(fill=tk.X, pady=(8, 0))

        self.drag_hint_label = ttk.Label(self, style="Muted.TLabel")
        self.drag_hint_label.pack(fill=tk.X, pady=(4, 0))

    def update_texts(self, t) -> None:
        self.generate_button.configure(text=t("common.generate"))
        self.selected_label.configure(text=t("groups.selected"))
        self.target_label.configure(text=t("groups.target"))
        self.move_button.configure(text=t("common.move"))
        self.drag_hint_label.configure(text=t("groups.drag_hint"))

        headings = {
            "group": t("groups.col.group"),
            "pid": t("groups.col.pid"),
            "participant": t("groups.col.participant"),
            "level": t("groups.col.level"),
            "status": t("groups.col.status"),
        }
        for key, value in headings.items():
            if self._sort_callback:
                self.tree.heading(key, text=value, command=lambda col=key: self._sort_callback(col))
            else:
                self.tree.heading(key, text=value)

    def set_actions(self, on_generate, on_move, on_select, on_drag_move) -> None:
        self.generate_button.configure(command=on_generate)
        self.move_button.configure(command=on_move)
        self.tree.bind("<<TreeviewSelect>>", lambda _: on_select())
        self.tree.bind("<ButtonPress-1>", self._on_drag_start, add="+")
        self.tree.bind("<B1-Motion>", self._on_drag_motion, add="+")
        self.tree.bind("<ButtonRelease-1>", lambda event: self._on_drag_release(event, on_drag_move), add="+")

    def set_sort_callback(self, callback) -> None:
        self._sort_callback = callback
        for column in self.columns:
            self.tree.heading(column, command=lambda col=column: callback(col))

    def populate(self, rows: list[dict]) -> None:
        self.tree.delete(*self.tree.get_children())
        for idx, row in enumerate(rows):
            iid = f"r{idx}"
            self.tree.insert(
                "",
                tk.END,
                iid=iid,
                values=(
                    row["group_id"] if row["group_id"] is not None else "-",
                    row["participant_id"],
                    row["participant"],
                    row["level"],
                    row["status"],
                ),
                tags=("nogroup",) if row["group_id"] is None else (),
            )

    def set_selected_participant_text(self, text: str) -> None:
        self.selected_text_var.set(text or "-")

    def set_group_options(self, group_ids: list[int]) -> None:
        values = [str(group_id) for group_id in group_ids]
        self.target_combo.configure(values=values)
        if values and self.target_group_var.get() not in values:
            self.target_group_var.set(values[0])

    def get_selected_participant_id(self) -> int | None:
        selected = self.tree.selection()
        if not selected:
            return None
        values = self.tree.item(selected[0], "values")
        if not values:
            return None
        try:
            return int(values[1])
        except (TypeError, ValueError):
            return None

    def get_target_group_id(self) -> int | None:
        value = self.target_group_var.get().strip()
        if not value:
            return None
        try:
            return int(value)
        except ValueError:
            return None

    def set_stats_text(self, text: str) -> None:
        self.stats_label.configure(text=text)

    def _on_drag_start(self, event) -> None:
        self._hide_drag_ghost()
        self._drag_source_pid = None
        self._drag_source_group = None
        self._drag_source_name = ""
        self._drag_started = False
        self._drag_start = (event.x, event.y)

        item_id = self.tree.identify_row(event.y)
        if not item_id:
            return
        values = self.tree.item(item_id, "values")
        if not values:
            return
        try:
            self._drag_source_pid = int(values[1])
        except (TypeError, ValueError):
            self._drag_source_pid = None
        try:
            self._drag_source_group = int(values[0])
        except (TypeError, ValueError):
            self._drag_source_group = None
        self._drag_source_name = str(values[2]).strip()

    def _on_drag_motion(self, event) -> None:
        if self._drag_source_pid is None:
            return
        if not self._drag_started:
            dx = abs(event.x - self._drag_start[0])
            dy = abs(event.y - self._drag_start[1])
            if dx + dy < 6:
                return
            self._drag_started = True
            self._show_drag_ghost(event.x_root, event.y_root)
        self.tree.configure(cursor="fleur")
        self._move_drag_ghost(event.x_root, event.y_root)

    def _on_drag_release(self, event, on_drag_move) -> None:
        self.tree.configure(cursor="")
        self._hide_drag_ghost()
        if not self._drag_started or self._drag_source_pid is None:
            self._reset_drag_state()
            return

        target_item = self.tree.identify_row(event.y)
        if not target_item:
            self._reset_drag_state()
            return

        target_group_id = self._row_group_id(target_item)
        if target_group_id is not None and target_group_id != self._drag_source_group:
            on_drag_move(self._drag_source_pid, target_group_id)
        self._reset_drag_state()

    def _row_group_id(self, item_id: str) -> int | None:
        values = self.tree.item(item_id, "values")
        if not values:
            return None
        try:
            return int(values[0])
        except (TypeError, ValueError):
            return None

    def _reset_drag_state(self) -> None:
        self._hide_drag_ghost()
        self._drag_source_pid = None
        self._drag_source_group = None
        self._drag_source_name = ""
        self._drag_started = False

    def _show_drag_ghost(self, root_x: int, root_y: int) -> None:
        if self._drag_ghost is not None:
            return

        style = ttk.Style(self)
        card_bg = style.lookup("Surface.TFrame", "background") or style.lookup(".", "background") or "#1A1730"
        text_fg = style.lookup("TLabel", "foreground") or "#F3F5F7"
        muted_fg = style.lookup("Muted.TLabel", "foreground") or text_fg
        border = style.lookup(".", "bordercolor") or card_bg
        accent = style.lookup("Accent.TButton", "background") or border

        ghost = tk.Toplevel(self)
        ghost.overrideredirect(True)
        ghost.attributes("-topmost", True)
        try:
            ghost.attributes("-alpha", 0.94)
        except tk.TclError:
            pass

        shell = tk.Frame(
            ghost,
            bg=card_bg,
            highlightthickness=1,
            highlightbackground=border,
            highlightcolor=border,
            bd=0,
        )
        shell.pack(fill=tk.BOTH, expand=True)

        strip = tk.Frame(shell, bg=accent, height=3, bd=0, highlightthickness=0)
        strip.pack(fill=tk.X)

        body = tk.Frame(shell, bg=card_bg, padx=10, pady=8, bd=0, highlightthickness=0)
        body.pack(fill=tk.BOTH, expand=True)

        group_text = self._drag_source_group if self._drag_source_group is not None else "-"
        title_text = self._drag_source_name or "Participant"
        meta_text = f"ID: {self._drag_source_pid}   Group: {group_text}"

        tk.Label(body, text=title_text, bg=card_bg, fg=text_fg, font=("Segoe UI Semibold", 10), anchor="w").pack(fill=tk.X)
        tk.Label(body, text=meta_text, bg=card_bg, fg=muted_fg, font=("Segoe UI", 9), anchor="w").pack(fill=tk.X, pady=(2, 0))

        self._drag_ghost = ghost
        self._move_drag_ghost(root_x, root_y)

    def _move_drag_ghost(self, root_x: int, root_y: int) -> None:
        if self._drag_ghost is None:
            return
        self._drag_ghost.geometry(f"+{root_x + 16}+{root_y + 16}")

    def _hide_drag_ghost(self) -> None:
        if self._drag_ghost is None:
            return
        try:
            self._drag_ghost.destroy()
        except tk.TclError:
            pass
        self._drag_ghost = None
