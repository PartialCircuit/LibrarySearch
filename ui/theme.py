"""Teal, yellow, and white theme configuration and shared widget helpers."""
import tkinter as tk
from tkinter import ttk

PALETTE = {
    "teal_dark": "#0F4C5C",
    "teal": "#0D9488",
    "teal_hover": "#0F766E",
    "teal_soft": "#E6F4F1",
    "teal_select": "#CCFBF1",
    "yellow": "#FACC15",
    "yellow_hover": "#EAB308",
    "yellow_soft": "#FEF9C3",
    "yellow_text": "#713F12",
    "white": "#FFFFFF",
    "bg": "#F4FAF9",
    "border": "#B8D8D4",
    "text": "#0F2A2E",
    "muted": "#4B6B70",
    "danger": "#DC2626",
    "danger_hover": "#B91C1C",
    "danger_soft": "#FEE2E2",
    "danger_text": "#991B1B",
    "stripe": "#F8FCFB",
}

FONT_BODY = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 12, "bold")
FONT_SMALL = ("Segoe UI", 9)
FONT_KPI = ("Segoe UI", 20, "bold")


def apply_theme(root):
    """Configure ttk styles with a crisp teal, yellow, and white palette."""
    style = ttk.Style(root)
    style.theme_use("clam")
    root.configure(bg=PALETTE["bg"])

    # Frames & Labels
    style.configure("TFrame", background=PALETTE["bg"])
    style.configure("Card.TFrame", background=PALETTE["white"], relief="solid", borderwidth=1)
    style.configure("Sidebar.TFrame", background=PALETTE["teal_dark"])
    style.configure("Topbar.TFrame", background=PALETTE["white"])

    style.configure("TLabel", background=PALETTE["bg"], foreground=PALETTE["text"], font=FONT_BODY)
    style.configure("Card.TLabel", background=PALETTE["white"], foreground=PALETTE["text"], font=FONT_BODY)
    style.configure("Muted.TLabel", background=PALETTE["bg"], foreground=PALETTE["muted"], font=FONT_SMALL)
    style.configure("CardMuted.TLabel", background=PALETTE["white"], foreground=PALETTE["muted"], font=FONT_SMALL)
    style.configure("Header.TLabel", background=PALETTE["bg"], foreground=PALETTE["teal_dark"], font=FONT_TITLE)
    style.configure("Subheader.TLabel", background=PALETTE["white"], foreground=PALETTE["teal_dark"], font=FONT_SUBTITLE)

    # Entries & Comboboxes
    style.configure(
        "TEntry",
        fieldbackground=PALETTE["white"],
        foreground=PALETTE["text"],
        bordercolor=PALETTE["border"],
        lightcolor=PALETTE["teal"],
        darkcolor=PALETTE["border"],
        padding=6,
        font=FONT_BODY,
    )
    style.configure(
        "TCombobox",
        fieldbackground=PALETTE["white"],
        foreground=PALETTE["text"],
        background=PALETTE["teal_soft"],
        bordercolor=PALETTE["border"],
        padding=5,
        font=FONT_BODY,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", PALETTE["white"])],
        selectbackground=[("readonly", PALETTE["teal_select"])],
        selectforeground=[("readonly", PALETTE["text"])],
    )

    # Checkbutton & Radiobutton
    style.configure("TCheckbutton", background=PALETTE["white"], foreground=PALETTE["text"], font=FONT_BODY)
    style.configure("Bg.TCheckbutton", background=PALETTE["bg"], foreground=PALETTE["text"], font=FONT_BODY)
    style.configure("TRadiobutton", background=PALETTE["white"], foreground=PALETTE["text"], font=FONT_BODY)

    # Primary Teal Button
    style.configure(
        "Primary.TButton",
        background=PALETTE["teal"],
        foreground=PALETTE["white"],
        borderwidth=0,
        padding=(14, 7),
        font=FONT_BOLD,
    )
    style.map(
        "Primary.TButton",
        background=[("active", PALETTE["teal_hover"]), ("disabled", PALETTE["border"])],
        foreground=[("disabled", PALETTE["muted"])],
    )

    # Accent Yellow Button (high-contrast dark teal text)
    style.configure(
        "Accent.TButton",
        background=PALETTE["yellow"],
        foreground=PALETTE["teal_dark"],
        borderwidth=0,
        padding=(14, 7),
        font=FONT_BOLD,
    )
    style.map(
        "Accent.TButton",
        background=[("active", PALETTE["yellow_hover"]), ("disabled", PALETTE["border"])],
        foreground=[("disabled", PALETTE["muted"])],
    )

    # Secondary / Outline Button
    style.configure(
        "Secondary.TButton",
        background=PALETTE["teal_soft"],
        foreground=PALETTE["teal_dark"],
        borderwidth=1,
        bordercolor=PALETTE["border"],
        padding=(12, 6),
        font=FONT_BOLD,
    )
    style.map(
        "Secondary.TButton",
        background=[("active", PALETTE["teal_select"])],
    )

    # Danger Button
    style.configure(
        "Danger.TButton",
        background=PALETTE["danger"],
        foreground=PALETTE["white"],
        borderwidth=0,
        padding=(12, 6),
        font=FONT_BOLD,
    )
    style.map(
        "Danger.TButton",
        background=[("active", PALETTE["danger_hover"])],
    )

    # Sidebar Navigation Buttons
    style.configure(
        "Sidebar.TButton",
        background=PALETTE["teal_dark"],
        foreground=PALETTE["white"],
        borderwidth=0,
        anchor="w",
        padding=(16, 10),
        font=FONT_BODY,
    )
    style.map(
        "Sidebar.TButton",
        background=[("active", PALETTE["teal_hover"])],
    )
    style.configure(
        "ActiveSidebar.TButton",
        background=PALETTE["yellow"],
        foreground=PALETTE["teal_dark"],
        borderwidth=0,
        anchor="w",
        padding=(16, 10),
        font=FONT_BOLD,
    )
    style.map(
        "ActiveSidebar.TButton",
        background=[("active", PALETTE["yellow_hover"])],
    )

    # Notebook Tabs
    style.configure("TNotebook", background=PALETTE["white"], borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=PALETTE["teal_soft"],
        foreground=PALETTE["teal_dark"],
        padding=(16, 8),
        font=FONT_BOLD,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", PALETTE["teal"])],
        foreground=[("selected", PALETTE["white"])],
    )

    # Treeview Tables
    style.configure(
        "Treeview",
        background=PALETTE["white"],
        fieldbackground=PALETTE["white"],
        foreground=PALETTE["text"],
        rowheight=30,
        bordercolor=PALETTE["border"],
        borderwidth=1,
        font=FONT_BODY,
    )
    style.configure(
        "Treeview.Heading",
        background=PALETTE["teal_dark"],
        foreground=PALETTE["white"],
        relief="flat",
        padding=(8, 6),
        font=FONT_BOLD,
    )
    style.map(
        "Treeview.Heading",
        background=[("active", PALETTE["teal"])],
    )
    style.map(
        "Treeview",
        background=[("selected", PALETTE["teal_select"])],
        foreground=[("selected", PALETTE["teal_dark"])],
    )


def make_card(parent, title=None, accent_color=None):
    """Create a white card container with an optional colored top bar and title."""
    outer = tk.Frame(
        parent,
        bg=PALETTE["white"],
        highlightbackground=PALETTE["border"],
        highlightthickness=1,
    )
    if accent_color:
        tk.Frame(outer, bg=accent_color, height=4).pack(fill="x", side="top")

    body = ttk.Frame(outer, style="Card.TFrame", padding=14)
    # Remove extra border on inner ttk frame
    body.configure(borderwidth=0, relief="flat")
    body.pack(fill="both", expand=True)

    if title:
        ttk.Label(body, text=title, style="Subheader.TLabel").pack(anchor="w", pady=(0, 10))
    return outer, body


def make_treeview(parent, columns, headings, widths=None, height=10):
    """Build a scrollable Treeview with semantic status row tags."""
    container = ttk.Frame(parent, style="Card.TFrame")
    container.configure(borderwidth=0)

    tree = ttk.Treeview(container, columns=columns, show="headings", height=height, selectmode="browse")
    vsb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)

    for idx, col in enumerate(columns):
        tree.heading(col, text=headings[idx])
        col_width = widths[idx] if widths and idx < len(widths) else 120
        tree.column(col, width=col_width, anchor="w")

    tree.tag_configure("even", background=PALETTE["white"])
    tree.tag_configure("odd", background=PALETTE["stripe"])
    tree.tag_configure("reserved", background=PALETTE["yellow_soft"], foreground=PALETTE["yellow_text"])
    tree.tag_configure("overdue", background=PALETTE["danger_soft"], foreground=PALETTE["danger_text"])

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    container.grid_rowconfigure(0, weight=1)
    container.grid_columnconfigure(0, weight=1)
    return container, tree
