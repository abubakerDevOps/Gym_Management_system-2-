"""
gui/members_frame.py
Full CRUD screen for gym members: add, search, edit, delete, and renew membership.
"""

import tkinter as tk
from tkinter import ttk, messagebox

import config
import database
from utils import PrimaryButton, is_valid_name, is_valid_phone, is_valid_email, is_valid_age


class MembersFrame(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=config.COLOR_BG)
        self.dashboard = dashboard
        self.selected_member_id = None
        self._build_ui()

    # ------------------------------------------------------------------
    def _build_ui(self):
        header = tk.Frame(self, bg=config.COLOR_BG)
        header.pack(fill="x", padx=30, pady=(26, 10))
        tk.Label(
            header, text="Members", font=config.FONT_TITLE,
            bg=config.COLOR_BG, fg=config.COLOR_TEXT_DARK
        ).pack(anchor="w")

        body = tk.Frame(self, bg=config.COLOR_BG)
        body.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # ---------------- Left: search + table ----------------
        left = tk.Frame(body, bg=config.COLOR_CARD)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        search_row = tk.Frame(left, bg=config.COLOR_CARD)
        search_row.pack(fill="x", padx=14, pady=14)
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(
            search_row, textvariable=self.search_var, font=config.FONT_NORMAL,
            relief="solid", bd=1
        )
        search_entry.pack(side="left", fill="x", expand=True, ipady=5)
        search_entry.bind("<KeyRelease>", lambda e: self._refresh_table())
        tk.Label(
            search_row, text="🔍 Search by name, phone, or ID",
            font=(config.FONT_FAMILY, 8), bg=config.COLOR_CARD, fg=config.COLOR_TEXT_MUTED
        ).pack(side="left", padx=8)

        columns = ("id", "name", "phone", "plan", "expiry_date", "status")
        self.tree = ttk.Treeview(
            left, columns=columns, show="headings", style="Custom.Treeview"
        )
        headings = ["ID", "Name", "Phone", "Plan", "Expiry", "Status"]
        widths = [40, 170, 110, 100, 100, 80]
        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

        self.tree.tag_configure("expired", foreground=config.COLOR_DANGER)
        self.tree.tag_configure("active", foreground=config.COLOR_SUCCESS)

        # ---------------- Right: form panel ----------------
        right = tk.Frame(body, bg=config.COLOR_CARD)
        right.grid(row=0, column=1, sticky="nsew")

        form_inner = tk.Frame(right, bg=config.COLOR_CARD)
        form_inner.pack(fill="both", expand=True, padx=18, pady=18)

        self.form_title = tk.Label(
            form_inner, text="Add New Member", font=config.FONT_HEADING,
            bg=config.COLOR_CARD, fg=config.COLOR_TEXT_DARK
        )
        self.form_title.pack(anchor="w", pady=(0, 12))

        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.gender_var = tk.StringVar(value="Male")
        self.age_var = tk.StringVar()
        self.address_var = tk.StringVar()
        self.plan_var = tk.StringVar(value=list(config.MEMBERSHIP_PLANS.keys())[0])

        self._labeled_entry(form_inner, "Full Name *", self.name_var)
        self._labeled_entry(form_inner, "Phone", self.phone_var)
        self._labeled_entry(form_inner, "Email", self.email_var)

        tk.Label(form_inner, text="Gender", font=config.FONT_NORMAL_BOLD,
                 bg=config.COLOR_CARD, anchor="w").pack(fill="x", pady=(8, 2))
        gender_box = ttk.Combobox(
            form_inner, textvariable=self.gender_var, state="readonly",
            values=["Male", "Female", "Other"]
        )
        gender_box.pack(fill="x")

        self._labeled_entry(form_inner, "Age", self.age_var)
        self._labeled_entry(form_inner, "Address", self.address_var)

        tk.Label(form_inner, text="Membership Plan", font=config.FONT_NORMAL_BOLD,
                 bg=config.COLOR_CARD, anchor="w").pack(fill="x", pady=(8, 2))
        plan_box = ttk.Combobox(
            form_inner, textvariable=self.plan_var, state="readonly",
            values=list(config.MEMBERSHIP_PLANS.keys())
        )
        plan_box.pack(fill="x")

        btn_row = tk.Frame(form_inner, bg=config.COLOR_CARD)
        btn_row.pack(fill="x", pady=(18, 6))

        self.save_btn = PrimaryButton(btn_row, "Save Member", command=self._save_member)
        self.save_btn.pack(fill="x", ipady=4, pady=4)

        self.renew_btn = PrimaryButton(
            btn_row, "Renew Membership", command=self._renew_member,
            bg="#2563eb"
        )
        self.renew_btn.pack(fill="x", ipady=4, pady=4)

        self.delete_btn = PrimaryButton(
            btn_row, "Delete Member", command=self._delete_member,
            bg=config.COLOR_DANGER
        )
        self.delete_btn.pack(fill="x", ipady=4, pady=4)

        clear_btn = tk.Button(
            btn_row, text="Clear / New", font=config.FONT_NORMAL,
            bg=config.COLOR_BG, fg=config.COLOR_TEXT_DARK, relief="flat",
            cursor="hand2", command=self._clear_form
        )
        clear_btn.pack(fill="x", ipady=4, pady=4)

        self._refresh_table()

    def _labeled_entry(self, parent, label, var):
        tk.Label(parent, text=label, font=config.FONT_NORMAL_BOLD,
                 bg=config.COLOR_CARD, anchor="w").pack(fill="x", pady=(8, 2))
        entry = tk.Entry(parent, textvariable=var, font=config.FONT_NORMAL,
                          relief="solid", bd=1)
        entry.pack(fill="x", ipady=4)
        return entry

    # ------------------------------------------------------------------
    def on_show(self):
        self._refresh_table()

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for m in database.get_all_members(self.search_var.get().strip() or None):
            tag = "expired" if m["status"] == "Expired" else "active"
            self.tree.insert("", "end", values=(
                m["id"], m["name"], m["phone"] or "-", m["plan"],
                m["expiry_date"], m["status"]
            ), tags=(tag,))

    def _on_row_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0])["values"]
        member_id = values[0]
        member = database.get_member_by_id(member_id)
        if not member:
            return

        self.selected_member_id = member_id
        self.form_title.config(text=f"Edit Member #{member_id}")
        self.name_var.set(member["name"])
        self.phone_var.set(member["phone"] or "")
        self.email_var.set(member["email"] or "")
        self.gender_var.set(member["gender"] or "Male")
        self.age_var.set(str(member["age"]) if member["age"] else "")
        self.address_var.set(member["address"] or "")
        self.plan_var.set(member["plan"])

    # ------------------------------------------------------------------
    def _validate_form(self):
        if not is_valid_name(self.name_var.get()):
            messagebox.showerror("Validation Error", "Please enter a valid name.")
            return False
        if not is_valid_phone(self.phone_var.get()):
            messagebox.showerror("Validation Error", "Please enter a valid phone number.")
            return False
        if not is_valid_email(self.email_var.get()):
            messagebox.showerror("Validation Error", "Please enter a valid email address.")
            return False
        if not is_valid_age(self.age_var.get()):
            messagebox.showerror("Validation Error", "Please enter a valid age (1-119).")
            return False
        return True

    def _save_member(self):
        if not self._validate_form():
            return

        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        gender = self.gender_var.get()
        age = int(self.age_var.get()) if self.age_var.get().strip() else None
        address = self.address_var.get().strip()
        plan = self.plan_var.get()

        if self.selected_member_id is None:
            # New member: also record their first payment automatically
            price, duration = config.MEMBERSHIP_PLANS[plan]
            member_id = database.add_member(
                name, phone, email, gender, age, address, plan, duration
            )
            database.add_payment(member_id, price, plan, "Cash")
            messagebox.showinfo("Success", f"Member '{name}' added successfully.")
        else:
            database.update_member(
                self.selected_member_id, name, phone, email, gender, age, address
            )
            messagebox.showinfo("Success", f"Member '{name}' updated successfully.")

        self._clear_form()
        self._refresh_table()

    def _renew_member(self):
        if self.selected_member_id is None:
            messagebox.showwarning("No Selection", "Select a member from the table first.")
            return
        plan = self.plan_var.get()
        price, duration = config.MEMBERSHIP_PLANS[plan]
        new_expiry = database.renew_membership(self.selected_member_id, plan, duration)
        database.add_payment(self.selected_member_id, price, plan, "Cash")
        messagebox.showinfo(
            "Membership Renewed",
            f"New expiry date: {new_expiry.isoformat()}\nPayment of PKR {price:,} recorded."
        )
        self._clear_form()
        self._refresh_table()

    def _delete_member(self):
        if self.selected_member_id is None:
            messagebox.showwarning("No Selection", "Select a member from the table first.")
            return
        if messagebox.askyesno("Confirm Delete", "This will permanently delete the member "
                                                  "and their records. Continue?"):
            database.delete_member(self.selected_member_id)
            self._clear_form()
            self._refresh_table()

    def _clear_form(self):
        self.selected_member_id = None
        self.form_title.config(text="Add New Member")
        self.name_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.gender_var.set("Male")
        self.age_var.set("")
        self.address_var.set("")
        self.plan_var.set(list(config.MEMBERSHIP_PLANS.keys())[0])
        for sel in self.tree.selection():
            self.tree.selection_remove(sel)
