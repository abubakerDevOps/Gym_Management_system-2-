

import re
import tkinter as tk
from tkinter import ttk

import config


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def is_valid_name(name: str) -> bool:
    return bool(name and name.strip())


def is_valid_phone(phone: str) -> bool:
    if not phone:
        return True  # phone is optional
    return bool(re.fullmatch(r"[0-9+\-\s]{7,15}", phone.strip()))


def is_valid_email(email: str) -> bool:
    if not email:
        return True  # email is optional
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()))


def is_valid_age(age_str: str) -> bool:
    if not age_str:
        return True
    return age_str.strip().isdigit() and 0 < int(age_str.strip()) < 120


# ---------------------------------------------------------------------------
# Reusable styled widgets
# ---------------------------------------------------------------------------

class StatCard(tk.Frame):
    """A small dashboard card showing a number + label, with a colored accent strip."""

    def __init__(self, parent, title, value, accent_color=config.COLOR_ACCENT, **kwargs):
        super().__init__(parent, bg=config.COLOR_CARD, highlightthickness=0, **kwargs)
        self.configure(padx=0, pady=0)

        strip = tk.Frame(self, bg=accent_color, width=6)
        strip.pack(side="left", fill="y")

        inner = tk.Frame(self, bg=config.COLOR_CARD)
        inner.pack(side="left", fill="both", expand=True, padx=18, pady=16)

        self.value_label = tk.Label(
            inner, text=str(value), font=config.FONT_STAT_NUMBER,
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK
        )
        self.value_label.pack(anchor="w")

        tk.Label(
            inner, text=title, font=config.FONT_NORMAL,
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_MUTED
        ).pack(anchor="w")

    def set_value(self, value):
        self.value_label.config(text=str(value))


class PrimaryButton(tk.Button):
    """A flat, accent-colored button consistent across the whole app."""

    def __init__(self, parent, text, command=None, bg=config.COLOR_ACCENT,
                 fg=config.COLOR_WHITE, **kwargs):
        super().__init__(
            parent, text=text, command=command,
            bg=bg, fg=fg, activebackground=config.COLOR_ACCENT_DARK,
            activeforeground=config.COLOR_WHITE, font=config.FONT_BUTTON,
            relief="flat", bd=0, padx=16, pady=8, cursor="hand2", **kwargs
        )


def style_treeview(style: ttk.Style):
    """Apply a consistent modern look to every ttk.Treeview in the app."""
    style.theme_use("clam")
    style.configure(
        "Custom.Treeview",
        background=config.COLOR_WHITE,
        fieldbackground=config.COLOR_WHITE,
        foreground=config.COLOR_TEXT_DARK,
        rowheight=30,
        font=config.FONT_NORMAL,
        borderwidth=0,
    )
    style.configure(
        "Custom.Treeview.Heading",
        background=config.COLOR_SIDEBAR,
        foreground=config.COLOR_WHITE,
        font=config.FONT_NORMAL_BOLD,
        relief="flat",
    )
    style.map(
        "Custom.Treeview",
        background=[("selected", config.COLOR_ACCENT)],
        foreground=[("selected", config.COLOR_WHITE)],
    )
