"""Library activity reports, KPI cards, and deadline/late-fee calculator."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from fees import calculate_late_fee, generate_due_date
from reports import export_activity_report, format_activity_report, generate_activity_report
from ui.theme import FONT_BOLD, FONT_KPI, FONT_SMALL, PALETTE, RoundedButton, make_card, make_treeview


class ReportsView(ttk.Frame):
    """Staff analytics dashboard and interactive due-date/late-fee calculator."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.borrow_date_var = tk.StringVar()
        self.return_date_var = tk.StringVar()
        self.calc_result_var = tk.StringVar(value="Enter dates in YYYY-MM-DD format (or leave blank to use today).")
        self._latest_report_text = ""
        self._build()

    def _build(self):
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Activity Reports & Fee Calculator", style="Header.TLabel").pack(side="left")
        RoundedButton(
            top, text="Export Report (.txt)", style="Accent.TButton", canvas_bg=PALETTE["bg"], command=self._export
        ).pack(side="right")
        RoundedButton(
            top, text="Refresh Data", style="Secondary.TButton", canvas_bg=PALETTE["bg"], command=self.refresh
        ).pack(side="right", padx=(0, 8))

        # KPI Cards Row
        kpi_row = ttk.Frame(self)
        kpi_row.pack(fill="x", pady=(0, 12))
        self.kpi_labels = {}
        specs = [
            ("books", "Total Books", PALETTE["teal"]),
            ("loans", "Active Loans", PALETTE["teal_dark"]),
            ("overdue", "Overdue Loans", PALETTE["danger"]),
            ("fees", "Fees Collected", PALETTE["yellow"]),
        ]
        for idx, (key, title, color) in enumerate(specs):
            card_outer, card = make_card(kpi_row, accent_color=color)
            card_outer.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 10, 0))
            ttk.Label(card, text=title, style="CardMuted.TLabel", font=FONT_BOLD).pack(anchor="w")
            val_lbl = tk.Label(card, text="0", bg=PALETTE["white"], fg=PALETTE["teal_dark"], font=FONT_KPI)
            val_lbl.pack(anchor="w", pady=(2, 2))
            sub_lbl = ttk.Label(card, text="", style="CardMuted.TLabel")
            sub_lbl.pack(anchor="w")
            self.kpi_labels[key] = (val_lbl, sub_lbl)
            kpi_row.grid_columnconfigure(idx, weight=1)

        # Middle Split Tables: Categories & Most Borrowed
        mid = ttk.Frame(self)
        mid.pack(fill="both", expand=True, pady=(0, 12))

        cat_outer, cat_card = make_card(mid, title="Books by Category", accent_color=PALETTE["teal"])
        cat_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        cat_box, self.cat_tree = make_treeview(
            cat_card,
            columns=("category", "count"),
            headings=("Category", "Books"),
            widths=(220, 80),
            height=6,
        )
        cat_box.pack(fill="both", expand=True)

        pop_outer, pop_card = make_card(mid, title="Most Borrowed Books", accent_color=PALETTE["yellow"])
        pop_outer.grid(row=0, column=1, sticky="nsew")
        pop_box, self.pop_tree = make_treeview(
            pop_card,
            columns=("book_id", "title", "count"),
            headings=("Book ID", "Title", "Total Loans"),
            widths=(80, 220, 80),
            height=6,
        )
        pop_box.pack(fill="both", expand=True)

        mid.grid_columnconfigure(0, weight=1)
        mid.grid_columnconfigure(1, weight=2)
        mid.grid_rowconfigure(0, weight=1)

        # Bottom Fee Calculator Card
        calc_outer, calc_card = make_card(
            self, title="Deadline & Late Fee Calculator (14-Day Loan, $2.00/day)", accent_color=PALETTE["teal_dark"]
        )
        calc_outer.pack(fill="x")

        row = ttk.Frame(calc_card, style="Card.TFrame")
        row.pack(fill="x")

        ttk.Label(row, text="Borrow Date (YYYY-MM-DD):", style="Card.TLabel", font=FONT_BOLD).pack(side="left", padx=(0, 6))
        ttk.Entry(row, textvariable=self.borrow_date_var, width=14).pack(side="left", padx=(0, 14))

        ttk.Label(row, text="Return Date (YYYY-MM-DD):", style="Card.TLabel", font=FONT_BOLD).pack(side="left", padx=(0, 6))
        ttk.Entry(row, textvariable=self.return_date_var, width=14).pack(side="left", padx=(0, 14))

        RoundedButton(
            row, text="Calculate Fee", style="Primary.TButton", canvas_bg=PALETTE["white"], command=self._calculate_fee
        ).pack(side="left")

        ttk.Label(
            calc_card, textvariable=self.calc_result_var, style="CardMuted.TLabel", font=FONT_SMALL
        ).pack(anchor="w", pady=(8, 0))

    def refresh(self):
        report = generate_activity_report(self.app.books, self.app.accounts, self.app.loans)
        self._latest_report_text = format_activity_report(report, self.app.loans)

        b = report["books"]
        u = report["users"]
        l = report["loans"]

        self.kpi_labels["books"][0].configure(text=str(b["total"]))
        self.kpi_labels["books"][1].configure(
            text=f"{b['available']} avail  •  {b['borrowed']} borrowed  •  {b['reserved']} reserved"
        )

        self.kpi_labels["loans"][0].configure(text=str(l["active"]))
        self.kpi_labels["loans"][1].configure(text=f"{l['total']} total  •  {l['returned']} returned")

        self.kpi_labels["overdue"][0].configure(
            text=str(l["overdue_count"]),
            fg=PALETTE["danger"] if l["overdue_count"] else PALETTE["teal_dark"],
        )
        self.kpi_labels["overdue"][1].configure(text=f"Accrued: ${l['accrued_overdue_fees']:.2f}")

        self.kpi_labels["fees"][0].configure(text=f"${l['fees_collected']:.2f}")
        self.kpi_labels["fees"][1].configure(text=f"{u['members']} members  •  {u['total']} users")

        for row in self.cat_tree.get_children():
            self.cat_tree.delete(row)
        for idx, (cat, count) in enumerate(report["categories"].items()):
            self.cat_tree.insert("", "end", values=(cat, count), tags=("even" if idx % 2 == 0 else "odd",))

        for row in self.pop_tree.get_children():
            self.pop_tree.delete(row)
        if report["top_books"]:
            for idx, (book_id, title, count) in enumerate(report["top_books"]):
                self.pop_tree.insert("", "end", values=(book_id, title, count), tags=("even" if idx % 2 == 0 else "odd",))
        else:
            self.pop_tree.insert("", "end", values=("-", "No borrowing history yet", 0), tags=("even",))

    def _calculate_fee(self):
        b_str = self.borrow_date_var.get().strip() or None
        r_str = self.return_date_var.get().strip() or None
        try:
            due = generate_due_date(b_str)
            fee = calculate_late_fee(due, r_str)
        except ValueError:
            messagebox.showerror("Invalid Date", "Please use YYYY-MM-DD format (or leave blank for today).")
            return
        self.calc_result_var.set(f"Calculated Due Date: {due}   |   Late Return Fee: ${fee:.2f}")

    def _export(self):
        self.refresh()
        filepath = filedialog.asksaveasfilename(
            title="Export Library Activity Report",
            defaultextension=".txt",
            initialfile="library_report.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not filepath:
            return
        saved = export_activity_report(self._latest_report_text, filepath)
        self.app.set_status(f"Exported activity report to {saved}.", "success")
        messagebox.showinfo("Report Exported", f"Activity report saved to:\n{saved}")
