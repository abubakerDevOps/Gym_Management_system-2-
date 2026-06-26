"""
gui/payments_frame.py
Record a new payment for any member and browse full payment history.
"""

import tkinter as tk
from tkinter import ttk, messagebox

import config
import database
from utils import PrimaryButton


class PaymentsFrame(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=config.COLOR_BG)
        self.dashboard = dashboard
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=config.COLOR_BG)
        header.pack(fill="x", padx=30, pady=(26, 10))
        tk.Label(
            header, text="Payments", font=config.FONT_TITLE,
            bg=config.COLOR_BG, fg=config.COLOR_TEXT_DARK
        ).pack(anchor="w")

        body = tk.Frame(self, bg=config.COLOR_BG)
        body.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # ---------------- Left: history table ----------------
        left = tk.Frame(body, bg=config.COLOR_CARD)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        search_row = tk.Frame(left, bg=config.COLOR_CARD)
        search_row.pack(fill="x", padx=14, pady=14)
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_row, textvariable=self.search_var,
                                 font=config.FONT_NORMAL, relief="solid", bd=1)
        search_entry.pack(side="left", fill="x", expand=True, ipady=5)
        search_entry.bind("<KeyRelease>", lambda e: self._refresh_table())
        tk.Label(search_row, text="🔍 Search by member name", font=(config.FONT_FAMILY, 8),
                 bg=config.COLOR_CARD, fg=config.COLOR_TEXT_MUTED).pack(side="left", padx=8)

        columns = ("id", "member", "amount", "plan", "method", "date")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", style="Custom.Treeview")
        headings = ["#", "Member", "Amount", "Plan", "Method", "Date"]
        widths = [40, 170, 90, 100, 110, 150]
        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        # ---------------- Right: new payment form ----------------
        right = tk.Frame(body, bg=config.COLOR_CARD)
        right.grid(row=0, column=1, sticky="nsew")
        inner = tk.Frame(right, bg=config.COLOR_CARD)
        inner.pack(fill="both", expand=True, padx=18, pady=18)

        tk.Label(inner, text="Record Payment", font=config.FONT_HEADING,
                 bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK).pack(anchor="w", pady=(0, 12))

        self.member_id_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.plan_var = tk.StringVar(value=list(config.MEMBERSHIP_PLANS.keys())[0])
        self.method_var = tk.StringVar(value=config.PAYMENT_METHODS[0])

        tk.Label(inner, text="Member ID *", font=config.FONT_NORMAL_BOLD,
                 bg=config.COLOR_CARD, anchor="w").pack(fill="x", pady=(8, 2))
        tk.Entry(inner, textvariable=self.member_id_var, font=config.FONT_NORMAL,
                  relief="solid", bd=1).pack(fill="x", ipady=4)

        tk.Label(inner, text="Amount (PKR) *", font=config.FONT_NORMAL_BOLD,
                 bg=config.COLOR_CARD, anchor="w").pack(fill="x", pady=(8, 2))
        tk.Entry(inner, textvariable=self.amount_var, font=config.FONT_NORMAL,
                  relief="solid", bd=1).pack(fill="x", ipady=4)

        tk.Label(inner, text="Plan", font=config.FONT_NORMAL_BOLD,
                 bg=config.COLOR_CARD, anchor="w").pack(fill="x", pady=(8, 2))
        plan_box = ttk.Combobox(inner, textvariable=self.plan_var, state="readonly",
                                 values=list(config.MEMBERSHIP_PLANS.keys()))
        plan_box.pack(fill="x")
        plan_box.bind("<<ComboboxSelected>>", self._autofill_amount)

        tk.Label(inner, text="Payment Method", font=config.FONT_NORMAL_BOLD,
                 bg=config.COLOR_CARD, anchor="w").pack(fill="x", pady=(8, 2))
        ttk.Combobox(inner, textvariable=self.method_var, state="readonly",
                     values=config.PAYMENT_METHODS).pack(fill="x")

        PrimaryButton(inner, "Record Payment", command=self._record_payment).pack(
            fill="x", ipady=4, pady=(18, 4)
        )

        self.info_label = tk.Label(inner, text="", font=config.FONT_NORMAL,
                                    bg=config.COLOR_CARD, fg=config.COLOR_TEXT_MUTED,
                                    wraplength=240, justify="left")
        self.info_label.pack(fill="x", pady=(8, 0))

        self._autofill_amount()
        self._refresh_table()

    def _autofill_amount(self, event=None):
        price, _ = config.MEMBERSHIP_PLANS[self.plan_var.get()]
        self.amount_var.set(str(price))

    def on_show(self):
        self._refresh_table()

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for p in database.get_all_payments(self.search_var.get().strip() or None):
            self.tree.insert("", "end", values=(
                p["id"], p["member_name"], f"{p['amount']:,.0f}",
                p["plan"] or "-", p["method"] or "-", p["payment_date"]
            ))

    def _record_payment(self):
        id_text = self.member_id_var.get().strip()
        amount_text = self.amount_var.get().strip()

        if not id_text.isdigit():
            messagebox.showerror("Validation Error", "Enter a valid numeric Member ID.")
            return
        member = database.get_member_by_id(int(id_text))
        if not member:
            messagebox.showerror("Not Found", "No member exists with that ID.")
            return
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Validation Error", "Enter a valid payment amount.")
            return

        database.add_payment(member["id"], amount, self.plan_var.get(), self.method_var.get())
        self.info_label.config(
            text=f"✓ PKR {amount:,.0f} recorded for {member['name']}.",
            fg=config.COLOR_SUCCESS
        )
        self.member_id_var.set("")
        self._refresh_table()
