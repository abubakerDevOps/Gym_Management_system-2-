"""
gui/reports_frame.py
Visual reports: monthly revenue trend + member status breakdown.
matplotlib is optional — if it isn't installed, this screen shows a friendly
message instead of crashing the whole app.
"""

import tkinter as tk

import config
import database

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class ReportsFrame(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=config.COLOR_BG)
        self.dashboard = dashboard
        self.canvas_widgets = []
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=config.COLOR_BG)
        header.pack(fill="x", padx=30, pady=(26, 10))
        tk.Label(
            header, text="Reports", font=config.FONT_TITLE,
            bg=config.COLOR_BG, fg=config.COLOR_TEXT_DARK
        ).pack(anchor="w")

        self.body = tk.Frame(self, bg=config.COLOR_BG)
        self.body.pack(fill="both", expand=True, padx=30, pady=(0, 26))

        if not MATPLOTLIB_AVAILABLE:
            tk.Label(
                self.body,
                text="📊 Charts need matplotlib.\nInstall it with:  pip install matplotlib",
                font=config.FONT_HEADING, bg=config.COLOR_BG, fg=config.COLOR_TEXT_MUTED
            ).pack(expand=True)

    def on_show(self):
        if not MATPLOTLIB_AVAILABLE:
            return

        # Clear previously drawn charts before redrawing with fresh data
        for widget in self.canvas_widgets:
            widget.destroy()
        self.canvas_widgets.clear()

        self.body.columnconfigure(0, weight=1)
        self.body.columnconfigure(1, weight=1)
        self.body.rowconfigure(0, weight=1)

        revenue_card = tk.Frame(self.body, bg=config.COLOR_CARD)
        revenue_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self._draw_revenue_chart(revenue_card)
        self.canvas_widgets.append(revenue_card)

        status_card = tk.Frame(self.body, bg=config.COLOR_CARD)
        status_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self._draw_status_chart(status_card)
        self.canvas_widgets.append(status_card)

    def _draw_revenue_chart(self, parent):
        tk.Label(parent, text="Monthly Revenue (Last 6 Months)", font=config.FONT_HEADING,
                 bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK).pack(anchor="w", padx=14, pady=(14, 4))

        rows = database.get_monthly_revenue(months=6)
        months = [r["ym"] for r in rows] or ["No data"]
        totals = [r["total"] or 0 for r in rows] or [0]

        fig = Figure(figsize=(4.5, 3.4), dpi=100)
        fig.patch.set_facecolor(config.COLOR_CARD)
        ax = fig.add_subplot(111)
        ax.bar(months, totals, color=config.COLOR_ACCENT)
        ax.set_ylabel("PKR")
        ax.tick_params(axis="x", rotation=30, labelsize=8)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def _draw_status_chart(self, parent):
        tk.Label(parent, text="Member Status Breakdown", font=config.FONT_HEADING,
                 bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK).pack(anchor="w", padx=14, pady=(14, 4))

        active, total = database.count_members_by_status()
        expired = max(total - active, 0)

        fig = Figure(figsize=(4.5, 3.4), dpi=100)
        fig.patch.set_facecolor(config.COLOR_CARD)
        ax = fig.add_subplot(111)
        if total == 0:
            ax.text(0.5, 0.5, "No members yet", ha="center", va="center")
            ax.axis("off")
        else:
            ax.pie(
                [active, expired], labels=["Active", "Expired"],
                colors=[config.COLOR_SUCCESS, config.COLOR_DANGER],
                autopct="%1.0f%%", startangle=90
            )
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
