"""
gui/dashboard.py
The main application window: a dark sidebar for navigation plus a content
area on the right that swaps between Home / Members / Attendance / Payments / Reports.
"""

import tkinter as tk
from tkinter import ttk, messagebox

import config
import database
from utils import style_treeview
from gui.home_frame import HomeFrame
from gui.members_frame import MembersFrame
from gui.attendance_frame import AttendanceFrame
from gui.payments_frame import PaymentsFrame
from gui.reports_frame import ReportsFrame


class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(config.APP_TITLE)
        self.geometry(f"{config.APP_MIN_WIDTH}x{config.APP_MIN_HEIGHT}")
        self.minsize(config.APP_MIN_WIDTH, config.APP_MIN_HEIGHT)
        self.configure(bg=config.COLOR_BG)

        # Keep member statuses (Active/Expired) accurate every time the app opens
        database.refresh_member_statuses()

        style = ttk.Style(self)
        style_treeview(style)

        self.nav_buttons = {}
        self.frames = {}

        self._build_sidebar()
        self._build_content_area()

        self.show_frame("Home")

    # ------------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=config.COLOR_SIDEBAR, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="🏋 FitZone", font=config.FONT_HEADING,
            bg=config.COLOR_SIDEBAR, fg=config.COLOR_WHITE
        ).pack(pady=(26, 30))

        nav_items = [
            ("Home", "🏠  Dashboard"),
            ("Members", "👥  Members"),
            ("Attendance", "📋  Attendance"),
            ("Payments", "💳  Payments"),
            ("Reports", "📊  Reports"),
        ]

        for key, label in nav_items:
            btn = tk.Button(
                sidebar, text=label, font=config.FONT_SIDEBAR,
                bg=config.COLOR_SIDEBAR, fg=config.COLOR_WHITE,
                activebackground=config.COLOR_SIDEBAR_ACTIVE,
                activeforeground=config.COLOR_WHITE,
                bd=0, relief="flat", anchor="w", padx=24, pady=12,
                cursor="hand2",
                command=lambda k=key: self.show_frame(k)
            )
            btn.pack(fill="x")
            self.nav_buttons[key] = btn

        # Push logout to the bottom
        spacer = tk.Frame(sidebar, bg=config.COLOR_SIDEBAR)
        spacer.pack(fill="both", expand=True)

        logout_btn = tk.Button(
            sidebar, text="🚪  Logout", font=config.FONT_SIDEBAR,
            bg=config.COLOR_SIDEBAR, fg="#f87171",
            activebackground=config.COLOR_SIDEBAR_ACTIVE,
            activeforeground="#f87171",
            bd=0, relief="flat", anchor="w", padx=24, pady=14,
            cursor="hand2", command=self._logout
        )
        logout_btn.pack(fill="x", side="bottom")

    def _build_content_area(self):
        self.content_area = tk.Frame(self, bg=config.COLOR_BG)
        self.content_area.pack(side="left", fill="both", expand=True)

        for FrameClass, key in [
            (HomeFrame, "Home"),
            (MembersFrame, "Members"),
            (AttendanceFrame, "Attendance"),
            (PaymentsFrame, "Payments"),
            (ReportsFrame, "Reports"),
        ]:
            frame = FrameClass(self.content_area, dashboard=self)
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.frames[key] = frame

    # ------------------------------------------------------------------
    def show_frame(self, key):
        for nav_key, btn in self.nav_buttons.items():
            btn.config(bg=config.COLOR_SIDEBAR_ACTIVE if nav_key == key else config.COLOR_SIDEBAR)

        frame = self.frames[key]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.destroy()
            # Local import avoids a circular import at module load time
            from gui.login_window import LoginWindow
            LoginWindow(on_success=lambda: Dashboard().mainloop()).mainloop()
