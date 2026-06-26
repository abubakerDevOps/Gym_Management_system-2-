"""
gui/login_window.py
The entry-point screen of the app. Validates admin credentials against the DB.
"""

import tkinter as tk
from tkinter import messagebox

import config
import database
from utils import PrimaryButton


class LoginWindow(tk.Tk):
    def __init__(self, on_success):
        super().__init__()
        self.on_success = on_success  # callback to open the dashboard

        self.title(config.APP_TITLE)
        # Bigger window
        self.geometry("520x680")
        self.resizable(False, False)
        self.configure(bg=config.COLOR_BG)
        self.eval('tk::PlaceWindow . center')

        self._build_ui()
        self.bind("<Return>", lambda event: self._attempt_login())

    def _build_ui(self):
        # Bigger card, more breathing room
        card = tk.Frame(self, bg=config.COLOR_CARD, padx=48, pady=48)
        card.place(relx=0.5, rely=0.5, anchor="center", width=440, height=580)

        tk.Label(
            card, text="🏋", font=(config.FONT_FAMILY, 48),
            bg=config.COLOR_CARD, fg=config.COLOR_ACCENT
        ).pack(pady=(0, 8))

        tk.Label(
            card, text="FitZone Gym", font=(config.FONT_FAMILY, 26, "bold"),
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK
        ).pack()

        tk.Label(
            card, text="Management System", font=(config.FONT_FAMILY, 13),
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_MUTED
        ).pack(pady=(0, 32))

        tk.Label(
            card, text="Username", font=(config.FONT_FAMILY, 11, "bold"),
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK, anchor="w"
        ).pack(fill="x")
        self.username_entry = tk.Entry(
            card, font=(config.FONT_FAMILY, 12), relief="solid", bd=1,
            highlightthickness=1, highlightbackground="#d1d5db"
        )
        self.username_entry.pack(fill="x", ipady=10, pady=(4, 18))
        self.username_entry.insert(0, "admin")

        tk.Label(
            card, text="Password", font=(config.FONT_FAMILY, 11, "bold"),
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK, anchor="w"
        ).pack(fill="x")
        self.password_entry = tk.Entry(
            card, font=(config.FONT_FAMILY, 12), relief="solid", bd=1, show="*",
            highlightthickness=1, highlightbackground="#d1d5db"
        )
        self.password_entry.pack(fill="x", ipady=10, pady=(4, 8))

        self.error_label = tk.Label(
            card, text="", font=(config.FONT_FAMILY, 10),
            bg=config.COLOR_CARD, fg=config.COLOR_DANGER
        )
        self.error_label.pack(fill="x", pady=(0, 8))

        login_btn = PrimaryButton(card, text="LOGIN", command=self._attempt_login)
        login_btn.pack(fill="x", ipady=8, pady=(14, 10))

        tk.Label(
            card, text="Default login → admin / admin123",
            font=(config.FONT_FAMILY, 9), bg=config.COLOR_CARD,
            fg=config.COLOR_TEXT_MUTED
        ).pack(pady=(12, 0))

        self.username_entry.focus_set()

    def _attempt_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            self.error_label.config(text="Please enter both username and password.")
            return

        if database.verify_login(username, password):
            self.destroy()
            self.on_success()
        else:
            self.error_label.config(text="Invalid username or password.")
            self.password_entry.delete(0, "end")