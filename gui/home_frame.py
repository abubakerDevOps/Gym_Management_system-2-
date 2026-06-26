"""
gui/home_frame.py
The landing page after login: quick stats + members expiring soon.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime

import config
import database
from utils import StatCard


class HomeFrame(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=config.COLOR_BG)
        self.dashboard = dashboard
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=config.COLOR_BG)
        header.pack(fill="x", padx=30, pady=(26, 10))

        tk.Label(
            header, text="Dashboard Overview", font=config.FONT_TITLE,
            bg=config.COLOR_BG, fg=config.COLOR_TEXT_DARK
        ).pack(anchor="w")
        tk.Label(
            header, text=datetime.now().strftime("%A, %d %B %Y"),
            font=config.FONT_SUBTITLE, bg=config.COLOR_BG, fg=config.COLOR_TEXT_MUTED
        ).pack(anchor="w")

        # ---- Stat cards row ----
        cards_row = tk.Frame(self, bg=config.COLOR_BG)
        cards_row.pack(fill="x", padx=30, pady=10)
        for i in range(4):
            cards_row.columnconfigure(i, weight=1)

        self.card_active = StatCard(cards_row, "Active Members", 0, config.COLOR_SUCCESS)
        self.card_active.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.card_total = StatCard(cards_row, "Total Members", 0, config.COLOR_ACCENT)
        self.card_total.grid(row=0, column=1, sticky="nsew", padx=10)

        self.card_attendance = StatCard(cards_row, "Today's Check-ins", 0, "#2563eb")
        self.card_attendance.grid(row=0, column=2, sticky="nsew", padx=10)

        self.card_revenue = StatCard(cards_row, "Today's Revenue (PKR)", 0, config.COLOR_WARNING)
        self.card_revenue.grid(row=0, column=3, sticky="nsew", padx=(10, 0))

        # ---- Expiring soon table ----
        table_section = tk.Frame(self, bg=config.COLOR_CARD)
        table_section.pack(fill="both", expand=True, padx=30, pady=(16, 26))

        tk.Label(
            table_section, text="⚠ Memberships Expiring Within 7 Days",
            font=config.FONT_HEADING, bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK
        ).pack(anchor="w", padx=16, pady=(14, 8))

        columns = ("id", "name", "phone", "plan", "expiry_date")
        self.tree = ttk.Treeview(
            table_section, columns=columns, show="headings",
            style="Custom.Treeview", height=8
        )
        headings = ["ID", "Name", "Phone", "Plan", "Expiry Date"]
        widths = [50, 220, 140, 140, 140]
        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def on_show(self):
        """Called every time this frame becomes visible — refresh live data."""
        active, total = database.count_members_by_status()
        self.card_active.set_value(active)
        self.card_total.set_value(total)
        self.card_attendance.set_value(database.get_today_attendance_count())
        self.card_revenue.set_value(f"{database.get_today_revenue():,.0f}")

        for row in self.tree.get_children():
            self.tree.delete(row)
        for m in database.get_members_expiring_soon(days=7):
            self.tree.insert("", "end", values=(
                m["id"], m["name"], m["phone"] or "-", m["plan"], m["expiry_date"]
            ))
