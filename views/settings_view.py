"""Settings tab view."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class SettingsView(ttk.Frame):
    """Language and theme settings with color preview."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, style="App.TFrame", padding=16)

        self.language_var = tk.StringVar(value="uk")
        self.theme_var = tk.StringVar()
        self._language_buttons: list[ttk.Radiobutton] = []
        self.preview_panel_text = ""
        self.preview_accent_text = ""

        self._build_layout()

    def _build_layout(self) -> None:
        self.language_frame = ttk.LabelFrame(self, style="StatusCard.TLabelframe")
        self.language_frame.pack(fill=tk.X, pady=(0, 10))

        self.theme_frame = ttk.LabelFrame(self, style="StatusCard.TLabelframe")
        self.theme_frame.pack(fill=tk.X, pady=(0, 10))

        self.theme_combo = ttk.Combobox(self.theme_frame, textvariable=self.theme_var, width=26, state="readonly")
        self.theme_combo.pack(anchor="w", padx=10, pady=(8, 10))

        self.preview_frame = ttk.LabelFrame(self, style="StatusCard.TLabelframe")
        self.preview_frame.pack(fill=tk.X)

        self.preview_canvas = tk.Canvas(self.preview_frame, height=120, highlightthickness=0, bd=0)
        self.preview_canvas.pack(fill=tk.X, padx=10, pady=10)

        self.save_button = ttk.Button(self, style="Accent.TButton")
        self.save_button.pack(anchor="e", pady=(12, 0))

    def update_texts(self, t) -> None:
        self.language_frame.configure(text=t("settings.language"))
        self.theme_frame.configure(text=t("settings.theme"))
        self.preview_frame.configure(text=t("settings.preview"))
        self.save_button.configure(text=t("settings.save"))
        self.preview_panel_text = t("settings.preview_panel")
        self.preview_accent_text = t("settings.preview_accent")

    def set_language_options(self, options: list[tuple[str, str]]) -> None:
        for button in self._language_buttons:
            button.destroy()
        self._language_buttons.clear()

        for value, label in options:
            button = ttk.Radiobutton(
                self.language_frame,
                value=value,
                text=label,
                variable=self.language_var,
            )
            button.pack(side=tk.LEFT, padx=10, pady=(8, 10))
            self._language_buttons.append(button)

    def set_theme_options(self, options: list[str]) -> None:
        self.theme_combo.configure(values=options)
        if options and self.theme_var.get() not in options:
            self.theme_var.set(options[0])

    def set_actions(self, on_save, on_theme_change) -> None:
        self.save_button.configure(command=on_save)
        self.theme_combo.bind("<<ComboboxSelected>>", lambda _: on_theme_change())

    def get_selected_language(self) -> str:
        return self.language_var.get().strip()

    def get_selected_theme_label(self) -> str:
        return self.theme_var.get().strip()

    def set_selected_language(self, language_code: str) -> None:
        self.language_var.set(language_code)

    def set_selected_theme_label(self, theme_label: str) -> None:
        self.theme_var.set(theme_label)

    def draw_preview(self, palette: dict) -> None:
        self.preview_canvas.delete("all")
        width = max(self.preview_canvas.winfo_width(), 280)
        self.preview_canvas.configure(bg=palette["bg"])

        self.preview_canvas.create_rectangle(0, 0, width, 120, fill=palette["bg"], outline="")
        self.preview_canvas.create_rectangle(12, 14, width - 12, 106, fill=palette["surface"], outline=palette["panel"], width=2)
        self.preview_canvas.create_rectangle(26, 30, 130, 48, fill=palette["panel"], outline="")
        self.preview_canvas.create_rectangle(26, 56, 190, 80, fill=palette["accent"], outline="")
        self.preview_canvas.create_rectangle(196, 56, 250, 80, fill=palette["danger"], outline="")

        self.preview_canvas.create_text(30, 39, text=self.preview_panel_text, fill=palette["text"], anchor="w", font=("Segoe UI", 9, "bold"))
        self.preview_canvas.create_text(30, 68, text=self.preview_accent_text, fill=palette["accent_text"], anchor="w", font=("Segoe UI", 9, "bold"))
        self.preview_canvas.create_text(202, 68, text="!", fill=palette["accent_text"], anchor="w", font=("Segoe UI", 9, "bold"))
