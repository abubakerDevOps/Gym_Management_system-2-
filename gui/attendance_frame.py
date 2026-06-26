"""
gui/attendance_frame.py
Lets staff check a member in by ID, and shows today's attendance log.
"""

import tkinter as tk
from tkinter import ttk, messagebox

import config
import database
from utils import PrimaryButton


class AttendanceFrame(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=config.COLOR_BG)
        self.dashboard = dashboard
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=config.COLOR_BG)
        header.pack(fill="x", padx=30, pady=(26, 10))
        tk.Label(
            header, text="Attendance", font=config.FONT_TITLE,
            bg=config.COLOR_BG, fg=config.COLOR_TEXT_DARK
        ).pack(anchor="w")

        # ---- Check-in box ----
        checkin_box = tk.Frame(self, bg=config.COLOR_CARD)
        checkin_box.pack(fill="x", padx=30, pady=(0, 16))

        inner = tk.Frame(checkin_box, bg=config.COLOR_CARD)
        inner.pack(padx=16, pady=16, fill="x")

        tk.Label(
            inner, text="Member ID", font=config.FONT_NORMAL_BOLD,
            bg=config.COLOR_CARD
        ).pack(side="left", padx=(0, 8))

        self.id_var = tk.StringVar()
        id_entry = tk.Entry(inner, textvariable=self.id_var, font=config.FONT_NORMAL,
                             relief="solid", bd=1, width=12)
        id_entry.pack(side="left", ipady=5, padx=(0, 10))
        id_entry.bind("<Return>", lambda e: self._check_in())

        PrimaryButton(inner, "Check In ✓", command=self._check_in).pack(side="left", ipady=4)

        self.status_label = tk.Label(
            inner, text="", font=config.FONT_NORMAL_BOLD, bg=config.COLOR_CARD
        )
        self.status_label.pack(side="left", padx=16)

        # ---- Today's attendance table ----
        table_box = tk.Frame(self, bg=config.COLOR_CARD)
        table_box.pack(fill="both", expand=True, padx=30, pady=(0, 26))

        tk.Label(
            table_box, text="Today's Check-ins", font=config.FONT_HEADING,
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK
        ).pack(anchor="w", padx=16, pady=(14, 8))

        columns = ("id", "member_id", "name", "time")
        self.tree = ttk.Treeview(
            table_box, columns=columns, show="headings", style="Custom.Treeview"
        )
        headings = ["#", "Member ID", "Name", "Check-in Time"]
        widths = [50, 100, 300, 150]
        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def on_show(self):
        self.id_var.set("")
        self.status_label.config(text="")
        self._refresh_table()

    def _check_in(self):
        id_text = self.id_var.get().strip()
        if not id_text.isdigit():
            self.status_label.config(text="Enter a valid numeric Member ID.", fg=config.COLOR_DANGER)
            return

        member_id = int(id_text)
        member = database.get_member_by_id(member_id)
        if not member:
            self.status_label.config(text="No member found with that ID.", fg=config.COLOR_DANGER)
            return

        if member["status"] == "Expired":
            self.status_label.config(
                text=f"⚠ {member['name']}'s membership has expired.", fg=config.COLOR_WARNING
            )
            return

        success = database.mark_attendance(member_id)
        if success:
            self.status_label.config(text=f"✓ {member['name']} checked in!", fg=config.COLOR_SUCCESS)
        else:
            self.status_label.config(
                text=f"{member['name']} already checked in today.", fg=config.COLOR_WARNING
            )

        self.id_var.set("")
        self._refresh_table()

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for a in database.get_today_attendance():
            self.tree.insert("", "end", values=(
                a["id"], a["member_id"], a["name"], a["check_in_time"]
            ))
