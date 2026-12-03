"""Catalog, search, reservation, and book CRUD view."""
import tkinter as tk
from tkinter import ttk, messagebox

from ui.theme import FONT_BOLD, PALETTE, RoundedButton, make_card, make_treeview


class BookDialog(tk.Toplevel):
    """Modal dialog for adding or editing a book."""

    def __init__(self, parent, title_text, book=None):
        super().__init__(parent)
        self.result = None
        self.book = book
        self.title(title_text)
        self.configure(bg=PALETTE["bg"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        card_outer, frame = make_card(self, title=title_text, accent_color=PALETTE["teal"])
        card_outer.pack(fill="both", expand=True, padx=14, pady=14)

        ttk.Label(frame, text="Book ID (e.g., B001)", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.id_entry = ttk.Entry(frame, width=38)
        self.id_entry.pack(fill="x", pady=(4, 10))

        ttk.Label(frame, text="Book Title", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.title_entry = ttk.Entry(frame, width=38)
        self.title_entry.pack(fill="x", pady=(4, 10))

        ttk.Label(frame, text="Author Name", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.author_entry = ttk.Entry(frame, width=38)
        self.author_entry.pack(fill="x", pady=(4, 10))

        ttk.Label(frame, text="Category / Genre", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.category_entry = ttk.Entry(frame, width=38)
        self.category_entry.pack(fill="x", pady=(4, 16))

        if book:
            self.id_entry.insert(0, book.book_id)
            self.id_entry.configure(state="disabled")
            self.title_entry.insert(0, book.title)
            self.author_entry.insert(0, book.author)
            self.category_entry.insert(0, book.category)
            self.title_entry.focus_set()
        else:
            self.id_entry.focus_set()

        btns = ttk.Frame(frame, style="Card.TFrame")
        btns.pack(fill="x")
        RoundedButton(
            btns, text="Cancel", style="Secondary.TButton", canvas_bg=PALETTE["white"], command=self.destroy
        ).pack(side="right", padx=(8, 0))
        RoundedButton(
            btns, text="Save Book", style="Primary.TButton", canvas_bg=PALETTE["white"], command=self._submit
        ).pack(side="right")

        self.bind("<Return>", lambda _e: self._submit())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(x, 40)}+{max(y, 40)}")
        self.wait_window()

    def _submit(self):
        self.result = {
            "book_id": self.id_entry.get().strip(),
            "title": self.title_entry.get().strip(),
            "author": self.author_entry.get().strip(),
            "category": self.category_entry.get().strip(),
        }
        self.destroy()


class MemberPickerDialog(tk.Toplevel):
    """Modal dialog for staff to choose a member when reserving a book."""

    def __init__(self, parent, members):
        super().__init__(parent)
        self.selected_member_id = None
        self.title("Select Member")
        self.configure(bg=PALETTE["bg"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        card_outer, frame = make_card(self, title="Reserve Book for Member", accent_color=PALETTE["yellow"])
        card_outer.pack(fill="both", expand=True, padx=14, pady=14)

        ttk.Label(frame, text="Choose Member:", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.member_map = {f"{m['user_id']} — {m['name']} (@{m['username']})": m["user_id"] for m in members}
        self.combo = ttk.Combobox(frame, values=list(self.member_map.keys()), state="readonly", width=40)
        self.combo.pack(fill="x", pady=(4, 16))
        if self.member_map:
            self.combo.current(0)

        btns = ttk.Frame(frame, style="Card.TFrame")
        btns.pack(fill="x")
        RoundedButton(
            btns, text="Cancel", style="Secondary.TButton", canvas_bg=PALETTE["white"], command=self.destroy
        ).pack(side="right", padx=(8, 0))
        RoundedButton(
            btns, text="Confirm Reservation", style="Accent.TButton", canvas_bg=PALETTE["white"], command=self._confirm
        ).pack(side="right")

        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(x, 40)}+{max(y, 40)}")
        self.wait_window()

    def _confirm(self):
        choice = self.combo.get()
        if choice in self.member_map:
            self.selected_member_id = self.member_map[choice]
        self.destroy()


class CatalogView(ttk.Frame):
    """Searchable book catalog with role-aware CRUD and reservation actions."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.search_var = tk.StringVar()
        self.field_var = tk.StringVar(value="title")
        self.available_only_var = tk.BooleanVar(value=False)
        self._build()

    def _build(self):
        header_row = ttk.Frame(self)
        header_row.pack(fill="x", pady=(0, 10))
        ttk.Label(header_row, text="Book Catalog & Search", style="Header.TLabel").pack(side="left")
        self.count_label = ttk.Label(header_row, text="", style="Muted.TLabel")
        self.count_label.pack(side="right", pady=6)

        # Search & Filter Card
        filter_outer, filter_card = make_card(self, title="Search & Filter Books", accent_color=PALETTE["teal"])
        filter_outer.pack(fill="x", pady=(0, 12))

        controls = ttk.Frame(filter_card, style="Card.TFrame")
        controls.pack(fill="x")

        ttk.Label(controls, text="Search Query:", style="Card.TLabel", font=FONT_BOLD).pack(side="left", padx=(0, 6))
        search_entry = ttk.Entry(controls, textvariable=self.search_var, width=28)
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_var.trace_add("write", lambda *_: self.refresh())

        ttk.Label(controls, text="Search Field:", style="Card.TLabel", font=FONT_BOLD).pack(side="left", padx=(0, 6))
        field_box = ttk.Combobox(
            controls,
            textvariable=self.field_var,
            values=["title", "author", "category"],
            state="readonly",
            width=11,
        )
        field_box.pack(side="left", padx=(0, 12))
        field_box.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Checkbutton(
            controls,
            text="Available Only",
            variable=self.available_only_var,
            command=self.refresh,
        ).pack(side="left", padx=(0, 12))

        RoundedButton(
            controls, text="Clear Filters", style="Secondary.TButton", canvas_bg=PALETTE["white"], command=self._clear_filters
        ).pack(side="left")

        # Action Bar (packed side="bottom" before table so buttons stay visible on smaller screens)
        self.action_bar = ttk.Frame(self)
        self.action_bar.pack(fill="x", side="bottom", pady=(6, 0))

        # Table Card
        table_outer, table_card = make_card(self, title="Library Book Inventory", accent_color=PALETTE["yellow"])
        table_outer.pack(fill="both", expand=True, pady=(0, 6))

        self.table_hint = ttk.Label(
            table_card,
            text="Select a book row below to reserve, cancel a reservation, or manage inventory.",
            style="CardMuted.TLabel",
        )
        self.table_hint.pack(anchor="w", pady=(0, 8))

        container, self.tree = make_treeview(
            table_card,
            columns=("book_id", "title", "author", "category", "status", "reserved_by"),
            headings=("Book ID", "Title", "Author", "Category", "Availability", "Reserved By"),
            widths=(90, 240, 170, 140, 110, 110),
            height=11,
        )
        container.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self._on_double_click)

        self.reserve_btn = RoundedButton(
            self.action_bar, text="Reserve Selected", style="Accent.TButton", canvas_bg=PALETTE["bg"], command=self._reserve_selected
        )
        self.cancel_res_btn = RoundedButton(
            self.action_bar, text="Cancel Reservation", style="Secondary.TButton", canvas_bg=PALETTE["bg"], command=self._cancel_reservation
        )
        self.mgmt_label = ttk.Label(self.action_bar, text="Book Management:", style="Muted.TLabel", font=FONT_BOLD)
        self.add_btn = RoundedButton(
            self.action_bar, text="+ Add Book", style="Primary.TButton", canvas_bg=PALETTE["bg"], command=self._add_book
        )
        self.edit_btn = RoundedButton(
            self.action_bar, text="Edit Book", style="Secondary.TButton", canvas_bg=PALETTE["bg"], command=self._edit_selected
        )
        self.remove_btn = RoundedButton(
            self.action_bar, text="Remove Book", style="Danger.TButton", canvas_bg=PALETTE["bg"], command=self._remove_selected
        )

    def _clear_filters(self):
        self.search_var.set("")
        self.field_var.set("title")
        self.available_only_var.set(False)
        self.refresh()

    def _layout_actions(self):
        for widget in self.action_bar.winfo_children():
            widget.pack_forget()
        self.reserve_btn.pack(side="left", padx=(0, 8))
        if self.app.current_user is None:
            self.table_hint.configure(
                text="Browse & search our collection as a Visitor. Sign in with a member account to reserve or borrow books."
            )
            return

        self.cancel_res_btn.pack(side="left", padx=(0, 8))
        if self.app.is_staff():
            self.table_hint.configure(
                text="Select a book row to reserve/manage, or double-click a row to edit its details."
            )
            self.remove_btn.pack(side="right")
            self.edit_btn.pack(side="right", padx=(0, 8))
            self.add_btn.pack(side="right", padx=(0, 8))
            self.mgmt_label.pack(side="right", padx=(0, 8), pady=6)
        else:
            self.table_hint.configure(
                text="Select a book row below to reserve it or cancel your existing reservation."
            )

    def refresh(self):
        self._layout_actions()
        query = self.search_var.get().strip()
        field = self.field_var.get()
        books = self.app.books.search_books(query, field) if query else self.app.books.get_all_books()
        if self.available_only_var.get():
            books = [b for b in books if b.available]

        for row in self.tree.get_children():
            self.tree.delete(row)

        user = self.app.current_user
        for idx, b in enumerate(books):
            status = "Available" if b.available else "Borrowed"
            if not b.reserved_by:
                reserved_text = "-"
            elif user is None:
                reserved_text = "Reserved"
            elif self.app.is_staff():
                reserved_text = b.reserved_by
            elif b.reserved_by == user["user_id"]:
                reserved_text = "You"
            else:
                reserved_text = "Another Member"

            tag = "reserved" if b.reserved_by else ("even" if idx % 2 == 0 else "odd")
            self.tree.insert(
                "",
                "end",
                iid=b.book_id,
                values=(b.book_id, b.title, b.author, b.category, status, reserved_text),
                tags=(tag,),
            )

        avail_count = sum(1 for b in books if b.available)
        self.count_label.configure(text=f"Showing {len(books)} book(s)  •  {avail_count} available")

    def _selected_book_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select a book from the table first.")
            return None
        return sel[0]

    def _on_double_click(self, _event):
        if self.app.is_staff() and self.tree.selection():
            self._edit_selected()

    def _add_book(self):
        dlg = BookDialog(self, "Add New Book")
        if not dlg.result:
            return
        try:
            self.app.books.add_book(**dlg.result)
        except ValueError as err:
            messagebox.showerror("Cannot Add Book", str(err))
            return
        self.app.set_status(f"Added book [{dlg.result['book_id']}] {dlg.result['title']}.", "success")
        self.refresh()

    def _edit_selected(self):
        book_id = self._selected_book_id()
        if not book_id:
            return
        book = self.app.books.get_book(book_id)
        if not book:
            self.refresh()
            return
        dlg = BookDialog(self, f"Edit Book [{book.book_id}]", book=book)
        if not dlg.result:
            return
        if not all([dlg.result["title"], dlg.result["author"], dlg.result["category"]]):
            messagebox.showerror("Validation Error", "Title, author, and category cannot be empty.")
            return
        self.app.books.update_book(
            book.book_id,
            title=dlg.result["title"],
            author=dlg.result["author"],
            category=dlg.result["category"],
        )
        self.app.set_status(f"Updated book [{book.book_id}].", "success")
        self.refresh()

    def _remove_selected(self):
        book_id = self._selected_book_id()
        if not book_id:
            return
        for loan in self.app.loans.active_loans():
            if loan["book_id"].lower() == book_id.lower():
                messagebox.showerror("Cannot Remove", "Cannot remove a book that is currently checked out.")
                return
        if not messagebox.askyesno("Confirm Removal", f"Remove book [{book_id}] permanently?"):
            return
        self.app.books.remove_book(book_id)
        self.app.set_status(f"Removed book [{book_id}].", "success")
        self.refresh()

    def _reserve_selected(self):
        user = self.app.current_user
        if not user:
            if messagebox.askyesno(
                "Sign In Required",
                "Please sign in with a member account to reserve books.\n\nOpen Sign In screen now?",
            ):
                self.app.show_auth()
            return
        book_id = self._selected_book_id()
        if not book_id:
            return
        if user["role"] == "member":
            member_id = user["user_id"]
        else:
            members = self.app.accounts.get_members()
            if not members:
                messagebox.showinfo("No Members", "Register a member before reserving a book.")
                return
            picker = MemberPickerDialog(self, members)
            if not picker.selected_member_id:
                return
            member_id = picker.selected_member_id
        try:
            book = self.app.loans.reserve_book(book_id, member_id)
        except ValueError as err:
            messagebox.showerror("Reservation Error", str(err))
            return
        self.app.set_status(f"Reserved [{book.book_id}] {book.title} for {book.reserved_by}.", "success")
        self.refresh()

    def _cancel_reservation(self):
        book_id = self._selected_book_id()
        if not book_id:
            return
        user = self.app.current_user
        member_id = user["user_id"] if user["role"] == "member" else None
        try:
            self.app.loans.cancel_reservation(book_id, member_id=member_id)
        except ValueError as err:
            messagebox.showerror("Cancel Reservation Error", str(err))
            return
        self.app.set_status(f"Cancelled reservation on [{book_id}].", "success")
        self.refresh()
