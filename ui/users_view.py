"""Member registration (staff) and full user management (admin)."""
import tkinter as tk
from tkinter import ttk, messagebox

from ui.theme import FONT_BOLD, PALETTE, RoundedButton, make_card, make_treeview


class UsersView(ttk.Frame):
    """Create member/staff accounts and view the user directory."""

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

        container, self.tree = make_treeview(
            dir_card,
            columns=("user_id", "name", "username", "role", "active_loans"),
            headings=("User ID", "Full Name", "Username", "Role", "Active Loans"),
            widths=(90, 220, 160, 110, 110),
            height=12,
        )
        container.pack(fill="both", expand=True)

    def refresh(self):
        is_admin = self.app.current_user and self.app.current_user["role"] == "admin"
        if is_admin:
            self.header_lbl.configure(text="User Management & Members")
            self.role_combo.configure(values=["member", "librarian", "admin"], state="readonly")
            self.filter_bar.pack(fill="x", pady=(0, 8), before=self.tree.master)
        else:
            self.header_lbl.configure(text="Library Members")
            self.role_var.set("member")
            self.role_combo.configure(values=["member"], state="disabled")
            self.filter_role_var.set("member")
            self.filter_bar.pack_forget()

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
                values=(u["user_id"], u["name"], u["username"], u["role"].capitalize(), count),
                tags=(tag,),
            )

        self.count_label.configure(text=f"Showing {len(users)} account(s)")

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
