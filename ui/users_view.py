"""Member registration (staff) and full user management (admin)."""
import tkinter as tk
from tkinter import ttk, messagebox

from ui.theme import FONT_BOLD, PALETTE, RoundedButton, make_card, make_treeview


class EditUserDialog(tk.Toplevel):
    """Modal dialog for an admin to edit a user's details, role, or password."""

    def __init__(self, parent, user):
        super().__init__(parent)
        self.result = None
        self.title(f"Edit User [{user['user_id']}]")
        self.configure(bg=PALETTE["bg"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        card_outer, frame = make_card(self, title=f"Edit Account ({user['user_id']})", accent_color=PALETTE["teal"])
        card_outer.pack(fill="both", expand=True, padx=14, pady=14)

        ttk.Label(frame, text="Full Name", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.name_entry = ttk.Entry(frame, width=36)
        self.name_entry.insert(0, user["name"])
        self.name_entry.pack(fill="x", pady=(4, 10))

        ttk.Label(frame, text="Username", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.user_entry = ttk.Entry(frame, width=36)
        self.user_entry.insert(0, user["username"])
        self.user_entry.pack(fill="x", pady=(4, 10))

        ttk.Label(frame, text="Account Role", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.role_combo = ttk.Combobox(frame, values=["member", "librarian", "admin"], state="readonly", width=34)
        self.role_combo.set(user["role"])
        self.role_combo.pack(fill="x", pady=(4, 10))

        ttk.Label(frame, text="New Password (leave blank to keep current)", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.pass_entry = ttk.Entry(frame, show="*", width=36)
        self.pass_entry.pack(fill="x", pady=(4, 16))

        btns = ttk.Frame(frame, style="Card.TFrame")
        btns.pack(fill="x")
        RoundedButton(
            btns, text="Cancel", style="Secondary.TButton", canvas_bg=PALETTE["white"], command=self.destroy
        ).pack(side="right", padx=(8, 0))
        RoundedButton(
            btns, text="Save Changes", style="Primary.TButton", canvas_bg=PALETTE["white"], command=self._submit
        ).pack(side="right")

        self.name_entry.focus_set()
        self.bind("<Return>", lambda _e: self._submit())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{max(x, 40)}+{max(y, 40)}")
        self.wait_window()

    def _submit(self):
        self.result = {
            "name": self.name_entry.get(),
            "username": self.user_entry.get(),
            "role": self.role_combo.get(),
            "password": self.pass_entry.get() or None,
        }
        self.destroy()


class UsersView(ttk.Frame):
    """Create member/staff accounts and manage the user directory."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.name_var = tk.StringVar()
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.role_var = tk.StringVar(value="member")
        self.filter_role_var = tk.StringVar(value="all")
        self._build()

    def _build(self):
        header_row = ttk.Frame(self)
        header_row.pack(fill="x", pady=(0, 10))
        self.header_lbl = ttk.Label(header_row, text="Members & Accounts", style="Header.TLabel")
        self.header_lbl.pack(side="left")
        self.count_label = ttk.Label(header_row, text="", style="Muted.TLabel")
        self.count_label.pack(side="right", pady=6)

        # Create Account Card
        create_outer, create_card = make_card(self, title="Register New Account", accent_color=PALETTE["teal"])
        create_outer.pack(fill="x", pady=(0, 12))

        form = ttk.Frame(create_card, style="Card.TFrame")
        form.pack(fill="x")

        ttk.Label(form, text="Full Name", style="Card.TLabel", font=FONT_BOLD).grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(form, textvariable=self.name_var, width=22).grid(row=1, column=0, sticky="ew", padx=(0, 10), pady=(4, 0))

        ttk.Label(form, text="Username", style="Card.TLabel", font=FONT_BOLD).grid(row=0, column=1, sticky="w", padx=(0, 8))
        ttk.Entry(form, textvariable=self.username_var, width=18).grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(4, 0))

        ttk.Label(form, text="Password (min 4 chars)", style="Card.TLabel", font=FONT_BOLD).grid(
            row=0, column=2, sticky="w", padx=(0, 8)
        )
        ttk.Entry(form, textvariable=self.password_var, show="*", width=18).grid(
            row=1, column=2, sticky="ew", padx=(0, 10), pady=(4, 0)
        )

        self.role_label = ttk.Label(form, text="Account Role", style="Card.TLabel", font=FONT_BOLD)
        self.role_label.grid(row=0, column=3, sticky="w", padx=(0, 8))
        self.role_combo = ttk.Combobox(
            form, textvariable=self.role_var, values=["member", "librarian", "admin"], state="readonly", width=12
        )
        self.role_combo.grid(row=1, column=3, sticky="ew", padx=(0, 12), pady=(4, 0))

        RoundedButton(
            form, text="Create Account", style="Primary.TButton", canvas_bg=PALETTE["white"], command=self._create_account
        ).grid(row=1, column=4, sticky="e", pady=(4, 0))

        for col in (0, 1, 2):
            form.grid_columnconfigure(col, weight=1)

        # Directory Card
        dir_outer, dir_card = make_card(self, title="User Directory", accent_color=PALETTE["yellow"])
        dir_outer.pack(fill="both", expand=True)

        self.filter_bar = ttk.Frame(dir_card, style="Card.TFrame")
        self.filter_bar.pack(fill="x", pady=(0, 8))

        ttk.Label(self.filter_bar, text="Filter by Role:", style="Card.TLabel", font=FONT_BOLD).pack(side="left", padx=(0, 8))
        for val, lbl in [("all", "All"), ("member", "Members"), ("librarian", "Librarians"), ("admin", "Admins")]:
            ttk.Radiobutton(
                self.filter_bar, text=lbl, variable=self.filter_role_var, value=val, command=self.refresh
            ).pack(side="left", padx=(0, 12))

        self.admin_hint = ttk.Label(
            dir_card,
            text="Select a user row to edit details/role/password or delete an account.",
            style="CardMuted.TLabel",
        )
        self.admin_hint.pack(anchor="w", pady=(0, 6))

        # Pack action bar at bottom before Treeview so buttons are always visible
        self.admin_actions = ttk.Frame(dir_card, style="Card.TFrame")
        self.admin_actions.pack(fill="x", side="bottom", pady=(10, 0))

        RoundedButton(
            self.admin_actions,
            text="Edit / Reset Password",
            style="Accent.TButton",
            canvas_bg=PALETTE["white"],
            command=self._edit_selected,
        ).pack(side="left", padx=(0, 8))
        RoundedButton(
            self.admin_actions,
            text="Delete Account",
            style="Danger.TButton",
            canvas_bg=PALETTE["white"],
            command=self._delete_selected,
        ).pack(side="left")

        container, self.tree = make_treeview(
            dir_card,
            columns=("user_id", "name", "username", "role", "active_loans"),
            headings=("User ID", "Full Name", "Username", "Role", "Active Loans"),
            widths=(90, 220, 160, 110, 110),
            height=10,
        )
        container.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self._on_double_click)

    def refresh(self):
        is_admin = self.app.current_user and self.app.current_user["role"] == "admin"
        if is_admin:
            self.header_lbl.configure(text="User Management & Accounts")
            self.role_combo.configure(values=["member", "librarian", "admin"], state="readonly")
            self.filter_bar.pack(fill="x", pady=(0, 8), before=self.admin_hint)
            self.admin_hint.pack(anchor="w", pady=(0, 6), before=self.tree.master)
            self.admin_actions.pack(fill="x", side="bottom", pady=(10, 0))
        else:
            self.header_lbl.configure(text="Library Members")
            self.role_var.set("member")
            self.role_combo.configure(values=["member"], state="disabled")
            self.filter_role_var.set("member")
            self.filter_bar.pack_forget()
            self.admin_hint.pack_forget()
            self.admin_actions.pack_forget()

        users = self.app.accounts.get_all_users()
        role_filter = self.filter_role_var.get()
        if not is_admin:
            users = [u for u in users if u["role"] == "member"]
        elif role_filter != "all":
            users = [u for u in users if u["role"] == role_filter]

        active_counts = {}
        for loan in self.app.loans.active_loans():
            active_counts[loan["member_id"]] = active_counts.get(loan["member_id"], 0) + 1

        for row in self.tree.get_children():
            self.tree.delete(row)

        for idx, u in enumerate(users):
            count = active_counts.get(u["user_id"], 0) if u["role"] == "member" else "-"
            tag = "even" if idx % 2 == 0 else "odd"
            self.tree.insert(
                "",
                "end",
                iid=u["user_id"],
                values=(u["user_id"], u["name"], u["username"], u["role"].capitalize(), count),
                tags=(tag,),
            )

        self.count_label.configure(text=f"Showing {len(users)} account(s)")

    def _selected_user_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select a user account from the table first.")
            return None
        return sel[0]

    def _on_double_click(self, _event):
        if self.app.current_user and self.app.current_user["role"] == "admin" and self.tree.selection():
            self._edit_selected()

    def _create_account(self):
        role = self.role_var.get() if self.app.current_user["role"] == "admin" else "member"
        try:
            new_user = self.app.accounts.register(
                self.name_var.get(),
                self.username_var.get(),
                self.password_var.get(),
                role=role,
                by=self.app.current_user,
            )
        except ValueError as err:
            messagebox.showerror("Account Creation Error", str(err))
            return

        self.name_var.set("")
        self.username_var.set("")
        self.password_var.set("")
        self.app.set_status(f"Created {new_user['role']} account {new_user['user_id']} ({new_user['username']}).", "success")
        self.refresh()

    def _edit_selected(self):
        user_id = self._selected_user_id()
        if not user_id:
            return
        user = self.app.accounts.get_user(user_id)
        if not user:
            self.refresh()
            return
        dlg = EditUserDialog(self, user)
        if not dlg.result:
            return
        try:
            updated = self.app.accounts.update_user(
                user_id,
                name=dlg.result["name"],
                username=dlg.result["username"],
                role=dlg.result["role"],
                password=dlg.result["password"],
                by=self.app.current_user,
            )
        except ValueError as err:
            messagebox.showerror("Update Failed", str(err))
            return

        if updated["user_id"] == self.app.current_user["user_id"]:
            self.app.current_user = updated
            self.app.user_badge.set_text(
                f"User: {updated['name']} ({updated['role'].upper()})",
                bg_color=PALETTE["teal_soft"],
                fg_color=PALETTE["teal_dark"],
            )
        self.app.set_status(f"Updated account {updated['user_id']} ({updated['username']}).", "success")
        self.refresh()

    def _delete_selected(self):
        user_id = self._selected_user_id()
        if not user_id:
            return
        if self.app.loans.active_loans(user_id):
            messagebox.showerror("Cannot Delete", "This user has active borrowed books. Return them first.")
            return
        target = self.app.accounts.get_user(user_id)
        if not target:
            self.refresh()
            return
        if not messagebox.askyesno(
            "Confirm Account Deletion",
            f"Delete account {target['user_id']} ({target['name']} — {target['role']})?",
        ):
            return
        try:
            self.app.accounts.delete_user(user_id, by=self.app.current_user)
        except ValueError as err:
            messagebox.showerror("Delete Failed", str(err))
            return

        # Clear any reservations held by the deleted user
        for b in self.app.books.get_reserved_books(user_id):
            self.app.loans.cancel_reservation(b.book_id)

        self.app.set_status(f"Deleted account {target['user_id']} ({target['username']}).", "success")
        self.refresh()
