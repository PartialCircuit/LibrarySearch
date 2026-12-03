"""Login and member registration view."""
import tkinter as tk
from tkinter import ttk, messagebox

from ui.theme import FONT_BOLD, FONT_SMALL, PALETTE, RoundedButton, make_card


class AuthView(ttk.Frame):
    """Centered login and registration card shown before sign-in."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build()

    def _build(self):
        # Top teal & yellow hero banner
        banner = tk.Frame(self, bg=PALETTE["teal_dark"], height=110)
        banner.pack(fill="x", side="top")
        banner.pack_propagate(False)

        tk.Frame(banner, bg=PALETTE["yellow"], height=5).pack(fill="x", side="bottom")
        tk.Label(
            banner,
            text="Library Management System",
            bg=PALETTE["teal_dark"],
            fg=PALETTE["white"],
            font=("Segoe UI", 20, "bold"),
        ).pack(pady=(24, 2))
        tk.Label(
            banner,
            text="Books  •  Members  •  Circulation  •  Reports",
            bg=PALETTE["teal_dark"],
            fg=PALETTE["yellow"],
            font=("Segoe UI", 10, "bold"),
        ).pack()

        center = ttk.Frame(self)
        center.pack(expand=True)

        card_outer, card = make_card(center, title="Account Access", accent_color=PALETTE["teal"])
        card_outer.pack(padx=20, pady=24)

        self.first_user_banner = tk.Label(
            card,
            text="No accounts exist yet. Register below to create the first Admin account.",
            bg=PALETTE["yellow_soft"],
            fg=PALETTE["yellow_text"],
            font=FONT_SMALL,
            wraplength=360,
            justify="left",
            padx=10,
            pady=8,
        )

        self.notebook = ttk.Notebook(card)
        self.notebook.pack(fill="both", expand=True)

        self.login_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=(6, 14))
        self.register_tab = ttk.Frame(self.notebook, style="Card.TFrame", padding=(6, 14))

        self.notebook.add(self.login_tab, text="Login")
        self.notebook.add(self.register_tab, text="Register")

        self._build_login_tab()
        self._build_register_tab()

        footer = ttk.Frame(card, style="Card.TFrame")
        footer.pack(fill="x", pady=(14, 0))
        RoundedButton(
            footer,
            text="← Back to Catalog (Visitor View)",
            style="Secondary.TButton",
            canvas_bg=PALETTE["white"],
            command=self.app.enter_visitor_mode,
        ).pack(fill="x")

    def _build_login_tab(self):
        ttk.Label(
            self.login_tab,
            text="Sign in with your library username and password.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        ttk.Label(self.login_tab, text="Username", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.login_user = ttk.Entry(self.login_tab, width=38)
        self.login_user.pack(fill="x", pady=(4, 12))

        ttk.Label(self.login_tab, text="Password", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.login_pass = ttk.Entry(self.login_tab, show="*", width=38)
        self.login_pass.pack(fill="x", pady=(4, 16))
        self.login_pass.bind("<Return>", lambda _e: self._handle_login())

        RoundedButton(
            self.login_tab,
            text="Sign In",
            style="Primary.TButton",
            canvas_bg=PALETTE["white"],
            command=self._handle_login,
        ).pack(fill="x")

    def _build_register_tab(self):
        ttk.Label(
            self.register_tab,
            text="New self-registrations are created with Member access.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        ttk.Label(self.register_tab, text="Full Name", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.reg_name = ttk.Entry(self.register_tab, width=38)
        self.reg_name.pack(fill="x", pady=(4, 10))

        ttk.Label(self.register_tab, text="Username", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.reg_user = ttk.Entry(self.register_tab, width=38)
        self.reg_user.pack(fill="x", pady=(4, 10))

        ttk.Label(self.register_tab, text="Password (min 4 characters)", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.reg_pass = ttk.Entry(self.register_tab, show="*", width=38)
        self.reg_pass.pack(fill="x", pady=(4, 16))
        self.reg_pass.bind("<Return>", lambda _e: self._handle_register())

        RoundedButton(
            self.register_tab,
            text="Create Account",
            style="Accent.TButton",
            canvas_bg=PALETTE["white"],
            command=self._handle_register,
        ).pack(fill="x")

    def refresh(self):
        self.login_pass.delete(0, "end")
        self.reg_pass.delete(0, "end")
        if not self.app.accounts.get_all_users():
            self.first_user_banner.pack(fill="x", pady=(0, 10), before=self.notebook)
            self.notebook.select(self.register_tab)
            self.reg_name.focus_set()
        else:
            self.first_user_banner.pack_forget()
            self.notebook.select(self.login_tab)
            self.login_user.focus_set()

    def _handle_login(self):
        user = self.app.accounts.login(self.login_user.get(), self.login_pass.get())
        if not user:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return
        self.login_user.delete(0, "end")
        self.login_pass.delete(0, "end")
        self.app.on_login(user)

    def _handle_register(self):
        try:
            new_user = self.app.accounts.register(
                self.reg_name.get(),
                self.reg_user.get(),
                self.reg_pass.get(),
            )
        except ValueError as err:
            messagebox.showerror("Registration Error", str(err))
            return

        self.reg_name.delete(0, "end")
        self.reg_user.delete(0, "end")
        self.reg_pass.delete(0, "end")
        messagebox.showinfo(
            "Account Created",
            f"Account '{new_user['username']}' created with role '{new_user['role']}'.\nYou are now signed in.",
        )
        self.app.on_login(new_user)
