#!/usr/bin/env python3
"""Hybrid Setup Comparison Dashboard — public demonstration shell.

This application intentionally contains no trading, inference, execution,
model-loading, broker, terminal, or filesystem-publishing logic. All values
shown in the interface are deterministic synthetic demo data.
"""

from __future__ import annotations

import argparse
import math
import random
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Callable, Iterable

APP_TITLE = "Hybrid Setup Comparison Dashboard — Public Demo"
SYMBOLS = ("EURUSD", "GBPUSD", "USDJPY", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD", "XAUUSD")
TABS = (
    "Dashboard",
    "ML & Forecast",
    "Hybrid Charts (Legacy)",
    "Backtest",
    "Strong Setups",
    "Signal Settings",
    "Final Debug",
    "Hybrid (Setups + ML)",
)

BG = "#0b1020"
PANEL = "#11182a"
PANEL_2 = "#172033"
BORDER = "#263451"
TEXT = "#e6edf7"
MUTED = "#91a0b8"
ACCENT = "#55d6be"
ACCENT_2 = "#6ea8fe"
WARN = "#f7c948"
DANGER = "#ff7b86"
GOOD = "#69db7c"
GRID = "#263451"


@dataclass(frozen=True)
class SymbolSnapshot:
    symbol: str
    state: str
    score: float
    confidence: float
    spread: float
    latency_ms: int
    signal: str


def synthetic_snapshots(step: int = 0) -> list[SymbolSnapshot]:
    """Return deterministic, non-market demo values."""
    rows: list[SymbolSnapshot] = []
    for idx, symbol in enumerate(SYMBOLS):
        wave = math.sin((idx + 1) * 0.78 + step * 0.14)
        score = max(-1.0, min(1.0, wave * 0.82))
        confidence = 0.55 + abs(math.cos(idx * 0.61 + step * 0.09)) * 0.36
        signal = "BUY" if score > 0.34 else "SELL" if score < -0.34 else "WAIT"
        state = "READY" if idx not in (3, 6) or step % 7 else "SYNC"
        rows.append(
            SymbolSnapshot(
                symbol=symbol,
                state=state,
                score=score,
                confidence=min(confidence, 0.96),
                spread=round(0.7 + ((idx * 7 + step) % 9) * 0.16, 1),
                latency_ms=18 + ((idx * 13 + step * 3) % 44),
                signal=signal,
            )
        )
    return rows


class DemoApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1320x840")
        self.root.minsize(1040, 680)
        self.root.configure(bg=BG)
        self._step = 0
        self._after_id: str | None = None
        self._status = tk.StringVar(value="Public demo ready — all data is synthetic; live execution is unavailable.")
        self._profile = tk.StringVar(value="Safe Demo")
        self._render_dashboard = tk.BooleanVar(value=True)
        self._render_forecast = tk.BooleanVar(value=True)
        self._render_hybrid = tk.BooleanVar(value=True)
        self._setup_style()
        self._build_shell()
        self._refresh_all()
        self._schedule_tick()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _setup_style(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("Panel2.TFrame", background=PANEL_2)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Muted.TLabel", background=BG, foreground=MUTED)
        style.configure("Panel.TLabel", background=PANEL, foreground=TEXT)
        style.configure("PanelMuted.TLabel", background=PANEL, foreground=MUTED)
        style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Segoe UI Semibold", 18))
        style.configure("Section.TLabel", background=BG, foreground=TEXT, font=("Segoe UI Semibold", 12))
        style.configure("PanelSection.TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI Semibold", 11))
        style.configure("Badge.TLabel", background=ACCENT, foreground=BG, padding=(8, 3), font=("Segoe UI Semibold", 9))
        style.configure("WarnBadge.TLabel", background=WARN, foreground=BG, padding=(8, 3), font=("Segoe UI Semibold", 9))
        style.configure("TButton", background=PANEL_2, foreground=TEXT, bordercolor=BORDER, padding=(10, 6))
        style.map("TButton", background=[("active", "#22304b")], foreground=[("disabled", MUTED)])
        style.configure("Accent.TButton", background=ACCENT, foreground=BG, bordercolor=ACCENT, padding=(11, 7), font=("Segoe UI Semibold", 10))
        style.map("Accent.TButton", background=[("active", "#7be4d0")])
        style.configure("TCheckbutton", background=PANEL, foreground=TEXT)
        style.map("TCheckbutton", background=[("active", PANEL)])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED, padding=(12, 8), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", PANEL_2)], foreground=[("selected", TEXT)])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=28, bordercolor=BORDER)
        style.configure("Treeview.Heading", background=PANEL_2, foreground=TEXT, relief="flat", font=("Segoe UI Semibold", 9))
        style.map("Treeview", background=[("selected", "#29405f")])
        style.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2, foreground=TEXT, arrowcolor=TEXT)
        style.configure("TEntry", fieldbackground=PANEL_2, foreground=TEXT, insertcolor=TEXT)
        style.configure("Horizontal.TProgressbar", troughcolor=PANEL_2, background=ACCENT, bordercolor=PANEL_2, lightcolor=ACCENT, darkcolor=ACCENT)
        style.configure("TLabelframe", background=PANEL, foreground=TEXT, bordercolor=BORDER)
        style.configure("TLabelframe.Label", background=PANEL, foreground=TEXT, font=("Segoe UI Semibold", 10))

    def _build_shell(self) -> None:
        header = ttk.Frame(self.root, padding=(18, 14, 18, 10))
        header.pack(fill="x")
        title_area = ttk.Frame(header)
        title_area.pack(side="left", fill="x", expand=True)
        ttk.Label(title_area, text="Hybrid Setup Comparison Dashboard", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            title_area,
            text="Portfolio-safe public shell for comparing synthetic rule, ML and hybrid setup states",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        badges = ttk.Frame(header)
        badges.pack(side="right")
        ttk.Label(badges, text="PUBLIC DEMO", style="Badge.TLabel").pack(side="left", padx=4)
        ttk.Label(badges, text="SYNTHETIC DATA", style="WarnBadge.TLabel").pack(side="left", padx=4)

        topbar = ttk.Frame(self.root, style="Panel.TFrame", padding=(16, 9))
        topbar.pack(fill="x", padx=18, pady=(0, 10))
        ttk.Label(topbar, text="System", style="PanelMuted.TLabel").pack(side="left")
        ttk.Label(topbar, text="  8/8 Setup Lanes Ready", style="Panel.TLabel").pack(side="left")
        ttk.Separator(topbar, orient="vertical").pack(side="left", fill="y", padx=14)
        ttk.Label(topbar, text="Model Channels", style="PanelMuted.TLabel").pack(side="left")
        ttk.Label(topbar, text="  2/2 Synthetic", style="Panel.TLabel").pack(side="left")
        ttk.Separator(topbar, orient="vertical").pack(side="left", fill="y", padx=14)
        ttk.Label(topbar, text="Execution", style="PanelMuted.TLabel").pack(side="left")
        ttk.Label(topbar, text="  Disabled", style="Panel.TLabel").pack(side="left")
        ttk.Label(topbar, text="Profile", style="PanelMuted.TLabel").pack(side="right", padx=(12, 4))
        profile = ttk.Combobox(topbar, textvariable=self._profile, values=("Safe Demo", "Balanced Demo", "Research Demo"), width=18, state="readonly")
        profile.pack(side="right")
        profile.bind("<<ComboboxSelected>>", lambda _e: self._set_status(f"Demo profile changed to {self._profile.get()}; no runtime settings were published."))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=18)
        self.frames: dict[str, ttk.Frame] = {}
        for name in TABS:
            frame = ttk.Frame(self.notebook, padding=12)
            self.notebook.add(frame, text=name)
            self.frames[name] = frame

        self._build_dashboard(self.frames["Dashboard"])
        self._build_forecast(self.frames["ML & Forecast"])
        self._build_legacy(self.frames["Hybrid Charts (Legacy)"])
        self._build_backtest(self.frames["Backtest"])
        self._build_setups(self.frames["Strong Setups"])
        self._build_settings(self.frames["Signal Settings"])
        self._build_debug(self.frames["Final Debug"])
        self._build_hybrid(self.frames["Hybrid (Setups + ML)"])

        footer = ttk.Frame(self.root, style="Panel.TFrame", padding=(12, 7))
        footer.pack(fill="x", padx=18, pady=(10, 16))
        ttk.Label(footer, textvariable=self._status, style="PanelMuted.TLabel").pack(side="left", fill="x", expand=True)
        ttk.Label(footer, text="No network • No model loading • No broker connection", style="PanelMuted.TLabel").pack(side="right")

    def _card(self, parent: tk.Misc, title: str, value: str, detail: str, value_color: str = TEXT) -> tuple[ttk.Frame, ttk.Label, ttk.Label]:
        frame = ttk.Frame(parent, style="Panel.TFrame", padding=12)
        frame.configure(width=180, height=92)
        frame.pack_propagate(False)
        ttk.Label(frame, text=title, style="PanelMuted.TLabel").pack(anchor="w")
        value_label = tk.Label(frame, text=value, bg=PANEL, fg=value_color, font=("Segoe UI Semibold", 18), anchor="w")
        value_label.pack(fill="x", pady=(5, 1))
        detail_label = ttk.Label(frame, text=detail, style="PanelMuted.TLabel")
        detail_label.pack(anchor="w")
        return frame, value_label, detail_label

    def _section_header(self, parent: tk.Misc, title: str, subtitle: str | None = None) -> None:
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(0, 10))
        ttk.Label(row, text=title, style="Section.TLabel").pack(anchor="w")
        if subtitle:
            ttk.Label(row, text=subtitle, style="Muted.TLabel").pack(anchor="w", pady=(2, 0))

    def _symbol_selector(self, parent: tk.Misc, variable: tk.StringVar, on_change: Callable[[], None]) -> ttk.Frame:
        row = ttk.Frame(parent, style="Panel.TFrame", padding=8)
        ttk.Label(row, text="Symbol", style="PanelMuted.TLabel").pack(side="left", padx=(2, 8))
        cb = ttk.Combobox(row, textvariable=variable, values=SYMBOLS, width=12, state="readonly")
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda _e: on_change())
        ttk.Label(row, text="Selector is local to this chart tab", style="PanelMuted.TLabel").pack(side="left", padx=12)
        return row

    def _build_dashboard(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "Hybrid Comparison Dashboard", "Eight synthetic symbol/setup snapshots in one research view")
        self.dashboard_symbol = tk.StringVar(value="EURUSD")
        self._symbol_selector(frame, self.dashboard_symbol, self._draw_dashboard_chart).pack(fill="x", pady=(0, 10))

        metrics = ttk.Frame(frame)
        metrics.pack(fill="x")
        self.dashboard_cards: list[tuple[ttk.Label, ttk.Label]] = []
        specs = (
            ("Setup Lanes", "8 / 8", "Synthetic comparison lanes", GOOD),
            ("Model Channels", "2 / 2", "Synthetic forecast channels", ACCENT_2),
            ("UI Lag", "7.8 ms", "Bounded display channel", GOOD),
            ("Live Execution", "OFF", "Public shell hard-lock", WARN),
        )
        for col, spec in enumerate(specs):
            metrics.columnconfigure(col, weight=1)
            card, value_label, detail_label = self._card(metrics, *spec)
            card.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 5, 0 if col == 3 else 5))
            self.dashboard_cards.append((value_label, detail_label))

        body = ttk.PanedWindow(frame, orient="horizontal")
        body.pack(fill="both", expand=True, pady=(12, 0))
        left = ttk.Frame(body, style="Panel.TFrame", padding=10)
        right = ttk.Frame(body, style="Panel.TFrame", padding=10)
        body.add(left, weight=3)
        body.add(right, weight=2)

        ttk.Label(left, text="Symbol Monitor", style="PanelSection.TLabel").pack(anchor="w", pady=(0, 8))
        cols = ("symbol", "pipeline", "signal", "score", "confidence", "spread", "latency")
        self.dashboard_tree = ttk.Treeview(left, columns=cols, show="headings", height=10)
        widths = (95, 80, 75, 80, 95, 75, 80)
        for col, width in zip(cols, widths):
            self.dashboard_tree.heading(col, text=col.upper())
            self.dashboard_tree.column(col, width=width, anchor="center")
        self.dashboard_tree.pack(fill="both", expand=True)

        chart_header = ttk.Frame(right, style="Panel.TFrame")
        chart_header.pack(fill="x")
        ttk.Label(chart_header, text="Selected Symbol Snapshot", style="PanelSection.TLabel").pack(side="left")
        ttk.Checkbutton(chart_header, text="Render", variable=self._render_dashboard, command=self._draw_dashboard_chart).pack(side="right")
        self.dashboard_canvas = tk.Canvas(right, bg=PANEL, highlightthickness=0, height=280)
        self.dashboard_canvas.pack(fill="both", expand=True, pady=(8, 0))
        self.dashboard_canvas.bind("<Configure>", lambda _e: self._draw_dashboard_chart())

    def _build_forecast(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "ML & Forecast", "Synthetic model consensus and probability display")
        self.forecast_symbol = tk.StringVar(value="EURUSD")
        self._symbol_selector(frame, self.forecast_symbol, self._draw_forecast).pack(fill="x", pady=(0, 10))

        top = ttk.Frame(frame)
        top.pack(fill="x")
        self.forecast_labels: list[tk.Label] = []
        for col, (title, initial, detail, color) in enumerate((
            ("Classification", "BUY 0.68", "Synthetic probability", GOOD),
            ("Regression", "+0.31", "Normalized demo score", ACCENT_2),
            ("HTF Gate", "PASS", "Illustrative state", GOOD),
            ("Model Age", "14 s", "Synthetic freshness", TEXT),
        )):
            top.columnconfigure(col, weight=1)
            card, value_label, _ = self._card(top, title, initial, detail, color)
            card.grid(row=0, column=col, sticky="ew", padx=5)
            self.forecast_labels.append(value_label)

        body = ttk.PanedWindow(frame, orient="horizontal")
        body.pack(fill="both", expand=True, pady=(12, 0))
        chart_panel = ttk.Frame(body, style="Panel.TFrame", padding=10)
        info_panel = ttk.Frame(body, style="Panel.TFrame", padding=10)
        body.add(chart_panel, weight=3)
        body.add(info_panel, weight=1)
        row = ttk.Frame(chart_panel, style="Panel.TFrame")
        row.pack(fill="x")
        ttk.Label(row, text="Forecast Probability History", style="PanelSection.TLabel").pack(side="left")
        ttk.Checkbutton(row, text="Render", variable=self._render_forecast, command=self._draw_forecast).pack(side="right")
        self.forecast_canvas = tk.Canvas(chart_panel, bg=PANEL, highlightthickness=0, height=360)
        self.forecast_canvas.pack(fill="both", expand=True, pady=(8, 0))
        self.forecast_canvas.bind("<Configure>", lambda _e: self._draw_forecast())

        ttk.Label(info_panel, text="Model Comparison View", style="PanelSection.TLabel").pack(anchor="w")
        server_rows = (("Rule + Classifier", "EURUSD · GBPUSD · USDJPY · USDCHF"), ("Regressor + Gate", "USDCAD · AUDUSD · NZDUSD · XAUUSD"))
        for name, detail in server_rows:
            box = ttk.Frame(info_panel, style="Panel2.TFrame", padding=10)
            box.pack(fill="x", pady=(8, 0))
            ttk.Label(box, text=name, style="Panel.TLabel").pack(anchor="w")
            tk.Label(box, text="READY", bg=PANEL_2, fg=GOOD, font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=(4, 2))
            ttk.Label(box, text=detail, style="PanelMuted.TLabel", wraplength=250).pack(anchor="w")
        note = ttk.Frame(info_panel, style="Panel2.TFrame", padding=10)
        note.pack(fill="x", pady=(10, 0))
        ttk.Label(note, text="Public boundary", style="Panel.TLabel").pack(anchor="w")
        ttk.Label(note, text="No model files, preprocessing, feature lists or inference paths are included.", style="PanelMuted.TLabel", wraplength=250).pack(anchor="w", pady=(4, 0))

    def _build_legacy(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "Hybrid Charts (Legacy)", "A compatibility-style visual surface using synthetic component scores")
        self.legacy_symbol = tk.StringVar(value="EURUSD")
        self._symbol_selector(frame, self.legacy_symbol, self._draw_legacy).pack(fill="x", pady=(0, 10))
        body = ttk.PanedWindow(frame, orient="horizontal")
        body.pack(fill="both", expand=True)
        chart = ttk.Frame(body, style="Panel.TFrame", padding=10)
        controls = ttk.Frame(body, style="Panel.TFrame", padding=10)
        body.add(chart, weight=3)
        body.add(controls, weight=1)
        row = ttk.Frame(chart, style="Panel.TFrame")
        row.pack(fill="x")
        ttk.Label(row, text="Weighted Build — Demo", style="PanelSection.TLabel").pack(side="left")
        ttk.Checkbutton(row, text="Render", variable=self._render_hybrid, command=self._draw_legacy).pack(side="right")
        self.legacy_canvas = tk.Canvas(chart, bg=PANEL, highlightthickness=0, height=430)
        self.legacy_canvas.pack(fill="both", expand=True, pady=(8, 0))
        self.legacy_canvas.bind("<Configure>", lambda _e: self._draw_legacy())

        ttk.Label(controls, text="Visible Components", style="PanelSection.TLabel").pack(anchor="w")
        self.legacy_components: dict[str, tk.BooleanVar] = {}
        for name in ("Rule score", "Classifier", "Regressor", "HTF anchor", "Final effective"):
            var = tk.BooleanVar(value=True)
            self.legacy_components[name] = var
            ttk.Checkbutton(controls, text=name, variable=var, command=self._draw_legacy).pack(anchor="w", pady=4)
        ttk.Separator(controls).pack(fill="x", pady=10)
        ttk.Label(controls, text="Compatibility note", style="PanelSection.TLabel").pack(anchor="w")
        ttk.Label(controls, text="This tab presents a synthetic legacy hybrid-comparison view only. It contains no proprietary historical calculation path.", style="PanelMuted.TLabel", wraplength=260).pack(anchor="w", pady=(5, 0))

    def _build_backtest(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "Backtest", "A non-financial synthetic curve generator for UI demonstration")
        controls = ttk.Frame(frame, style="Panel.TFrame", padding=10)
        controls.pack(fill="x")
        self.bt_start = tk.StringVar(value="0")
        self.bt_end = tk.StringVar(value="240")
        self.bt_mode = tk.StringVar(value="Gated Demo")
        for label, var, width in (("Start row", self.bt_start, 8), ("End row", self.bt_end, 8)):
            ttk.Label(controls, text=label, style="PanelMuted.TLabel").pack(side="left", padx=(0, 5))
            ttk.Entry(controls, textvariable=var, width=width).pack(side="left", padx=(0, 12))
        ttk.Label(controls, text="Mode", style="PanelMuted.TLabel").pack(side="left", padx=(0, 5))
        ttk.Combobox(controls, textvariable=self.bt_mode, values=("Gated Demo", "Raw Demo", "Conservative Demo"), state="readonly", width=18).pack(side="left")
        ttk.Button(controls, text="Generate Synthetic Run", style="Accent.TButton", command=self._run_backtest).pack(side="right")

        metrics = ttk.Frame(frame)
        metrics.pack(fill="x", pady=10)
        self.bt_metric_values: list[tk.Label] = []
        for col, spec in enumerate((
            ("Demo Return", "+8.4%", "Not a strategy result", GOOD),
            ("Max Drawdown", "−3.1%", "Synthetic path", WARN),
            ("Signals", "37", "Generated locally", TEXT),
            ("Approval Rate", "41%", "Illustrative only", ACCENT_2),
        )):
            metrics.columnconfigure(col, weight=1)
            card, label, _ = self._card(metrics, *spec)
            card.grid(row=0, column=col, sticky="ew", padx=5)
            self.bt_metric_values.append(label)

        panel = ttk.Frame(frame, style="Panel.TFrame", padding=10)
        panel.pack(fill="both", expand=True)
        self.backtest_canvas = tk.Canvas(panel, bg=PANEL, highlightthickness=0, height=430)
        self.backtest_canvas.pack(fill="both", expand=True)
        self.backtest_canvas.bind("<Configure>", lambda _e: self._draw_backtest())

    def _build_setups(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "Strong Setups", "Ranked synthetic candidates — no market scan is performed")
        toolbar = ttk.Frame(frame, style="Panel.TFrame", padding=8)
        toolbar.pack(fill="x", pady=(0, 10))
        self.setup_filter = tk.StringVar(value="All")
        ttk.Label(toolbar, text="Filter", style="PanelMuted.TLabel").pack(side="left", padx=(0, 6))
        ttk.Combobox(toolbar, textvariable=self.setup_filter, values=("All", "Approved", "Review", "Blocked"), state="readonly", width=14).pack(side="left")
        ttk.Button(toolbar, text="Refresh Synthetic Setups", command=self._refresh_setup_table).pack(side="right")

        cols = ("rank", "symbol", "direction", "setup", "score", "confidence", "gate", "reason")
        self.setup_tree = ttk.Treeview(frame, columns=cols, show="headings", height=16)
        widths = (55, 90, 80, 160, 80, 95, 90, 280)
        for col, width in zip(cols, widths):
            self.setup_tree.heading(col, text=col.upper())
            self.setup_tree.column(col, width=width, anchor="center" if col != "reason" else "w")
        self.setup_tree.pack(fill="both", expand=True)

    def _build_settings(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "Signal Settings", "UI-only controls; Apply updates local demo state and never publishes settings")
        grid = ttk.Frame(frame)
        grid.pack(fill="both", expand=True)
        for i in range(3):
            grid.columnconfigure(i, weight=1)

        groups = [
            ("Thresholds & signal controls", (("Buy threshold", "0.62"), ("Sell threshold", "0.38"), ("Minimum confidence", "0.58"), ("Stale limit", "3"))),
            ("SSI / component weights", (("Rule weight", "0.35"), ("Classifier weight", "0.30"), ("Regressor weight", "0.20"), ("HTF weight", "0.15"))),
            ("Fusion & gates", (("Fusion margin", "0.12"), ("Gate strictness", "Balanced"), ("Final mode", "Gated Demo"), ("Approval policy", "Review only"))),
            ("Classic / time-series", (("Classic model", "Synthetic Ensemble"), ("Time-series model", "Synthetic TSMixer"), ("HTF model", "Synthetic Gate"), ("Model source", "Built-in mock"))),
            ("Performance controls", (("Dashboard redraw", "1.0 s"), ("Forecast redraw", "1.2 s"), ("History points", "240"), ("Snapshot cap", "12 MB"))),
            ("Public safety lock", (("Live execution", "Disabled"), ("Terminal bridge", "Not included"), ("Publisher", "Not included"), ("Model reload", "Mock only"))),
        ]
        self.setting_vars: list[tk.StringVar] = []
        for idx, (title, items) in enumerate(groups):
            box = ttk.LabelFrame(grid, text=title, padding=10)
            box.grid(row=idx // 3, column=idx % 3, sticky="nsew", padx=6, pady=6)
            box.columnconfigure(1, weight=1)
            for row, (label, value) in enumerate(items):
                ttk.Label(box, text=label, style="PanelMuted.TLabel").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=5)
                var = tk.StringVar(value=value)
                self.setting_vars.append(var)
                state = "readonly" if any(key in label.lower() for key in ("model", "policy", "mode", "strictness", "execution", "bridge", "publisher", "reload", "source")) else "normal"
                if state == "readonly":
                    ttk.Entry(box, textvariable=var, state="readonly").grid(row=row, column=1, sticky="ew", pady=5)
                else:
                    ttk.Entry(box, textvariable=var).grid(row=row, column=1, sticky="ew", pady=5)
        actions = ttk.Frame(frame, style="Panel.TFrame", padding=10)
        actions.pack(fill="x", pady=(8, 0))
        ttk.Button(actions, text="Reset Demo Defaults", command=self._reset_settings).pack(side="left")
        ttk.Button(actions, text="Apply Locally", style="Accent.TButton", command=lambda: self._set_status("Demo settings applied locally. No settings file, model, data source or external process was changed.")).pack(side="right")

    def _build_debug(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "Final Debug", "Definitive synthetic gate flags and block reasons")
        metrics = ttk.Frame(frame)
        metrics.pack(fill="x", pady=(0, 10))
        for col, spec in enumerate((
            ("Rows", "8", "One per demo symbol", TEXT),
            ("Gate Pass", "5", "Synthetic approvals", GOOD),
            ("Review", "2", "Manual review state", WARN),
            ("Blocked", "1", "Safety example", DANGER),
        )):
            metrics.columnconfigure(col, weight=1)
            card, _, _ = self._card(metrics, *spec)
            card.grid(row=0, column=col, sticky="ew", padx=5)
        cols = ("symbol", "signal_id", "raw", "htf", "pre_gate", "effective", "gate", "trade", "block_reason")
        self.debug_tree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        widths = (85, 130, 70, 70, 80, 80, 70, 75, 260)
        for col, width in zip(cols, widths):
            self.debug_tree.heading(col, text=col.upper())
            self.debug_tree.column(col, width=width, anchor="center" if col != "block_reason" else "w")
        self.debug_tree.pack(fill="both", expand=True)
        ttk.Button(frame, text="Regenerate Debug Snapshot", command=self._refresh_debug_table).pack(anchor="e", pady=(8, 0))

    def _build_hybrid(self, frame: ttk.Frame) -> None:
        self._section_header(frame, "Hybrid (Setups + ML)", "Public representation of the operational control surface")
        top = ttk.Frame(frame)
        top.pack(fill="x")
        self.hybrid_status_labels: list[tk.Label] = []
        for col, spec in enumerate((
            ("Profile Selector", "SAFE DEMO", "Automatic choice mocked", ACCENT_2),
            ("Portfolio Guard", "PASS", "Synthetic limits", GOOD),
            ("Live Safety", "LOCKED", "Execution hard-disabled", WARN),
            ("Pre-Live Checklist", "6 / 6", "Demo checks only", GOOD),
        )):
            top.columnconfigure(col, weight=1)
            card, label, _ = self._card(top, *spec)
            card.grid(row=0, column=col, sticky="ew", padx=5)
            self.hybrid_status_labels.append(label)

        grid = ttk.Frame(frame)
        grid.pack(fill="both", expand=True, pady=(12, 0))
        for col in range(3):
            grid.columnconfigure(col, weight=1)
        for row in range(2):
            grid.rowconfigure(row, weight=1)

        panels = (
            ("Auto Profile Selector", "Selects among public demo personas from synthetic context.", ("Regime: Balanced", "Confidence: 0.82", "Reason: Stable mock inputs")),
            ("Profile Performance Learner", "Shows an illustrative feedback loop without retaining outcomes.", ("Samples: 128 synthetic", "Suggestion: Safe Demo", "Learning: Local-only mock")),
            ("Portfolio / Risk Guard", "Displays aggregate constraints but exposes no production limits.", ("Open positions: 2 demo", "Exposure: Low", "Decision: Pass")),
            ("Execution Feedback", "Renders placeholder acknowledgement and outcome states.", ("Acknowledgement: Fresh", "Slippage: Synthetic", "Outcome bridge: Disabled")),
            ("Live Execution Safety", "Permanent public-demo lock prevents actionable export or execution.", ("Safety enabled: Yes", "Live allowed: No", "Dry-run acknowledgement: Mock")),
            ("Deployment Wizard", "Walks through a visual readiness sequence without creating files or processes.", ("Phase: Shadow Demo", "Terminal: Not connected", "Deploy action: Unavailable")),
        )
        for idx, (title, description, lines) in enumerate(panels):
            box = ttk.LabelFrame(grid, text=title, padding=10)
            box.grid(row=idx // 3, column=idx % 3, sticky="nsew", padx=6, pady=6)
            ttk.Label(box, text=description, style="PanelMuted.TLabel", wraplength=315).pack(anchor="w")
            for line in lines:
                ttk.Label(box, text="• " + line, style="Panel.TLabel").pack(anchor="w", pady=(6, 0))
            action_text = "Run Demo Check" if title != "Deployment Wizard" else "Preview Demo Steps"
            ttk.Button(box, text=action_text, command=lambda t=title: self._mock_action(t)).pack(anchor="e", pady=(12, 0))

    def _schedule_tick(self) -> None:
        self._after_id = self.root.after(1700, self._tick)

    def _tick(self) -> None:
        self._step += 1
        self._refresh_dashboard_table()
        if self._render_dashboard.get():
            self._draw_dashboard_chart()
        if self._render_forecast.get():
            self._draw_forecast()
        if self._render_hybrid.get():
            self._draw_legacy()
        self._after_id = self.root.after(1700, self._tick)

    def _refresh_all(self) -> None:
        self._refresh_dashboard_table()
        self._refresh_setup_table()
        self._refresh_debug_table()
        self._draw_dashboard_chart()
        self._draw_forecast()
        self._draw_legacy()
        self._draw_backtest()

    @staticmethod
    def _clear_tree(tree: ttk.Treeview) -> None:
        for item in tree.get_children():
            tree.delete(item)

    def _refresh_dashboard_table(self) -> None:
        self._clear_tree(self.dashboard_tree)
        for row in synthetic_snapshots(self._step):
            self.dashboard_tree.insert("", "end", values=(row.symbol, row.state, row.signal, f"{row.score:+.2f}", f"{row.confidence:.0%}", f"{row.spread:.1f}", f"{row.latency_ms} ms"))
        lag = 6.2 + (self._step % 6) * 0.7
        self.dashboard_cards[2][0].configure(text=f"{lag:.1f} ms")

    def _refresh_setup_table(self) -> None:
        self._clear_tree(self.setup_tree)
        setup_names = ("Momentum alignment", "Range recovery", "Trend continuation", "HTF confirmation", "Volatility compression", "Mean-reversion watch", "Breakout review", "Safety-block example")
        snapshots = sorted(synthetic_snapshots(self._step), key=lambda x: abs(x.score) * x.confidence, reverse=True)
        for rank, (row, setup) in enumerate(zip(snapshots, setup_names), 1):
            gate = "APPROVED" if rank <= 4 else "REVIEW" if rank <= 7 else "BLOCKED"
            reason = "Synthetic gates passed" if gate == "APPROVED" else "Insufficient demo margin" if gate == "REVIEW" else "Public safety lock example"
            self.setup_tree.insert("", "end", values=(rank, row.symbol, row.signal, setup, f"{row.score:+.2f}", f"{row.confidence:.0%}", gate, reason))
        self._set_status("Synthetic setup table refreshed; no market data was read.")

    def _refresh_debug_table(self) -> None:
        self._clear_tree(self.debug_tree)
        for idx, row in enumerate(synthetic_snapshots(self._step)):
            raw = row.score
            htf = raw * (0.88 if idx % 2 else 1.06)
            pre = (raw * 0.65) + (htf * 0.35)
            effective = pre if abs(pre) >= 0.25 else 0.0
            gate = "PASS" if abs(effective) >= 0.36 else "REVIEW" if abs(effective) >= 0.20 else "BLOCK"
            trade = "NO" if gate != "PASS" or idx == 7 else "DEMO"
            reason = "Synthetic approval" if gate == "PASS" else "Demo margin below threshold" if gate == "REVIEW" else "Public execution lock"
            self.debug_tree.insert("", "end", values=(row.symbol, f"DEMO-{self._step:03d}-{idx+1:02d}", f"{raw:+.2f}", f"{htf:+.2f}", f"{pre:+.2f}", f"{effective:+.2f}", gate, trade, reason))
        self._set_status("Final Debug regenerated from deterministic synthetic values.")

    def _canvas_axes(self, canvas: tk.Canvas, title: str, y_min: float, y_max: float) -> tuple[int, int, int, int]:
        canvas.delete("all")
        w = max(canvas.winfo_width(), 420)
        h = max(canvas.winfo_height(), 240)
        pad_l, pad_r, pad_t, pad_b = 54, 20, 38, 34
        x0, y0, x1, y1 = pad_l, pad_t, w - pad_r, h - pad_b
        canvas.create_text(12, 13, anchor="nw", text=title, fill=TEXT, font=("Segoe UI Semibold", 11))
        for i in range(5):
            y = y0 + (y1 - y0) * i / 4
            val = y_max - (y_max - y_min) * i / 4
            canvas.create_line(x0, y, x1, y, fill=GRID)
            canvas.create_text(x0 - 8, y, anchor="e", text=f"{val:.1f}", fill=MUTED, font=("Segoe UI", 8))
        canvas.create_line(x0, y0, x0, y1, fill=BORDER)
        canvas.create_line(x0, y1, x1, y1, fill=BORDER)
        return x0, y0, x1, y1

    @staticmethod
    def _plot_line(canvas: tk.Canvas, bounds: tuple[int, int, int, int], values: Iterable[float], y_min: float, y_max: float, color: str, width: int = 2, dash: tuple[int, int] | None = None) -> None:
        vals = list(values)
        if len(vals) < 2:
            return
        x0, y0, x1, y1 = bounds
        points: list[float] = []
        for i, val in enumerate(vals):
            x = x0 + (x1 - x0) * i / (len(vals) - 1)
            ratio = (max(y_min, min(y_max, val)) - y_min) / (y_max - y_min)
            y = y1 - ratio * (y1 - y0)
            points.extend((x, y))
        canvas.create_line(*points, fill=color, width=width, smooth=True, splinesteps=12, dash=dash)

    def _draw_dashboard_chart(self) -> None:
        c = self.dashboard_canvas
        if not self._render_dashboard.get():
            c.delete("all")
            c.create_text(max(c.winfo_width(), 300) / 2, max(c.winfo_height(), 180) / 2, text="Dashboard rendering is off", fill=MUTED, font=("Segoe UI", 12))
            return
        symbol = self.dashboard_symbol.get()
        idx = SYMBOLS.index(symbol)
        bounds = self._canvas_axes(c, f"{symbol} — synthetic effective score", -1.0, 1.0)
        values = [math.sin(i * 0.19 + idx * 0.7 + self._step * 0.1) * 0.64 + math.sin(i * 0.051) * 0.16 for i in range(48)]
        self._plot_line(c, bounds, values, -1.0, 1.0, ACCENT, 3)
        x0, y0, x1, y1 = bounds
        mid = y1 - (0 - (-1)) / 2 * (y1 - y0)
        c.create_line(x0, mid, x1, mid, fill=MUTED, dash=(4, 4))
        c.create_text(x1, y0 - 14, anchor="e", text="Synthetic • no market feed", fill=MUTED, font=("Segoe UI", 8))

    def _draw_forecast(self) -> None:
        c = self.forecast_canvas
        if not self._render_forecast.get():
            c.delete("all")
            c.create_text(max(c.winfo_width(), 300) / 2, max(c.winfo_height(), 180) / 2, text="Forecast rendering is off", fill=MUTED, font=("Segoe UI", 12))
            return
        idx = SYMBOLS.index(self.forecast_symbol.get())
        bounds = self._canvas_axes(c, f"{self.forecast_symbol.get()} — synthetic class probabilities", 0.0, 1.0)
        p_buy = [0.49 + math.sin(i * 0.18 + idx * 0.3 + self._step * 0.08) * 0.22 for i in range(54)]
        p_sell = [0.46 + math.cos(i * 0.16 + idx * 0.4 + self._step * 0.07) * 0.20 for i in range(54)]
        self._plot_line(c, bounds, p_buy, 0.0, 1.0, GOOD, 3)
        self._plot_line(c, bounds, p_sell, 0.0, 1.0, DANGER, 2)
        x0, y0, x1, _ = bounds
        c.create_rectangle(x0 + 8, y0 + 8, x0 + 18, y0 + 18, fill=GOOD, outline="")
        c.create_text(x0 + 24, y0 + 13, anchor="w", text="p_buy", fill=TEXT, font=("Segoe UI", 9))
        c.create_rectangle(x0 + 78, y0 + 8, x0 + 88, y0 + 18, fill=DANGER, outline="")
        c.create_text(x0 + 94, y0 + 13, anchor="w", text="p_sell", fill=TEXT, font=("Segoe UI", 9))
        latest_buy, latest_sell = p_buy[-1], p_sell[-1]
        self.forecast_labels[0].configure(text=f"{'BUY' if latest_buy >= latest_sell else 'SELL'} {max(latest_buy, latest_sell):.2f}")
        self.forecast_labels[1].configure(text=f"{(latest_buy-latest_sell):+.2f}")
        self.forecast_labels[2].configure(text="PASS" if abs(latest_buy-latest_sell) > 0.12 else "REVIEW")
        self.forecast_labels[3].configure(text=f"{10 + self._step % 13} s")

    def _draw_legacy(self) -> None:
        c = self.legacy_canvas
        if not self._render_hybrid.get():
            c.delete("all")
            c.create_text(max(c.winfo_width(), 300) / 2, max(c.winfo_height(), 180) / 2, text="Hybrid rendering is off", fill=MUTED, font=("Segoe UI", 12))
            return
        idx = SYMBOLS.index(self.legacy_symbol.get())
        bounds = self._canvas_axes(c, f"{self.legacy_symbol.get()} — synthetic weighted components", -1.0, 1.0)
        components = (
            ("Rule score", ACCENT, lambda i: math.sin(i * 0.15 + idx) * 0.55),
            ("Classifier", ACCENT_2, lambda i: math.cos(i * 0.12 + idx * 0.3) * 0.48),
            ("Regressor", WARN, lambda i: math.sin(i * 0.09 + idx * 0.8) * 0.36),
            ("HTF anchor", GOOD, lambda i: math.sin(i * 0.06 + idx * 0.2) * 0.28),
            ("Final effective", DANGER, lambda i: math.sin(i * 0.15 + idx) * 0.26 + math.cos(i * 0.12 + idx * 0.3) * 0.25),
        )
        legend_x = bounds[0] + 8
        for name, color, fn in components:
            if self.legacy_components.get(name, tk.BooleanVar(value=True)).get():
                vals = [fn(i + self._step) for i in range(60)]
                self._plot_line(c, bounds, vals, -1.0, 1.0, color, 3 if name == "Final effective" else 2)
                c.create_rectangle(legend_x, bounds[1] + 8, legend_x + 10, bounds[1] + 18, fill=color, outline="")
                c.create_text(legend_x + 15, bounds[1] + 13, anchor="w", text=name, fill=TEXT, font=("Segoe UI", 8))
                legend_x += 112

    def _draw_backtest(self) -> None:
        c = self.backtest_canvas
        bounds = self._canvas_axes(c, "Synthetic equity-style UI curve", 96.0, 112.0)
        seed = 91 + self._step // 5
        rng = random.Random(seed)
        value = 100.0
        values = []
        for i in range(90):
            value += 0.11 + math.sin(i * 0.27) * 0.11 + rng.uniform(-0.22, 0.22)
            values.append(value)
        self._plot_line(c, bounds, values, 96.0, 112.0, ACCENT, 3)
        x0, y0, x1, y1 = bounds
        c.create_text(x1, y0 - 14, anchor="e", text="Illustrative geometry only — not a trading backtest", fill=MUTED, font=("Segoe UI", 8))
        for i in range(0, 91, 15):
            x = x0 + (x1 - x0) * i / 90
            c.create_text(x, y1 + 16, text=str(i), fill=MUTED, font=("Segoe UI", 8))

    def _run_backtest(self) -> None:
        self._step += 3
        self._draw_backtest()
        ret = 7.4 + (self._step % 6) * 0.5
        dd = 2.6 + (self._step % 4) * 0.3
        signals = 32 + self._step % 11
        approval = 38 + self._step % 9
        self.bt_metric_values[0].configure(text=f"+{ret:.1f}%")
        self.bt_metric_values[1].configure(text=f"−{dd:.1f}%")
        self.bt_metric_values[2].configure(text=str(signals))
        self.bt_metric_values[3].configure(text=f"{approval}%")
        self._set_status("Synthetic curve regenerated. No source strategy, market data or execution logic was used.")

    def _reset_settings(self) -> None:
        defaults = ("0.62", "0.38", "0.58", "3", "0.35", "0.30", "0.20", "0.15", "0.12", "Balanced", "Gated Demo", "Review only", "Synthetic Ensemble", "Synthetic TSMixer", "Synthetic Gate", "Built-in mock", "1.0 s", "1.2 s", "240", "12 MB", "Disabled", "Not included", "Not included", "Mock only")
        for var, value in zip(self.setting_vars, defaults):
            var.set(value)
        self._set_status("Demo settings reset. No production defaults are included in this repository.")

    def _mock_action(self, title: str) -> None:
        if title == "Deployment Wizard":
            self._set_status("Deployment preview complete: Shadow Demo → Safety Locked → No external action.")
        else:
            self._set_status(f"{title} demo check completed using synthetic state only.")

    def _set_status(self, message: str) -> None:
        self._status.set(message)

    def close(self) -> None:
        if self._after_id is not None:
            try:
                self.root.after_cancel(self._after_id)
            except tk.TclError:
                pass
        self.root.destroy()


def run_smoke_test() -> None:
    root = tk.Tk()
    root.withdraw()
    app = DemoApp(root)
    root.update_idletasks()
    root.update()
    assert tuple(app.frames) == TABS
    assert len(app.dashboard_tree.get_children()) == 8
    assert len(app.setup_tree.get_children()) == 8
    assert len(app.debug_tree.get_children()) == 8
    app.close()
    print("SMOKE_TEST_PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description=APP_TITLE)
    parser.add_argument("--smoke-test", action="store_true", help="Instantiate and validate the UI, then exit.")
    args = parser.parse_args()
    if args.smoke_test:
        run_smoke_test()
        return
    root = tk.Tk()
    DemoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
