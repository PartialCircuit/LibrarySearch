"""Staff circulation desk: checkout, returns, active & overdue loan tracking."""
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

from fees import generate_due_date
from ui.theme import FONT_BOLD, PALETTE, RoundedButton, make_card, make_treeview


class CirculationView(ttk.Frame):
    """Allows staff to check out books, return books, and monitor overdue loans."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.book_map = {}
        self.member_map = {}
        self.filter_var = tk.StringVar(value="active")
        self._build()

    def _build(self):
        ttk.Label(self, text="Circulation Desk (Checkout & Returns)", style="Header.TLabel").pack(
            anchor="w", pady=(0, 10)
        )

        # Checkout Card
        checkout_outer, checkout_card = make_card(self, title="Check Out a Book", accent_color=PALETTE["teal"])
        checkout_outer.pack(fill="x", pady=(0, 12))

        form = ttk.Frame(checkout_card, style="Card.TFrame")
        form.pack(fill="x")

        ttk.Label(form, text="Available Book:", style="Card.TLabel", font=FONT_BOLD).grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=4
        )
        self.book_combo = ttk.Combobox(form, state="readonly", width=40)
        self.book_combo.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=4)

        ttk.Label(form, text="Member:", style="Card.TLabel", font=FONT_BOLD).grid(
            row=0, column=2, sticky="w", padx=(0, 8), pady=4
        )
        self.member_combo = ttk.Combobox(form, state="readonly", width=28)
        self.member_combo.grid(row=0, column=3, sticky="ew", padx=(0, 12), pady=4)

        RoundedButton(
            form, text="Check Out", style="Primary.TButton", canvas_bg=PALETTE["white"], command=self._checkout
        ).grid(row=0, column=4, sticky="e", pady=4)

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        self.due_preview = ttk.Label(
            checkout_card,
            text=f"Standard 14-day loan due date: {generate_due_date()}",
            style="CardMuted.TLabel",
        )
        self.due_preview.pack(anchor="w", pady=(6, 0))

        # Loans Table Card
        loans_outer, loans_card = make_card(self, title="Borrowing Records & Returns", accent_color=PALETTE["yellow"])
        loans_outer.pack(fill="both", expand=True)

        top_controls = ttk.Frame(loans_card, style="Card.TFrame")
        top_controls.pack(fill="x", pady=(0, 8))

        ttk.Label(top_controls, text="Show View:", style="Card.TLabel", font=FONT_BOLD).pack(side="left", padx=(0, 10))
        for value, text in [("active", "Active Loans"), ("overdue", "Overdue Only"), ("all", "All History")]:
            ttk.Radiobutton(
                top_controls, text=text, variable=self.filter_var, value=value, command=self.refresh
            ).pack(side="left", padx=(0, 14))

        RoundedButton(
            top_controls,
            text="Return Selected Book",
            style="Accent.TButton",
            canvas_bg=PALETTE["white"],
            command=self._return_selected,
        ).pack(side="right")

        ttk.Label(
            loans_card,
            text="Select an active loan below and click 'Return Selected Book' to check it back in.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(0, 6))

        container, self.tree = make_treeview(
            loans_card,
            columns=("loan_id", "book", "member", "borrowed_on", "due_on", "returned_on", "fee"),
            headings=("Loan ID", "Book", "Member", "Borrowed", "Due Date", "Returned / Status", "Late Fee"),
            widths=(80, 220, 160, 95, 95, 130, 80),
            height=11,
        )
        container.pack(fill="both", expand=True)

    def refresh(self):
        self.due_preview.configure(text=f"Standard 14-day loan due date: {generate_due_date()}")

        available_books = self.app.books.get_available_books()
        self.book_map = {}
        book_labels = []
        for b in available_books:
            note = f" [Reserved: {b.reserved_by}]" if b.reserved_by else ""
            label = f"[{b.book_id}] {b.title} — {b.author}{note}"
            self.book_map[label] = b.book_id
            book_labels.append(label)
        self.book_combo["values"] = book_labels
        if book_labels:
            self.book_combo.current(0)
        else:
            self.book_combo.set("No available books in stock")

        members = self.app.accounts.get_members()
        self.member_map = {f"{m['user_id']} — {m['name']} (@{m['username']})": m["user_id"] for m in members}
        member_labels = list(self.member_map.keys())
        self.member_combo["values"] = member_labels
        if member_labels:
            self.member_combo.current(0)
        else:
            self.member_combo.set("No registered members")

        # Populate loans tree
        for row in self.tree.get_children():
            self.tree.delete(row)

        all_books = {b.book_id: b.title for b in self.app.books.get_all_books()}
        all_users = {u["user_id"]: u["name"] for u in self.app.accounts.get_all_users()}
        today = datetime.now().strftime("%Y-%m-%d")

        mode = self.filter_var.get()
        if mode == "active":
            records = self.app.loans.active_loans()
        elif mode == "overdue":
            records = self.app.loans.overdue_loans()
        else:
            records = self.app.loans.history()

        for idx, loan in enumerate(records):
            book_disp = f"[{loan['book_id']}] {all_books.get(loan['book_id'], 'Unknown')}"
            member_disp = f"{loan['member_id']} — {all_users.get(loan['member_id'], 'Unknown')}"
            is_overdue = loan["returned_on"] is None and loan["due_on"] < today

            if loan["returned_on"]:
                status_disp = f"Returned {loan['returned_on']}"
            elif is_overdue:
                days = (datetime.now().date() - datetime.strptime(loan["due_on"], "%Y-%m-%d").date()).days
                status_disp = f"OVERDUE ({days}d)"
            else:
                status_disp = "Active"

            fee_disp = f"${loan['fee']:.2f}" if loan["fee"] else "-"
            tag = "overdue" if is_overdue else ("even" if idx % 2 == 0 else "odd")
            self.tree.insert(
                "",
                "end",
                iid=loan["loan_id"],
                values=(loan["loan_id"], book_disp, member_disp, loan["borrowed_on"], loan["due_on"], status_disp, fee_disp),
                tags=(tag,),
            )

    def _checkout(self):
        book_label = self.book_combo.get()
        member_label = self.member_combo.get()
        if book_label not in self.book_map:
            messagebox.showinfo("No Book Selected", "There are no available books selected to check out.")
            return
        if member_label not in self.member_map:
            messagebox.showinfo("No Member Selected", "Please register/select a library member first.")
            return

        try:
            loan = self.app.loans.checkout(self.book_map[book_label], self.member_map[member_label])
        except ValueError as err:
            messagebox.showerror("Checkout Error", str(err))
            return

        self.app.set_status(
            f"Checked out [{loan['book_id']}] to {loan['member_id']} (Due {loan['due_on']}).", "success"
        )
        self.refresh()

    def _return_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select an active loan to return.")
            return
        loan_id = sel[0]
        try:
            loan = self.app.loans.return_book(loan_id)
        except ValueError as err:
            messagebox.showerror("Return Error", str(err))
            return

        if loan["fee"]:
            messagebox.showwarning(
                "Returned with Late Fee",
                f"Loan {loan['loan_id']} returned.\nLate fee due: ${loan['fee']:.2f}",
            )
            self.app.set_status(f"Returned {loan['loan_id']} — Late fee: ${loan['fee']:.2f}.", "success")
        else:
            self.app.set_status(f"Returned {loan['loan_id']} on time. Book is back in stock.", "success")
        self.refresh()
