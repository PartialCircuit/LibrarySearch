"""Main Tkinter application shell with role-based sidebar navigation."""
import tkinter as tk
from tkinter import ttk

from accounts import AccountManager
from books import BookManager
from loans import LoanManager
from ui.auth_view import AuthView
from ui.catalog_view import CatalogView
from ui.circulation_view import CirculationView
from ui.member_view import MemberView
from ui.reports_view import ReportsView
from ui.theme import FONT_BOLD, FONT_SMALL, PALETTE, RoundedBadge, RoundedButton, apply_theme
from ui.users_view import UsersView


class LibraryApp(tk.Tk):
    """Top-level GUI window coordinating authentication and role-based views."""

    def __init__(self):
        super().__init__()
        self.title("Library Management System")
        self.geometry("1140x720")
        self.minsize(940, 620)

        apply_theme(self)

        self.books = BookManager()
        self.accounts = AccountManager()
        self.loans = LoanManager(self.books, self.accounts)
        self.current_user = None

        self.root_container = ttk.Frame(self)
        self.root_container.pack(fill="both", expand=True)

        self.auth_view = AuthView(self.root_container, self)
        self.shell_frame = ttk.Frame(self.root_container)

        self._build_shell()
        self.enter_visitor_mode()

    def _build_shell(self):
        # Top white header bar with teal bottom border
        topbar = tk.Frame(self.shell_frame, bg=PALETTE["white"], height=58)
        topbar.pack(fill="x", side="top")
        topbar.pack_propagate(False)
        tk.Frame(self.shell_frame, bg=PALETTE["border"], height=1).pack(fill="x", side="top")

        tk.Label(
            topbar,
            text="LibrarySearch",
            bg=PALETTE["white"],
            fg=PALETTE["teal_dark"],
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left", padx=(18, 8))

        RoundedBadge(
            topbar,
            text="Management Suite",
            bg_color=PALETTE["yellow"],
            fg_color=PALETTE["teal_dark"],
            canvas_bg=PALETTE["white"],
            font=FONT_SMALL,
            height=24,
            radius=11,
        ).pack(side="left")

        self.auth_action_btn = RoundedButton(
            topbar,
            text="Sign In / Register",
            style="Accent.TButton",
            canvas_bg=PALETTE["white"],
            height=32,
            command=self.show_auth,
        )
        self.auth_action_btn.pack(side="right", padx=16, pady=12)

        self.user_badge = RoundedBadge(
            topbar,
            text="Visitor (Browsing)",
            bg_color=PALETTE["yellow_soft"],
            fg_color=PALETTE["yellow_text"],
            canvas_bg=PALETTE["white"],
            font=FONT_BOLD,
            height=30,
            radius=12,
        )
        self.user_badge.pack(side="right", pady=12)

        # Body: Deep Teal Sidebar + Content Area
        body = ttk.Frame(self.shell_frame)
        body.pack(fill="both", expand=True)

        self.sidebar = ttk.Frame(body, style="Sidebar.TFrame", width=230)
        self.sidebar.pack(fill="y", side="left")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="NAVIGATION MENU",
            bg=PALETTE["teal_dark"],
            fg=PALETTE["yellow"],
            font=FONT_SMALL,
            anchor="w",
            padx=18,
            pady=14,
        ).pack(fill="x")

        self.nav_buttons_frame = ttk.Frame(self.sidebar, style="Sidebar.TFrame")
        self.nav_buttons_frame.pack(fill="both", expand=True)

        self.content = ttk.Frame(body, padding=18)
        self.content.pack(fill="both", expand=True, side="left")

        # Views inside content area
        self.views = {
            "catalog": CatalogView(self.content, self),
            "my_loans": MemberView(self.content, self),
            "circulation": CirculationView(self.content, self),
            "users": UsersView(self.content, self),
            "reports": ReportsView(self.content, self),
        }
        self.nav_buttons = {}
        self.active_view_key = None

        # Bottom status bar
        self.status_bar = tk.Label(
            self.shell_frame,
            text="Status: Ready.",
            bg=PALETTE["teal_dark"],
            fg=PALETTE["white"],
            font=FONT_SMALL,
            anchor="w",
            padx=14,
            pady=5,
        )
        self.status_bar.pack(fill="x", side="bottom")

    def is_staff(self):
        return bool(self.current_user and self.current_user["role"] in {"admin", "librarian"})

    def enter_visitor_mode(self):
        self.current_user = None
        self.auth_view.pack_forget()
        self.shell_frame.pack(fill="both", expand=True)

        self.user_badge.set_text("Visitor (Read-Only)", bg_color=PALETTE["yellow_soft"], fg_color=PALETTE["yellow_text"])
        self.auth_action_btn.configure(text="Sign In / Register", style="Accent.TButton", command=self.show_auth)
        self._build_sidebar_menu()
        self.show_view("catalog")
        if not self.accounts.get_all_users():
            self.set_status("Browsing as Visitor. No accounts yet — click Sign In / Register to create the first Admin.", "info")
        else:
            self.set_status("Browsing as Visitor. Sign in or register to borrow or reserve books.", "info")

    def show_auth(self):
        self.shell_frame.pack_forget()
        self.auth_view.pack(fill="both", expand=True)
        self.auth_view.refresh()

    def on_login(self, user):
        self.current_user = user
        self.auth_view.pack_forget()
        self.shell_frame.pack(fill="both", expand=True)

        self.user_badge.set_text(
            f"User: {user['name']} ({user['role'].upper()})",
            bg_color=PALETTE["teal_soft"],
            fg_color=PALETTE["teal_dark"],
        )
        self.auth_action_btn.configure(text="Logout", style="Secondary.TButton", command=self.logout)
        self._build_sidebar_menu()
        self.show_view("catalog")
        self.set_status(f"Signed in as {user['name']} ({user['role']}).", "info")

    def logout(self):
        self.enter_visitor_mode()
        self.set_status("Signed out. Now browsing as Visitor.", "info")

    def _build_sidebar_menu(self):
        for child in self.nav_buttons_frame.winfo_children():
            child.destroy()
        self.nav_buttons.clear()

        if self.current_user is None:
            btn_catalog = RoundedButton(
                self.nav_buttons_frame,
                text="Catalog & Search",
                style="ActiveSidebar.TButton",
                canvas_bg=PALETTE["teal_dark"],
                height=38,
                radius=10,
                command=lambda: self.show_view("catalog"),
            )
            btn_catalog.pack(fill="x", pady=3, padx=10)
            self.nav_buttons["catalog"] = btn_catalog

            btn_auth = RoundedButton(
                self.nav_buttons_frame,
                text="Sign In / Register",
                style="Sidebar.TButton",
                canvas_bg=PALETTE["teal_dark"],
                height=38,
                radius=10,
                command=self.show_auth,
            )
            btn_auth.pack(fill="x", pady=3, padx=10)
            return

        role = self.current_user["role"]
        catalog_label = "Catalog & Book Mgmt" if role in {"admin", "librarian"} else "Catalog & Search"
        items = [("catalog", catalog_label, {"admin", "librarian", "member"})]
        if role == "member":
            items.append(("my_loans", "My Loans & Reservations", {"member"}))
        if role in {"admin", "librarian"}:
            items.extend([
                ("circulation", "Circulation Desk", {"admin", "librarian"}),
                ("users", "User Management" if role == "admin" else "Members", {"admin", "librarian"}),
                ("reports", "Reports & Fees", {"admin", "librarian"}),
            ])

        for key, label, _roles in items:
            btn = RoundedButton(
                self.nav_buttons_frame,
                text=label,
                style="Sidebar.TButton",
                canvas_bg=PALETTE["teal_dark"],
                height=38,
                radius=10,
                command=lambda k=key: self.show_view(k),
            )
            btn.pack(fill="x", pady=3, padx=10)
            self.nav_buttons[key] = btn

    def show_view(self, key):
        for view in self.views.values():
            view.pack_forget()

        self.active_view_key = key
        for btn_key, btn in self.nav_buttons.items():
            btn.configure(style="ActiveSidebar.TButton" if btn_key == key else "Sidebar.TButton")

        target = self.views[key]
        target.pack(fill="both", expand=True)
        target.refresh()

    def set_status(self, message, level="info"):
        text = f"Status: {message}"
        if level == "success":
            self.status_bar.configure(text=text, bg=PALETTE["teal_hover"], fg=PALETTE["white"])
        elif level == "error":
            self.status_bar.configure(text=text, bg=PALETTE["danger"], fg=PALETTE["white"])
        else:
            self.status_bar.configure(text=text, bg=PALETTE["teal_dark"], fg=PALETTE["yellow"])


def main():
    app = LibraryApp()
    app.mainloop()
