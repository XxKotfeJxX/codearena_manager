"""Main application view and dashboard tab."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from utils.constants import MIN_HEIGHT, MIN_WIDTH, WINDOW_HEIGHT, WINDOW_WIDTH
from views.groups_view import GroupsView
from views.leaderboard_view import LeaderboardView
from views.participants_view import ParticipantsView
from views.rounds_view import RoundsView
from views.scores_view import ScoresView
from views.settings_view import SettingsView


class DashboardView(ttk.Frame):
    """Overview tab with cards, status metrics and progress bar."""

    def __init__(self, parent: ttk.Notebook) -> None:
        super().__init__(parent, style="App.TFrame", padding=16)
        self.card_titles: dict[str, ttk.Label] = {}
        self.card_values: dict[str, tk.StringVar] = {}
        self.card_meta: dict[str, ttk.Label] = {}
        self.status_labels: dict[str, ttk.Label] = {}
        self._accent_bars: list[tuple[tk.Frame, str]] = []
        self._loadout_chips: list[tuple[tk.Label, str]] = []

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_text_var = tk.StringVar(value="0%")
        self._palette: dict[str, str] = {
            "bg": "#070B18",
            "panel_alt": "#171D35",
            "surface": "#1A1730",
            "text": "#F3F5F7",
            "muted": "#A6AECB",
            "border": "#364067",
            "accent_text": "#06121F",
            "accent_cyan": "#42E8FF",
            "accent_lime": "#B7FF2A",
            "accent_magenta": "#FF4FD8",
            "accent_yellow": "#F3C548",
        }
        self._hero_badge_texts: dict[str, str] = {
            "live": "LIVE",
            "chaos": "CHAOS",
            "final": "FINAL ROUND · 15:00",
            "signal": "SIGNAL STABLE",
        }
        self._loadout_texts: dict[str, str] = {
            "html": "HTML",
            "css": "CSS",
            "js": "JS",
            "panic": "PANIC",
            "no_preview": "NO PREVIEW",
        }

        self._build_layout()

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(1, weight=1)

        hero_shell = ttk.Frame(self, style="Card.TFrame", padding=0)
        hero_shell.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=2, pady=(0, 12))

        self.hero_strip = tk.Frame(hero_shell, width=6, highlightthickness=0, bd=0)
        self.hero_strip.pack(side=tk.LEFT, fill=tk.Y)

        self.hero_body = ttk.Frame(hero_shell, style="Surface.TFrame", padding=(16, 14, 16, 12))
        self.hero_body.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.hero_body.grid_columnconfigure(0, weight=1)

        self.title_label = ttk.Label(self.hero_body, style="HeroTitle.TLabel")
        self.title_label.grid(row=0, column=0, sticky="w")

        self.subtitle_label = ttk.Label(self.hero_body, style="HeroSubtitle.TLabel")
        self.subtitle_label.grid(row=1, column=0, sticky="w", pady=(4, 8))

        self.hero_tech = ttk.Label(self.hero_body, style="HeroTech.TLabel")
        self.hero_tech.grid(row=2, column=0, sticky="w", pady=(0, 8))

        ttk.Frame(self.hero_body, style="Divider.TFrame", height=1).grid(row=3, column=0, sticky="ew", pady=(0, 10))

        self.hero_canvas = tk.Canvas(self.hero_body, height=94, highlightthickness=0, bd=0)
        self.hero_canvas.grid(row=4, column=0, sticky="ew")
        self.hero_canvas.bind("<Configure>", lambda _: self._draw_hero_canvas())

        self.badge_final = tk.Label(self.hero_body, bd=0, padx=10, pady=3, font=("Segoe UI Semibold", 8))
        self.badge_live = tk.Label(self.hero_body, bd=0, padx=10, pady=3, font=("Segoe UI Semibold", 8))
        self.badge_chaos = tk.Label(self.hero_body, bd=0, padx=10, pady=3, font=("Segoe UI Semibold", 8))
        self.badge_signal = tk.Label(self.hero_body, bd=0, padx=10, pady=3, font=("Consolas", 8))

        # Decorative floating badges only; main structure stays grid-based.
        self.badge_final.place(relx=1.0, x=-14, y=10, anchor="ne")
        self.badge_live.place(relx=1.0, x=-14, y=40, anchor="ne")
        self.badge_chaos.place(relx=1.0, x=-105, y=40, anchor="ne")
        self.badge_signal.place(relx=1.0, x=-14, rely=1.0, y=-14, anchor="se")

        left_panel = ttk.Frame(self, style="App.TFrame")
        left_panel.grid(row=1, column=0, sticky="nsew", padx=(2, 8))
        for i in range(4):
            left_panel.grid_columnconfigure(i, weight=1)

        self._create_metric_card(left_panel, "total", 0, 0, "accent_cyan")
        self._create_metric_card(left_panel, "active", 0, 1, "accent_lime")
        self._create_metric_card(left_panel, "rounds", 0, 2, "accent_magenta")
        self._create_metric_card(left_panel, "finalists", 0, 3, "accent_yellow")

        progress_card = ttk.Frame(left_panel, style="Card.TFrame", padding=0)
        progress_card.grid(row=1, column=0, columnspan=4, sticky="nsew", padx=4, pady=(8, 8))
        progress_strip = tk.Frame(progress_card, width=6, highlightthickness=0, bd=0)
        progress_strip.pack(side=tk.LEFT, fill=tk.Y)
        self._accent_bars.append((progress_strip, "accent_magenta"))

        progress_body = ttk.Frame(progress_card, style="Surface.TFrame", padding=(12, 10, 12, 10))
        progress_body.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.progress_label = ttk.Label(progress_body, style="Tech.TLabel")
        self.progress_label.pack(anchor="w", pady=(0, 6))

        self.progress_bar = ttk.Progressbar(progress_body, maximum=100, variable=self.progress_var)
        self.progress_bar.pack(fill=tk.X)

        self.progress_value = ttk.Label(progress_body, textvariable=self.progress_text_var, style="SurfaceMuted.TLabel")
        self.progress_value.pack(anchor="e", pady=(6, 0))

        status_card = ttk.Frame(left_panel, style="Card.TFrame", padding=0)
        status_card.grid(row=2, column=0, columnspan=4, sticky="nsew", padx=4, pady=(0, 0))
        status_strip = tk.Frame(status_card, width=6, highlightthickness=0, bd=0)
        status_strip.pack(side=tk.LEFT, fill=tk.Y)
        self._accent_bars.append((status_strip, "accent_cyan"))

        status_body = ttk.Frame(status_card, style="Surface.TFrame", padding=(12, 10, 12, 10))
        status_body.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.status_title = ttk.Label(status_body, style="Tech.TLabel")
        self.status_title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))

        for index, key in enumerate(["round_draft", "round_active", "round_finished", "disqualified"]):
            row = (index // 2) + 1
            column = index % 2
            label = ttk.Label(status_body, style="SurfaceMuted.TLabel")
            label.grid(row=row, column=column, sticky="w", padx=(0, 16), pady=3)
            self.status_labels[key] = label

        right_panel = ttk.Frame(self, style="App.TFrame")
        right_panel.grid(row=1, column=1, sticky="nsew", padx=(8, 2))
        right_panel.grid_columnconfigure(0, weight=1)

        warning_card = ttk.Frame(right_panel, style="Card.TFrame", padding=0)
        warning_card.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        warning_strip = tk.Frame(warning_card, width=6, highlightthickness=0, bd=0)
        warning_strip.pack(side=tk.LEFT, fill=tk.Y)
        self._accent_bars.append((warning_strip, "accent_yellow"))

        warning_body = ttk.Frame(warning_card, style="Surface.TFrame", padding=(12, 10, 12, 10))
        warning_body.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.warning_tag = ttk.Label(warning_body, style="Tech.TLabel")
        self.warning_tag.pack(anchor="w")
        self.warning_message = ttk.Label(warning_body, style="CardNote.TLabel", wraplength=320, justify="left")
        self.warning_message.pack(anchor="w", pady=(8, 0))

        loadout_card = ttk.Frame(right_panel, style="Card.TFrame", padding=0)
        loadout_card.grid(row=1, column=0, sticky="nsew")
        loadout_strip = tk.Frame(loadout_card, width=6, highlightthickness=0, bd=0)
        loadout_strip.pack(side=tk.LEFT, fill=tk.Y)
        self._accent_bars.append((loadout_strip, "accent_magenta"))

        loadout_body = ttk.Frame(loadout_card, style="Surface.TFrame", padding=(12, 10, 12, 10))
        loadout_body.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.loadout_tag = ttk.Label(loadout_body, style="Tech.TLabel")
        self.loadout_tag.pack(anchor="w", pady=(0, 8))

        self.chips_row = tk.Frame(loadout_body, highlightthickness=0, bd=0)
        self.chips_row.pack(fill=tk.X, pady=(2, 2))

        for key, accent_key in [
            ("html", "accent_cyan"),
            ("css", "accent_lime"),
            ("js", "accent_magenta"),
            ("panic", "accent_yellow"),
        ]:
            chip = tk.Label(self.chips_row, bd=0, padx=16, pady=8, font=("Consolas", 11, "bold"))
            chip.pack(side=tk.LEFT, padx=(0, 8), pady=(0, 8))
            self._loadout_chips.append((chip, accent_key))
            setattr(self, f"chip_{key}", chip)

        self.no_preview_chip = tk.Label(loadout_body, bd=0, padx=14, pady=7, font=("Consolas", 10))
        self.no_preview_chip.pack(anchor="w")

        self._apply_palette_to_dashboard()

    def update_texts(self, t) -> None:
        self.title_label.configure(text=t("dashboard.hero_title"))
        self.subtitle_label.configure(text=t("dashboard.hero_subtitle"))
        self.hero_tech.configure(text=t("dashboard.hero_tech"))

        self.card_titles["total"].configure(text=t("dashboard.total"))
        self.card_titles["active"].configure(text=t("dashboard.active"))
        self.card_titles["rounds"].configure(text=t("dashboard.rounds"))
        self.card_titles["finalists"].configure(text=t("dashboard.finalists"))

        self.status_title.configure(text=t("dashboard.tag.arena_status"))
        self.progress_label.configure(text=t("dashboard.progress"))
        self.warning_tag.configure(text=t("dashboard.tag.emergency_note"))
        self.warning_message.configure(text=t("dashboard.emergency_note_text"))
        self.loadout_tag.configure(text=t("dashboard.tag.loadout"))

        self._hero_badge_texts = {
            "final": t("dashboard.tag.final_round"),
            "live": t("dashboard.tag.live"),
            "chaos": t("dashboard.tag.chaos"),
            "signal": t("dashboard.tag.signal_stable"),
        }
        self._loadout_texts = {
            "html": t("dashboard.loadout.html"),
            "css": t("dashboard.loadout.css"),
            "js": t("dashboard.loadout.js"),
            "panic": t("dashboard.loadout.panic"),
            "no_preview": t("dashboard.tag.no_preview"),
        }

        self.badge_final.configure(text=self._hero_badge_texts["final"])
        self.badge_live.configure(text=self._hero_badge_texts["live"])
        self.badge_chaos.configure(text=self._hero_badge_texts["chaos"])
        self.badge_signal.configure(text=self._hero_badge_texts["signal"])

        self.chip_html.configure(text=self._loadout_texts["html"])
        self.chip_css.configure(text=self._loadout_texts["css"])
        self.chip_js.configure(text=self._loadout_texts["js"])
        self.chip_panic.configure(text=self._loadout_texts["panic"])
        self.no_preview_chip.configure(text=self._loadout_texts["no_preview"])
        self._draw_hero_canvas()

    def update_status_metrics(self, t, metrics: dict) -> None:
        self.card_values["total"].set(str(metrics.get("total", 0)))
        self.card_values["active"].set(str(metrics.get("active", 0)))
        self.card_values["rounds"].set(str(metrics.get("rounds", 0)))
        self.card_values["finalists"].set(str(metrics.get("finalists", 0)))

        self.card_meta["total"].configure(text=t("participants.col.status"))
        self.card_meta["active"].configure(text=t("enum.participant_status.Active"))
        self.card_meta["rounds"].configure(text=t("tabs.rounds"))
        self.card_meta["finalists"].configure(text=t("enum.participant_status.Finalist"))

        self.status_labels["round_draft"].configure(text=f"{t('dashboard.round_draft')}: {metrics.get('draft_rounds', 0)}")
        self.status_labels["round_active"].configure(text=f"{t('dashboard.round_active')}: {metrics.get('active_rounds', 0)}")
        self.status_labels["round_finished"].configure(text=f"{t('dashboard.round_finished')}: {metrics.get('finished_rounds', 0)}")
        self.status_labels["disqualified"].configure(text=f"{t('dashboard.disqualified')}: {metrics.get('disqualified', 0)}")

        progress = float(metrics.get("progress", 0))
        self.progress_var.set(progress)
        self.progress_text_var.set(f"{progress:.0f}%")

    def apply_palette(self, palette: dict) -> None:
        self._palette = palette
        self._apply_palette_to_dashboard()

    def _create_metric_card(self, parent: ttk.Frame, key: str, row: int, column: int, accent_key: str) -> None:
        card = ttk.Frame(parent, style="Card.TFrame", padding=0)
        card.grid(row=row, column=column, sticky="nsew", padx=4, pady=4)

        strip = tk.Frame(card, width=6, highlightthickness=0, bd=0)
        strip.pack(side=tk.LEFT, fill=tk.Y)
        self._accent_bars.append((strip, accent_key))

        body = ttk.Frame(card, style="Surface.TFrame", padding=(12, 10, 12, 10))
        body.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        title = ttk.Label(body, style="Tech.TLabel")
        title.pack(anchor="w")

        value_var = tk.StringVar(value="0")
        value = ttk.Label(body, textvariable=value_var, style="CardValue.TLabel")
        value.pack(anchor="w", pady=(6, 2))

        meta = ttk.Label(body, style="CardMeta.TLabel")
        meta.pack(anchor="w")

        self.card_titles[key] = title
        self.card_values[key] = value_var
        self.card_meta[key] = meta

    def _apply_palette_to_dashboard(self) -> None:
        p = self._palette
        fallback_accent = p.get("accent_cyan", p.get("accent", "#42E8FF"))
        for bar, accent_key in self._accent_bars:
            bar.configure(bg=p.get(accent_key, fallback_accent))

        self.hero_strip.configure(bg=p.get("accent_cyan", fallback_accent))
        self.chips_row.configure(bg=p["surface"])

        for chip, accent_key in self._loadout_chips:
            chip.configure(
                bg=p.get(accent_key, fallback_accent),
                fg=p["accent_text"],
                highlightthickness=1,
                highlightbackground=p["border"],
            )

        self.no_preview_chip.configure(
            bg=p["panel_alt"],
            fg=p["text"],
            highlightthickness=1,
            highlightbackground=p["border"],
        )

        self.badge_final.configure(bg=p["accent_magenta"], fg=p["accent_text"], highlightthickness=1, highlightbackground=p["border"])
        self.badge_live.configure(bg=p["accent_lime"], fg=p["accent_text"], highlightthickness=1, highlightbackground=p["border"])
        self.badge_chaos.configure(bg=p["accent_cyan"], fg=p["accent_text"], highlightthickness=1, highlightbackground=p["border"])
        self.badge_signal.configure(bg=p["panel_alt"], fg=p["text"], highlightthickness=1, highlightbackground=p["border"])

        self._draw_hero_canvas()

    def _draw_hero_canvas(self) -> None:
        p = self._palette
        w = max(self.hero_canvas.winfo_width(), 240)
        h = max(self.hero_canvas.winfo_height(), 84)
        c = self.hero_canvas
        c.delete("all")
        c.configure(bg=p["surface"])

        for x in range(0, w, 24):
            c.create_line(x, 0, x, h, fill=p["border"], width=1)
        for y in range(0, h, 18):
            c.create_line(0, y, w, y, fill=p["border"], width=1)

        c.create_rectangle(10, 10, w - 10, h - 10, outline=p["accent_cyan"], width=1)
        c.create_rectangle(24, 20, min(210, w - 20), 36, outline=p["accent_magenta"], width=1)
        c.create_rectangle(24, 44, min(170, w - 20), 60, outline=p["accent_lime"], width=1)
        c.create_line(w - 150, 18, w - 38, 18, fill=p["accent_yellow"], width=2)
        c.create_line(w - 150, 28, w - 62, 28, fill=p["accent_magenta"], width=2)
        c.create_line(w - 150, 38, w - 78, 38, fill=p["accent_cyan"], width=2)
        c.create_rectangle(w - 42, 10, w - 10, 42, outline=p["accent_lime"], width=1)

        c.create_text(30, h - 18, text=self._hero_badge_texts.get("signal", ""), anchor="w", fill=p["muted"], font=("Consolas", 8))


class AppView:
    """Main shell view with menu and tabbed notebook."""

    def __init__(self, root: tk.Tk, translator=None) -> None:
        self.root = root
        self._t = translator or (lambda key: key)
        self.root.title(self._t("app.title"))
        self.root.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")

        self.theme_menu_var = tk.StringVar()
        self.language_menu_var = tk.StringVar()

        self.menubar = tk.Menu(self.root)
        self.file_menu = tk.Menu(self.menubar, tearoff=False)
        self.view_menu = tk.Menu(self.menubar, tearoff=False)
        self.theme_menu = tk.Menu(self.view_menu, tearoff=False)
        self.language_menu = tk.Menu(self.view_menu, tearoff=False)
        self.help_menu = tk.Menu(self.menubar, tearoff=False)

        self.root.config(menu=self.menubar)

        self.main_container = ttk.Frame(self.root, style="App.TFrame", padding=12)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        notebook_shell = ttk.Frame(self.main_container, style="Card.TFrame", padding=2)
        notebook_shell.pack(fill=tk.BOTH, expand=True)

        self.notebook = ttk.Notebook(notebook_shell, takefocus=False)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        self.notebook.bind("<ButtonRelease-1>", lambda _: self.root.focus_set(), add="+")

        self.dashboard_view = DashboardView(self.notebook)
        self.participants_view = ParticipantsView(self.notebook)
        self.groups_view = GroupsView(self.notebook)
        self.rounds_view = RoundsView(self.notebook)
        self.scores_view = ScoresView(self.notebook)
        self.leaderboard_view = LeaderboardView(self.notebook)
        self.settings_view = SettingsView(self.notebook)

        self.notebook.add(self.dashboard_view, text=self._t("tabs.dashboard"))
        self.notebook.add(self.participants_view, text=self._t("tabs.participants"))
        self.notebook.add(self.groups_view, text=self._t("tabs.groups"))
        self.notebook.add(self.rounds_view, text=self._t("tabs.rounds"))
        self.notebook.add(self.scores_view, text=self._t("tabs.scores"))
        self.notebook.add(self.leaderboard_view, text=self._t("tabs.leaderboard"))
        self.notebook.add(self.settings_view, text=self._t("tabs.settings"))

        # Center only after the full UI (including menu/tabs) is built.
        self.root.after_idle(lambda: self._center_window(WINDOW_WIDTH, WINDOW_HEIGHT))

    def _center_window(self, width: int, height: int) -> None:
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x_offset = 0
        x = max((screen_width - width) // 2 + x_offset, 0)
        y_offset = 35
        y = max((screen_height - height) // 2 - y_offset, 0)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def bind_shortcuts(self, on_save, on_open, on_new, on_delete_selected) -> None:
        self.root.bind("<Control-s>", lambda _: on_save())
        self.root.bind("<Control-o>", lambda _: on_open())
        self.root.bind("<Control-n>", lambda _: on_new())
        self.root.bind("<Delete>", lambda _: on_delete_selected())

    def update_texts(self, t) -> None:
        self.root.title(t("app.title"))

        self.notebook.tab(0, text=t("tabs.dashboard"))
        self.notebook.tab(1, text=t("tabs.participants"))
        self.notebook.tab(2, text=t("tabs.groups"))
        self.notebook.tab(3, text=t("tabs.rounds"))
        self.notebook.tab(4, text=t("tabs.scores"))
        self.notebook.tab(5, text=t("tabs.leaderboard"))
        self.notebook.tab(6, text=t("tabs.settings"))

        self.dashboard_view.update_texts(t)
        self.participants_view.update_texts(t)
        self.groups_view.update_texts(t)
        self.rounds_view.update_texts(t)
        self.scores_view.update_texts(t)
        self.leaderboard_view.update_texts(t)
        self.settings_view.update_texts(t)

    def build_menus(
        self,
        t,
        callbacks: dict,
        theme_options: list[tuple[str, str]],
        language_options: list[tuple[str, str]],
        selected_theme: str,
        selected_language: str,
    ) -> None:
        self.menubar.delete(0, tk.END)
        self.file_menu = tk.Menu(self.menubar, tearoff=False)
        self.view_menu = tk.Menu(self.menubar, tearoff=False)
        self.help_menu = tk.Menu(self.menubar, tearoff=False)
        self.theme_menu = tk.Menu(self.view_menu, tearoff=False)
        self.language_menu = tk.Menu(self.view_menu, tearoff=False)

        self.file_menu.add_command(label=t("menu.new"), command=callbacks["new"])
        self.file_menu.add_command(label=t("menu.open"), command=callbacks["open"])
        self.file_menu.add_separator()
        self.file_menu.add_command(label=t("menu.save"), command=callbacks["save"])
        self.file_menu.add_command(label=t("menu.save_as"), command=callbacks["save_as"])
        self.file_menu.add_separator()
        self.file_menu.add_command(label=t("menu.exit"), command=callbacks["exit"])

        self.theme_menu_var.set(selected_theme)
        for label, value in theme_options:
            self.theme_menu.add_radiobutton(
                label=label,
                value=value,
                variable=self.theme_menu_var,
                command=lambda val=value: callbacks["select_theme"](val),
            )

        self.language_menu_var.set(selected_language)
        for label, value in language_options:
            self.language_menu.add_radiobutton(
                label=label,
                value=value,
                variable=self.language_menu_var,
                command=lambda val=value: callbacks["select_language"](val),
            )

        self.view_menu.add_cascade(label=t("menu.theme"), menu=self.theme_menu)
        self.view_menu.add_cascade(label=t("menu.language"), menu=self.language_menu)

        self.help_menu.add_command(label=t("menu.about"), command=callbacks["about"])

        self.menubar.add_cascade(label=t("menu.file"), menu=self.file_menu)
        self.menubar.add_cascade(label=t("menu.view"), menu=self.view_menu)
        self.menubar.add_cascade(label=t("menu.help"), menu=self.help_menu)

        self.root.configure(menu=self.menubar)
