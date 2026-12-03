"""Member self-service view for borrowed books, history, and reservations."""
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

from ui.theme import FONT_BOLD, PALETTE, RoundedButton, make_card, make_treeview


class MemberView(ttk.Frame):
    """Displays a member's active loans, full borrowing history, and reservations."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.filter_var = tk.StringVar(value="all")
        self._build()

    def _build(self):
        ttk.Label(self, text="My Loans & Reservations", style="Header.TLabel").pack(anchor="w", pady=(0, 10))

        # Loans Card
        loans_outer, loans_card = make_card(self, title="My Borrowing Records", accent_color=PALETTE["teal"])
        loans_outer.pack(fill="both", expand=True, pady=(0, 12))

        filter_row = ttk.Frame(loans_card, style="Card.TFrame")
        filter_row.pack(fill="x", pady=(0, 8))

        ttk.Label(filter_row, text="Show Records:", style="Card.TLabel", font=FONT_BOLD).pack(side="left", padx=(0, 10))
        ttk.Radiobutton(
            filter_row, text="All History", variable=self.filter_var, value="all", command=self.refresh
        ).pack(side="left", padx=(0, 14))
        ttk.Radiobutton(
            filter_row, text="Active Loans Only", variable=self.filter_var, value="active", command=self.refresh
        ).pack(side="left")

        loans_container, self.loans_tree = make_treeview(
            loans_card,
            columns=("loan_id", "book_id", "title", "borrowed_on", "due_on", "returned_on", "fee"),
            headings=("Loan ID", "Book ID", "Book Title", "Borrowed", "Due Date", "Status / Returned", "Late Fee"),
            widths=(80, 80, 230, 100, 100, 120, 80),
            height=8,
        )
        loans_container.pack(fill="both", expand=True)

        # Reservations Card
        res_outer, res_card = make_card(self, title="My Reserved Books", accent_color=PALETTE["yellow"])
        res_outer.pack(fill="both", expand=True)

        ttk.Label(
            res_card,
            text="Reserved books are held for you once returned. Select a row to cancel.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        res_container, self.res_tree = make_treeview(
            res_card,
            columns=("book_id", "title", "author", "category", "availability"),
            headings=("Book ID", "Title", "Author", "Category", "Stock Status"),
            widths=(90, 240, 170, 140, 140),
            height=5,
        )
        res_container.pack(fill="both", expand=True, pady=(0, 10))

        RoundedButton(
            res_card,
            text="Cancel Selected Reservation",
            style="Secondary.TButton",
            canvas_bg=PALETTE["white"],
            command=self._cancel_reservation,
        ).pack(anchor="w")

    def refresh(self):
        user = self.app.current_user
        if not user:
            return

        book_titles = {b.book_id: b.title for b in self.app.books.get_all_books()}
        loans = (
            self.app.loans.active_loans(user["user_id"])
            if self.filter_var.get() == "active"
            else self.app.loans.history(user["user_id"])
        )

        for row in self.loans_tree.get_children():
            self.loans_tree.delete(row)

        today = datetime.now().strftime("%Y-%m-%d")
        for idx, loan in enumerate(loans):
            title = book_titles.get(loan["book_id"], "(Removed Book)")
            returned = loan["returned_on"] or "Active"
            fee_str = f"${loan['fee']:.2f}" if loan["fee"] else "-"
            is_overdue = loan["returned_on"] is None and loan["due_on"] < today
            tag = "overdue" if is_overdue else ("even" if idx % 2 == 0 else "odd")
            self.loans_tree.insert(
                "",
                "end",
                values=(loan["loan_id"], loan["book_id"], title, loan["borrowed_on"], loan["due_on"], returned, fee_str),
                tags=(tag,),
            )

        for row in self.res_tree.get_children():
            self.res_tree.delete(row)

        reserved = self.app.books.get_reserved_books(user["user_id"])
        for b in reserved:
            stock = "Ready for Checkout" if b.available else "Checked Out (Waiting)"
            self.res_tree.insert(
                "",
                "end",
                iid=b.book_id,
                values=(b.book_id, b.title, b.author, b.category, stock),
                tags=("reserved",),
            )

    def _cancel_reservation(self):
        sel = self.res_tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select a reserved book to cancel.")
            return
        book_id = sel[0]
        try:
            self.app.loans.cancel_reservation(book_id, self.app.current_user["user_id"])
        except ValueError as err:
            messagebox.showerror("Error", str(err))
            return
        self.app.set_status(f"Cancelled reservation for [{book_id}].", "success")
        self.refresh()
