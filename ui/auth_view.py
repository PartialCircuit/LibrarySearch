"""Login view (with initial Admin setup only when no accounts exist yet)."""
import tkinter as tk
from tkinter import ttk, messagebox

from ui.theme import FONT_BOLD, FONT_SMALL, PALETTE, RoundedButton, make_card


class AuthView(ttk.Frame):
    """Centered sign-in card (shows first-admin setup only if zero accounts exist)."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build()

    def _build(self):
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

        card_outer, self.card = make_card(center, title="Account Sign In", accent_color=PALETTE["teal"])
        card_outer.pack(padx=20, pady=24)

        self.first_user_banner = tk.Label(
            self.card,
            text="No accounts exist yet. Create the first Admin account to get started.",
            bg=PALETTE["yellow_soft"],
            fg=PALETTE["yellow_text"],
            font=FONT_SMALL,
            wraplength=360,
            justify="left",
            padx=10,
            pady=8,
        )

        # Login form (standard)
        self.login_frame = ttk.Frame(self.card, style="Card.TFrame")
        self._build_login_form()

        # First-run Admin setup form (only shown if users.json is empty)
        self.bootstrap_frame = ttk.Frame(self.card, style="Card.TFrame")
        self._build_bootstrap_form()

        self.footer = ttk.Frame(self.card, style="Card.TFrame")
        self.footer.pack(fill="x", pady=(14, 0))
        RoundedButton(
            self.footer,
            text="← Back to Catalog (Visitor View)",
            style="Secondary.TButton",
            canvas_bg=PALETTE["white"],
            command=self.app.enter_visitor_mode,
        ).pack(fill="x")

    def _build_login_form(self):
        ttk.Label(
            self.login_frame,
            text="Sign in with your library username and password.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        ttk.Label(self.login_frame, text="Username", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.login_user = ttk.Entry(self.login_frame, width=38)
        self.login_user.pack(fill="x", pady=(4, 12))

        ttk.Label(self.login_frame, text="Password", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.login_pass = ttk.Entry(self.login_frame, show="*", width=38)
        self.login_pass.pack(fill="x", pady=(4, 14))
        self.login_pass.bind("<Return>", lambda _e: self._handle_login())

        RoundedButton(
            self.login_frame,
            text="Sign In",
            style="Primary.TButton",
            canvas_bg=PALETTE["white"],
            command=self._handle_login,
        ).pack(fill="x")

        ttk.Label(
            self.login_frame,
            text="Need an account? Contact an administrator or librarian.",
            style="CardMuted.TLabel",
        ).pack(anchor="w", pady=(10, 0))

    def _build_bootstrap_form(self):
        ttk.Label(self.bootstrap_frame, text="Full Name", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.boot_name = ttk.Entry(self.bootstrap_frame, width=38)
        self.boot_name.pack(fill="x", pady=(4, 10))

        ttk.Label(self.bootstrap_frame, text="Username", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.boot_user = ttk.Entry(self.bootstrap_frame, width=38)
        self.boot_user.pack(fill="x", pady=(4, 10))

        ttk.Label(self.bootstrap_frame, text="Password (min 4 characters)", style="Card.TLabel", font=FONT_BOLD).pack(anchor="w")
        self.boot_pass = ttk.Entry(self.bootstrap_frame, show="*", width=38)
        self.boot_pass.pack(fill="x", pady=(4, 16))
        self.boot_pass.bind("<Return>", lambda _e: self._handle_bootstrap())

        RoundedButton(
            self.bootstrap_frame,
            text="Create First Admin Account",
            style="Accent.TButton",
            canvas_bg=PALETTE["white"],
            command=self._handle_bootstrap,
        ).pack(fill="x")

    def refresh(self):
        self.login_pass.delete(0, "end")
        self.boot_pass.delete(0, "end")
        self.first_user_banner.pack_forget()
        self.login_frame.pack_forget()
        self.bootstrap_frame.pack_forget()

        if not self.app.accounts.get_all_users():
            self.first_user_banner.pack(fill="x", pady=(0, 10), before=self.footer)
            self.bootstrap_frame.pack(fill="both", expand=True, before=self.footer)
            self.boot_name.focus_set()
        else:
            self.login_frame.pack(fill="both", expand=True, before=self.footer)
            self.login_user.focus_set()

    def _handle_login(self):
        user = self.app.accounts.login(self.login_user.get(), self.login_pass.get())
        if not user:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return
        self.login_user.delete(0, "end")
        self.login_pass.delete(0, "end")
        self.app.on_login(user)

    def _handle_bootstrap(self):
        try:
            new_user = self.app.accounts.register(
                self.boot_name.get(),
                self.boot_user.get(),
                self.boot_pass.get(),
            )
        except ValueError as err:
            messagebox.showerror("Setup Error", str(err))
            return

        self.boot_name.delete(0, "end")
        self.boot_user.delete(0, "end")
        self.boot_pass.delete(0, "end")
        messagebox.showinfo(
            "Admin Account Created",
            f"Admin account '{new_user['username']}' created.\nYou are now signed in.",
        )
        self.app.on_login(new_user)
