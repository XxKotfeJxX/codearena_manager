"""Theme definitions and ttk style application."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from utils.constants import DEFAULT_THEME, THEMES


class ThemeService:
    """Applies custom ttk styles for available themes."""

    def __init__(self) -> None:
        self.themes = self._build_themes()

    def get_theme_names(self) -> list[str]:
        return list(THEMES)

    def get_theme(self, theme_name: str) -> dict:
        return self.themes.get(theme_name, self.themes[DEFAULT_THEME])

    def apply_theme(self, root: tk.Misc, theme_name: str) -> dict:
        palette = self.get_theme(theme_name)
        style = ttk.Style(root)
        style.theme_use("clam")

        base_font = ("Segoe UI", 10)
        heading_font = ("Segoe UI Semibold", 10)
        title_font = ("Segoe UI Black", 28)
        section_font = ("Segoe UI Semibold", 12)
        subtitle_font = ("Segoe UI", 11)
        tech_font = ("Consolas", 8)
        card_value_font = ("Segoe UI Semibold", 24)

        root.configure(bg=palette["bg"])

        style.configure(
            ".",
            background=palette["bg"],
            foreground=palette["text"],
            fieldbackground=palette["input_bg"],
            bordercolor=palette["border"],
            lightcolor=palette["border"],
            darkcolor=palette["border"],
            font=base_font,
        )

        style.configure("App.TFrame", background=palette["bg"])
        style.configure("TopBar.TFrame", background=palette["bg"])
        style.configure("Panel.TFrame", background=palette["panel"])
        style.configure("PanelAlt.TFrame", background=palette["panel_alt"])
        style.configure("Surface.TFrame", background=palette["surface"])
        style.configure(
            "Card.TFrame",
            background=palette["surface"],
            borderwidth=1,
            relief="solid",
            bordercolor=palette["card_border"],
            lightcolor=palette["card_border"],
            darkcolor=palette["card_border"],
        )
        style.configure("CardAccent.TFrame", background=palette["accent"])
        style.configure("Divider.TFrame", background=palette["border"])
        style.configure("TagStrip.TFrame", background=palette["panel_alt"])

        style.configure("TLabel", background=palette["bg"], foreground=palette["text"], font=base_font)
        style.configure("Muted.TLabel", background=palette["bg"], foreground=palette["muted"], font=base_font)
        style.configure("Title.TLabel", background=palette["bg"], foreground=palette["text"], font=title_font)
        style.configure("Subtitle.TLabel", background=palette["bg"], foreground=palette["muted"], font=subtitle_font)
        style.configure("Section.TLabel", background=palette["bg"], foreground=palette["text"], font=section_font)
        style.configure("Tech.TLabel", background=palette["surface"], foreground=palette["muted"], font=tech_font)
        style.configure("SurfaceMuted.TLabel", background=palette["surface"], foreground=palette["muted"], font=base_font)
        style.configure("HeroTitle.TLabel", background=palette["surface"], foreground=palette["text"], font=("Segoe UI Black", 30))
        style.configure("HeroSubtitle.TLabel", background=palette["surface"], foreground=palette["muted"], font=subtitle_font)
        style.configure("HeroTech.TLabel", background=palette["surface"], foreground=palette["muted"], font=tech_font)
        style.configure("CardTitle.TLabel", background=palette["surface"], foreground=palette["muted"], font=heading_font)
        style.configure("CardValue.TLabel", background=palette["surface"], foreground=palette["accent"], font=card_value_font)
        style.configure("CardMeta.TLabel", background=palette["surface"], foreground=palette["muted"], font=("Segoe UI", 9))
        style.configure("CardNote.TLabel", background=palette["surface"], foreground=palette["text"], font=("Segoe UI Semibold", 10))

        style.configure(
            "TButton",
            background=palette["panel"],
            foreground=palette["text"],
            padding=(16, 9),
            borderwidth=1,
            relief="solid",
            bordercolor=palette["border"],
            lightcolor=palette["border"],
            darkcolor=palette["border"],
        )
        style.map(
            "TButton",
            background=[("active", palette["surface"]), ("pressed", palette["surface"])],
            foreground=[("disabled", palette["muted"])],
        )
        style.configure(
            "Accent.TButton",
            background=palette["accent"],
            foreground=palette["accent_text"],
            padding=(18, 9),
            borderwidth=1,
            relief="solid",
            bordercolor=palette["accent"],
            lightcolor=palette["accent"],
            darkcolor=palette["accent"],
        )
        style.map("Accent.TButton", background=[("active", palette["accent_hover"]), ("pressed", palette["accent_hover"])])
        style.configure(
            "Danger.TButton",
            background=palette["danger"],
            foreground=palette["accent_text"],
            padding=(18, 9),
            borderwidth=1,
            relief="solid",
            bordercolor=palette["danger"],
            lightcolor=palette["danger"],
            darkcolor=palette["danger"],
        )
        style.map("Danger.TButton", background=[("active", palette["danger_hover"]), ("pressed", palette["danger_hover"])])

        style.configure("TEntry", fieldbackground=palette["input_bg"], foreground=palette["text"], insertcolor=palette["text"])
        style.configure("TCombobox", fieldbackground=palette["input_bg"], foreground=palette["text"], arrowsize=14)
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", palette["input_bg"])],
            foreground=[("readonly", palette["text"])],
        )
        style.configure("TSpinbox", fieldbackground=palette["input_bg"], foreground=palette["text"])

        style.configure(
            "TNotebook",
            background=palette["bg"],
            borderwidth=0,
            tabmargins=(4, 8, 4, 0),
            focuscolor=palette["bg"],
            lightcolor=palette["bg"],
            darkcolor=palette["bg"],
        )
        style.configure(
            "TNotebook.Tab",
            background=palette["panel"],
            foreground=palette["muted"],
            padding=(18, 10),
            borderwidth=0,
            font=("Segoe UI Semibold", 10),
            focuscolor=palette["panel"],
            lightcolor=palette["border"],
            darkcolor=palette["border"],
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", palette["surface"]), ("active", palette["surface"])],
            foreground=[("selected", palette["text"]), ("active", palette["text"])],
        )

        style.configure(
            "Treeview",
            background=palette["surface"],
            fieldbackground=palette["surface"],
            foreground=palette["text"],
            rowheight=30,
            borderwidth=0,
        )
        style.map("Treeview", background=[("selected", palette["selection"])], foreground=[("selected", palette["selection_text"])])
        style.configure("Treeview.Heading", background=palette["panel"], foreground=palette["text"], relief="flat", font=heading_font)
        style.map("Treeview.Heading", background=[("active", palette["surface"])])

        style.configure("TScrollbar", background=palette["panel"], troughcolor=palette["bg"], borderwidth=0, arrowsize=12)
        style.configure("TProgressbar", troughcolor=palette["panel"], background=palette["accent"], borderwidth=0, thickness=16)

        style.configure("TLabelframe", background=palette["bg"], bordercolor=palette["border"], relief="solid", borderwidth=1)
        style.configure("TLabelframe.Label", background=palette["bg"], foreground=palette["text"], font=heading_font)
        style.configure("StatusCard.TLabelframe", background=palette["bg"], bordercolor=palette["card_border"], relief="solid", borderwidth=1)
        style.configure("StatusCard.TLabelframe.Label", background=palette["bg"], foreground=palette["text"], font=heading_font)

        style.configure("TRadiobutton", background=palette["bg"], foreground=palette["text"])
        style.configure("TCheckbutton", background=palette["bg"], foreground=palette["text"])

        return palette

    @staticmethod
    def _build_themes() -> dict[str, dict[str, str]]:
        return {
            "Dark Arena": {
                "bg": "#070B18",
                "panel": "#11152A",
                "panel_alt": "#171D35",
                "surface": "#1A1730",
                "surface_alt": "#241C42",
                "text": "#F3F5F7",
                "muted": "#A6AECB",
                "accent": "#42E8FF",
                "accent_hover": "#2FD3EC",
                "accent_text": "#06121F",
                "accent_lime": "#B7FF2A",
                "accent_cyan": "#42E8FF",
                "accent_magenta": "#FF4FD8",
                "accent_yellow": "#F3C548",
                "selection": "#FF4FD8",
                "selection_text": "#15071A",
                "danger": "#F3C548",
                "danger_hover": "#DEB23A",
                "border": "#364067",
                "card_border": "#364067",
                "input_bg": "#121731",
                "finalist_bg": "#2B2350",
                "finalist_fg": "#F3F5F7",
            },
            "Light Control": {
                "bg": "#eef3f8",
                "panel": "#dae5f0",
                "panel_alt": "#d0dff0",
                "surface": "#ffffff",
                "surface_alt": "#f6faff",
                "text": "#1a2430",
                "muted": "#607286",
                "accent": "#2578ff",
                "accent_hover": "#1462df",
                "accent_text": "#ffffff",
                "accent_lime": "#7caf1d",
                "accent_cyan": "#1e9cb5",
                "accent_magenta": "#cb3ca8",
                "accent_yellow": "#c59a20",
                "selection": "#5a94ff",
                "selection_text": "#ffffff",
                "danger": "#cc4f59",
                "danger_hover": "#b43f47",
                "border": "#c5d5e6",
                "card_border": "#ccd9e8",
                "input_bg": "#f7fbff",
                "finalist_bg": "#dce9ff",
                "finalist_fg": "#1a2430",
            },
            "Neon Chaos": {
                "bg": "#08090f",
                "panel": "#13182a",
                "panel_alt": "#1b2240",
                "surface": "#191f35",
                "surface_alt": "#26224a",
                "text": "#e7fffa",
                "muted": "#8a9ac7",
                "accent": "#00f7d2",
                "accent_hover": "#00d7b8",
                "accent_text": "#001115",
                "accent_lime": "#B7FF2A",
                "accent_cyan": "#42E8FF",
                "accent_magenta": "#FF4FD8",
                "accent_yellow": "#F3C548",
                "selection": "#ff4ec6",
                "selection_text": "#0e0310",
                "danger": "#ff4e74",
                "danger_hover": "#e43a60",
                "border": "#263052",
                "card_border": "#2f3e6a",
                "input_bg": "#11172b",
                "finalist_bg": "#283d7b",
                "finalist_fg": "#e7fffa",
            },
            "Academic Green": {
                "bg": "#f1f8f1",
                "panel": "#d8ead9",
                "panel_alt": "#cde3cf",
                "surface": "#ffffff",
                "surface_alt": "#f5fff6",
                "text": "#1f3526",
                "muted": "#5f7964",
                "accent": "#2f9d56",
                "accent_hover": "#248044",
                "accent_text": "#ffffff",
                "accent_lime": "#79b83a",
                "accent_cyan": "#2f9da2",
                "accent_magenta": "#b15ca3",
                "accent_yellow": "#c7a23c",
                "selection": "#64b987",
                "selection_text": "#ffffff",
                "danger": "#bd4d4d",
                "danger_hover": "#9f3d3d",
                "border": "#c2d8c6",
                "card_border": "#cbdfce",
                "input_bg": "#f7fff8",
                "finalist_bg": "#d8f0df",
                "finalist_fg": "#1f3526",
            },
        }
