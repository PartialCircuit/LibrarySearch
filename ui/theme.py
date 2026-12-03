"""Teal, yellow, and white theme configuration, rounded widgets, and helpers."""
import tkinter as tk
import tkinter.font as tkfont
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

BUTTON_STYLES = {
    "Primary.TButton": {
        "bg": PALETTE["teal"],
        "hover": PALETTE["teal_hover"],
        "fg": PALETTE["white"],
        "border": PALETTE["teal"],
        "font": FONT_BOLD,
        "anchor": "center",
    },
    "Accent.TButton": {
        "bg": PALETTE["yellow"],
        "hover": PALETTE["yellow_hover"],
        "fg": PALETTE["teal_dark"],
        "border": PALETTE["yellow_hover"],
        "font": FONT_BOLD,
        "anchor": "center",
    },
    "Secondary.TButton": {
        "bg": PALETTE["teal_soft"],
        "hover": PALETTE["teal_select"],
        "fg": PALETTE["teal_dark"],
        "border": PALETTE["border"],
        "font": FONT_BOLD,
        "anchor": "center",
    },
    "Danger.TButton": {
        "bg": PALETTE["danger"],
        "hover": PALETTE["danger_hover"],
        "fg": PALETTE["white"],
        "border": PALETTE["danger"],
        "font": FONT_BOLD,
        "anchor": "center",
    },
    "Sidebar.TButton": {
        "bg": PALETTE["teal_dark"],
        "hover": PALETTE["teal_hover"],
        "fg": PALETTE["white"],
        "border": PALETTE["teal_dark"],
        "font": FONT_BODY,
        "anchor": "w",
    },
    "ActiveSidebar.TButton": {
        "bg": PALETTE["yellow"],
        "hover": PALETTE["yellow_hover"],
        "fg": PALETTE["teal_dark"],
        "border": PALETTE["yellow"],
        "font": FONT_BOLD,
        "anchor": "w",
    },
}


def draw_rounded_rect(canvas, x1, y1, x2, y2, radius=14, **kwargs):
    """Draw a smooth rounded rectangle polygon on a tk.Canvas."""
    r = max(2, min(radius, (x2 - x1) / 2, (y2 - y1) / 2))
    points = [
        x1 + r, y1,
        x1 + r, y1,
        x2 - r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class RoundedButton(tk.Canvas):
    """Canvas-backed button with smooth rounded corners and hover feedback."""

    def __init__(
        self,
        parent,
        text="",
        command=None,
        style="Primary.TButton",
        radius=10,
        height=34,
        padx=18,
        canvas_bg=None,
        **kwargs,
    ):
        bg = canvas_bg or _resolve_bg(parent)
        self._text = text
        self._command = command
        self._style_name = style
        self._radius = radius
        self._padx = padx
        self._state = "normal"
        self._hovered = False

        spec = BUTTON_STYLES.get(style, BUTTON_STYLES["Primary.TButton"])
        fnt = tkfont.Font(font=spec["font"])
        req_width = kwargs.pop("width", max(90, fnt.measure(text) + padx * 2))

        super().__init__(
            parent,
            width=req_width,
            height=height,
            bg=bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            **kwargs,
        )
        self.bind("<Configure>", lambda _e: self._redraw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonRelease-1>", self._on_click)
        self._redraw()

    def configure(self, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        redraw = False
        if "text" in kw:
            self._text = kw.pop("text")
            fnt = tkfont.Font(font=BUTTON_STYLES[self._style_name]["font"])
            super().configure(width=max(90, fnt.measure(self._text) + self._padx * 2))
            redraw = True
        if "style" in kw:
            self._style_name = kw.pop("style")
            redraw = True
        if "state" in kw:
            self._state = kw.pop("state")
            super().configure(cursor="arrow" if self._state == "disabled" else "hand2")
            redraw = True
        if "command" in kw:
            self._command = kw.pop("command")
        if kw:
            super().configure(**kw)
        if redraw:
            self._redraw()

    config = configure

    def _on_enter(self, _e):
        if self._state != "disabled":
            self._hovered = True
            self._redraw()

    def _on_leave(self, _e):
        self._hovered = False
        self._redraw()

    def _on_click(self, event):
        if self._state == "disabled":
            return
        w, h = self.winfo_width(), self.winfo_height()
        if 0 <= event.x <= w and 0 <= event.y <= h and self._command:
            self._command()

    def _redraw(self):
        self.delete("all")
        w = max(self.winfo_width(), self.winfo_reqwidth())
        h = max(self.winfo_height(), self.winfo_reqheight())
        if w < 10 or h < 10:
            return

        spec = BUTTON_STYLES.get(self._style_name, BUTTON_STYLES["Primary.TButton"])
        if self._state == "disabled":
            fill, outline, fg = PALETTE["border"], PALETTE["border"], PALETTE["muted"]
        else:
            fill = spec["hover"] if self._hovered else spec["bg"]
            outline = spec["border"]
            fg = spec["fg"]

        draw_rounded_rect(self, 1, 1, w - 2, h - 2, radius=self._radius, fill=fill, outline=outline, width=1)
        if spec["anchor"] == "w":
            self.create_text(14, h / 2, text=self._text, fill=fg, font=spec["font"], anchor="w")
        else:
            self.create_text(w / 2, h / 2, text=self._text, fill=fg, font=spec["font"], anchor="center")


class RoundedBadge(tk.Canvas):
    """Compact rounded pill badge for role labels and tags."""

    def __init__(self, parent, text="", bg_color=PALETTE["yellow"], fg_color=PALETTE["teal_dark"],
                 canvas_bg=None, font=FONT_SMALL, padx=12, height=26, radius=12):
        bg = canvas_bg or _resolve_bg(parent)
        self._text = text
        self._bg_color = bg_color
        self._fg_color = fg_color
        self._font = font
        self._padx = padx
        self._radius = radius

        fnt = tkfont.Font(font=font)
        req_w = max(50, fnt.measure(text) + padx * 2)
        super().__init__(parent, width=req_w, height=height, bg=bg, highlightthickness=0, bd=0)
        self.bind("<Configure>", lambda _e: self._redraw())
        self._redraw()

    def set_text(self, text, bg_color=None, fg_color=None):
        self._text = text
        if bg_color is not None:
            self._bg_color = bg_color
        if fg_color is not None:
            self._fg_color = fg_color
        fnt = tkfont.Font(font=self._font)
        super().configure(width=max(50, fnt.measure(text) + self._padx * 2))
        self._redraw()

    def _redraw(self):
        self.delete("all")
        w = max(self.winfo_width(), self.winfo_reqwidth())
        h = max(self.winfo_height(), self.winfo_reqheight())
        if w < 10 or h < 10:
            return
        draw_rounded_rect(self, 1, 1, w - 2, h - 2, radius=self._radius, fill=self._bg_color, outline=self._bg_color)
        self.create_text(w / 2, h / 2, text=self._text, fill=self._fg_color, font=self._font, anchor="center")


def _resolve_bg(widget):
    """Inspect a parent widget's background color for seamless rounded corners."""
    try:
        bg = widget.cget("background")
        if bg:
            return bg
    except tk.TclError:
        pass
    try:
        style_name = widget.cget("style") or widget.winfo_class()
        bg = ttk.Style().lookup(style_name, "background")
        if bg:
            return bg
    except tk.TclError:
        pass
    return PALETTE["bg"]


def apply_theme(root):
    """Configure ttk styles with a crisp teal, yellow, and white palette."""
    style = ttk.Style(root)
    style.theme_use("clam")
    root.configure(bg=PALETTE["bg"])

    # Frames & Labels
    style.configure("TFrame", background=PALETTE["bg"])
    style.configure("Card.TFrame", background=PALETTE["white"], borderwidth=0, relief="flat")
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

    # Notebook Tabs
    style.configure("TNotebook", background=PALETTE["white"], borderwidth=0, tabmargins=(2, 4, 2, 0))
    style.configure(
        "TNotebook.Tab",
        background=PALETTE["teal_soft"],
        foreground=PALETTE["teal_dark"],
        bordercolor=PALETTE["border"],
        lightcolor=PALETTE["teal_soft"],
        darkcolor=PALETTE["border"],
        focuscolor=PALETTE["teal"],
        padding=(18, 7),
        font=FONT_BOLD,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", PALETTE["teal"]), ("active", PALETTE["teal_select"])],
        foreground=[("selected", PALETTE["white"]), ("active", PALETTE["teal_dark"])],
        lightcolor=[("selected", PALETTE["teal"]), ("!selected", PALETTE["teal_soft"])],
        darkcolor=[("selected", PALETTE["teal_dark"]), ("!selected", PALETTE["border"])],
        padding=[("selected", (18, 9)), ("!selected", (18, 7))],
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
    style.map("Treeview.Heading", background=[("active", PALETTE["teal"])])
    style.map(
        "Treeview",
        background=[("selected", PALETTE["teal_select"])],
        foreground=[("selected", PALETTE["teal_dark"])],
    )


def make_card(parent, title=None, accent_color=None, radius=14):
    """Create a white card with rounded corners, optional top accent strip, and title."""
    outer_bg = _resolve_bg(parent)
    canvas = tk.Canvas(parent, bg=outer_bg, highlightthickness=0, bd=0)

    def _redraw(_event=None):
        canvas.delete("card_bg")
        w = canvas.winfo_width()
        h = canvas.winfo_height()
        if w < 12 or h < 12:
            return
        draw_rounded_rect(
            canvas,
            1,
            1,
            w - 2,
            h - 2,
            radius=radius,
            fill=PALETTE["white"],
            outline=PALETTE["border"],
            width=1,
            tags="card_bg",
        )
        canvas.tag_lower("card_bg")

    canvas.bind("<Configure>", _redraw)

    body = ttk.Frame(canvas, style="Card.TFrame", padding=(14, 12))
    body.pack(fill="both", expand=True, padx=6, pady=6)

    if accent_color:
        pill = tk.Canvas(body, height=4, bg=PALETTE["white"], highlightthickness=0, bd=0)
        pill.pack(fill="x", pady=(0, 8))
        pill.bind(
            "<Configure>",
            lambda e, c=pill, col=accent_color: (
                c.delete("all"),
                draw_rounded_rect(c, 0, 0, max(e.width, 10), 4, radius=2, fill=col, outline=col),
            ),
        )

    if title:
        ttk.Label(body, text=title, style="Subheader.TLabel").pack(anchor="w", pady=(0, 8))

    return canvas, body


def make_treeview(parent, columns, headings, widths=None, height=10):
    """Build a scrollable Treeview with semantic status row tags."""
    container = ttk.Frame(parent, style="Card.TFrame")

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
