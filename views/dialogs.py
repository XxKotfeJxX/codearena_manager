"""Custom toplevel dialogs for participants and rounds."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


def _style_text_widget(container: tk.Misc, widget: tk.Text) -> None:
    """Apply theme-consistent colors to classic Tk Text widgets."""
    style = ttk.Style(container)
    bg = style.lookup("TEntry", "fieldbackground") or "#ffffff"
    fg = style.lookup("TEntry", "foreground") or "#111111"
    border = style.lookup(".", "bordercolor") or bg
    widget.configure(
        bg=bg,
        fg=fg,
        insertbackground=fg,
        highlightthickness=1,
        highlightbackground=border,
        highlightcolor=border,
        relief="flat",
    )


class ParticipantDialog(tk.Toplevel):
    """Dialog for creating or editing a participant."""

    def __init__(self, parent: tk.Misc, localization, title_key: str, initial: dict | None = None) -> None:
        super().__init__(parent)
        self.localization = localization
        self.result: dict | None = None
        self.initial = initial or {}

        self.title(localization.t(title_key))
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.configure(bg=parent.cget("bg"))

        self.first_name_var = tk.StringVar(value=self.initial.get("first_name", ""))
        self.last_name_var = tk.StringVar(value=self.initial.get("last_name", ""))
        self.telegram_var = tk.StringVar(value=self.initial.get("telegram", ""))
        self.skill_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self._build_layout()
        self._set_initial_values()
        self._center_over_parent(parent)

        self.bind("<Return>", lambda _: self._on_save())
        self.bind("<Escape>", lambda _: self.destroy())

    def _build_layout(self) -> None:
        content = ttk.Frame(self, padding=12, style="App.TFrame")
        content.pack(fill=tk.BOTH, expand=True)

        ttk.Label(content, text=self.localization.t("dialog.first_name")).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(content, textvariable=self.first_name_var, width=28).grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.last_name")).grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(content, textvariable=self.last_name_var, width=28).grid(row=1, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.telegram")).grid(row=2, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(content, textvariable=self.telegram_var, width=28).grid(row=2, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.skill")).grid(row=3, column=0, sticky="w", padx=(0, 8), pady=4)
        self.skill_combo = ttk.Combobox(content, textvariable=self.skill_var, state="readonly", width=26)
        self.skill_combo.grid(row=3, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.pstatus")).grid(row=4, column=0, sticky="w", padx=(0, 8), pady=4)
        self.status_combo = ttk.Combobox(content, textvariable=self.status_var, state="readonly", width=26)
        self.status_combo.grid(row=4, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.notes")).grid(row=5, column=0, sticky="nw", padx=(0, 8), pady=4)
        self.notes_text = tk.Text(content, width=30, height=4, wrap="word", relief="flat")
        _style_text_widget(self, self.notes_text)
        self.notes_text.grid(row=5, column=1, sticky="w", pady=4)
        self.notes_text.insert("1.0", self.initial.get("notes", ""))

        buttons = ttk.Frame(content, style="App.TFrame")
        buttons.grid(row=6, column=0, columnspan=2, sticky="e", pady=(12, 0))

        ttk.Button(buttons, text=self.localization.t("common.cancel"), command=self.destroy).pack(side=tk.RIGHT)
        ttk.Button(buttons, text=self.localization.t("common.save"), command=self._on_save, style="Accent.TButton").pack(side=tk.RIGHT, padx=(0, 8))

    def _set_initial_values(self) -> None:
        skill_values = self.localization.enum_values("skill")
        status_values = self.localization.enum_values("participant_status")

        skill_labels = [self.localization.enum_label("skill", value) for value in skill_values]
        status_labels = [self.localization.enum_label("participant_status", value) for value in status_values]

        self.skill_combo.configure(values=skill_labels)
        self.status_combo.configure(values=status_labels)

        initial_skill = self.initial.get("skill_level", skill_values[0])
        initial_status = self.initial.get("status", status_values[0])

        self.skill_var.set(self.localization.enum_label("skill", initial_skill))
        self.status_var.set(self.localization.enum_label("participant_status", initial_status))

    def _on_save(self) -> None:
        self.result = {
            "first_name": self.first_name_var.get().strip(),
            "last_name": self.last_name_var.get().strip(),
            "telegram": self.telegram_var.get().strip(),
            "skill_level": self.localization.label_to_value("skill", self.skill_var.get()),
            "status": self.localization.label_to_value("participant_status", self.status_var.get()),
            "notes": self.notes_text.get("1.0", tk.END).strip(),
        }
        self.destroy()

    def _center_over_parent(self, parent: tk.Misc) -> None:
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")


class RoundDialog(tk.Toplevel):
    """Dialog for creating or editing a competition round."""

    def __init__(self, parent: tk.Misc, localization, title_key: str, initial: dict | None = None) -> None:
        super().__init__(parent)
        self.localization = localization
        self.result: dict | None = None
        self.initial = initial or {}

        self.title(localization.t(title_key))
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.configure(bg=parent.cget("bg"))

        self.name_var = tk.StringVar(value=self.initial.get("name", ""))
        self.difficulty_var = tk.StringVar()
        self.duration_var = tk.StringVar(value=str(self.initial.get("duration_minutes", 30)))
        self.status_var = tk.StringVar()

        self._build_layout()
        self._set_initial_values()
        self._center_over_parent(parent)

        self.bind("<Return>", lambda _: self._on_save())
        self.bind("<Escape>", lambda _: self.destroy())

    def _build_layout(self) -> None:
        content = ttk.Frame(self, padding=12, style="App.TFrame")
        content.pack(fill=tk.BOTH, expand=True)

        ttk.Label(content, text=self.localization.t("dialog.round_name")).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(content, textvariable=self.name_var, width=30).grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.round_difficulty")).grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        self.difficulty_combo = ttk.Combobox(content, textvariable=self.difficulty_var, width=28, state="readonly")
        self.difficulty_combo.grid(row=1, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.round_duration")).grid(row=2, column=0, sticky="w", padx=(0, 8), pady=4)
        validate_cmd = (self.register(self._validate_duration_input), "%P")
        ttk.Spinbox(
            content,
            textvariable=self.duration_var,
            from_=5,
            to=240,
            width=10,
            validate="key",
            validatecommand=validate_cmd,
        ).grid(row=2, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.round_status")).grid(row=3, column=0, sticky="w", padx=(0, 8), pady=4)
        self.status_combo = ttk.Combobox(content, textvariable=self.status_var, width=28, state="readonly")
        self.status_combo.grid(row=3, column=1, sticky="w", pady=4)

        ttk.Label(content, text=self.localization.t("dialog.round_description")).grid(row=4, column=0, sticky="nw", padx=(0, 8), pady=4)
        self.description_text = tk.Text(content, width=33, height=5, wrap="word", relief="flat")
        _style_text_widget(self, self.description_text)
        self.description_text.grid(row=4, column=1, sticky="w", pady=4)
        self.description_text.insert("1.0", self.initial.get("description", ""))

        buttons = ttk.Frame(content, style="App.TFrame")
        buttons.grid(row=5, column=0, columnspan=2, sticky="e", pady=(12, 0))

        ttk.Button(buttons, text=self.localization.t("common.cancel"), command=self.destroy).pack(side=tk.RIGHT)
        ttk.Button(buttons, text=self.localization.t("common.save"), command=self._on_save, style="Accent.TButton").pack(side=tk.RIGHT, padx=(0, 8))

    def _set_initial_values(self) -> None:
        difficulty_values = self.localization.enum_values("round_difficulty")
        status_values = self.localization.enum_values("round_status")

        difficulty_labels = [self.localization.enum_label("round_difficulty", value) for value in difficulty_values]
        status_labels = [self.localization.enum_label("round_status", value) for value in status_values]

        self.difficulty_combo.configure(values=difficulty_labels)
        self.status_combo.configure(values=status_labels)

        initial_difficulty = self.initial.get("difficulty", difficulty_values[0])
        initial_status = self.initial.get("status", status_values[0])

        self.difficulty_var.set(self.localization.enum_label("round_difficulty", initial_difficulty))
        self.status_var.set(self.localization.enum_label("round_status", initial_status))

    def _on_save(self) -> None:
        self.result = {
            "name": self.name_var.get().strip(),
            "difficulty": self.localization.label_to_value("round_difficulty", self.difficulty_var.get()),
            "duration_minutes": self.duration_var.get().strip(),
            "status": self.localization.label_to_value("round_status", self.status_var.get()),
            "description": self.description_text.get("1.0", tk.END).strip(),
        }
        self.destroy()

    def _validate_duration_input(self, proposed: str) -> bool:
        if not proposed:
            return False
        if not proposed.isdigit():
            return False
        try:
            value = int(proposed)
        except ValueError:
            return False
        return 0 <= value <= 240

    def _center_over_parent(self, parent: tk.Misc) -> None:
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
