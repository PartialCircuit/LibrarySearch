"""Reports: summarize library inventory, membership, loans, overdue items, and fees."""
import os
from collections import Counter
from datetime import datetime


def generate_activity_report(book_manager, account_manager, loan_manager, as_of_date=None):
    """Build a structured activity summary across books, accounts, and loans."""
    all_books = book_manager.get_all_books()
    book_by_id = {b.book_id: b for b in all_books}

    all_users = account_manager.get_all_users()
    role_counts = Counter(u["role"] for u in all_users)

    all_loans = loan_manager.get_all_loans()
    active_loans = [l for l in all_loans if l["returned_on"] is None]
    returned_loans = [l for l in all_loans if l["returned_on"] is not None]
    overdue = loan_manager.overdue_loans(as_of_date)

    borrow_counts = Counter(l["book_id"] for l in all_loans)
    top_books = [
        (book_id, book_by_id[book_id].title if book_id in book_by_id else "(Removed Book)", count)
        for book_id, count in borrow_counts.most_common(5)
    ]

    categories = dict(sorted(Counter(b.category for b in all_books).items()))

    return {
        "generated_on": as_of_date or datetime.now().strftime("%Y-%m-%d"),
        "books": {
            "total": len(all_books),
            "available": sum(1 for b in all_books if b.available),
            "borrowed": sum(1 for b in all_books if not b.available),
            "reserved": sum(1 for b in all_books if b.reserved_by is not None),
        },
        "users": {
            "total": len(all_users),
            "admins": role_counts.get("admin", 0),
            "librarians": role_counts.get("librarian", 0),
            "members": role_counts.get("member", 0),
        },
        "loans": {
            "total": len(all_loans),
            "active": len(active_loans),
            "returned": len(returned_loans),
            "overdue_count": len(overdue),
            "overdue_items": overdue,
            "fees_collected": round(sum(l.get("fee", 0.0) for l in returned_loans), 2),
            "accrued_overdue_fees": round(sum(item["accrued_fee"] for item in overdue), 2),
        },
        "top_books": top_books,
        "categories": categories,
    }


def format_activity_report(report, loan_manager=None):
    """Format an activity report dictionary into human-readable text."""
    b = report["books"]
    u = report["users"]
    l = report["loans"]

    lines = [
        f"=== Library Activity Report ({report['generated_on']}) ===",
        "",
        "Inventory:",
        f"  Total Books : {b['total']}",
        f"  Available   : {b['available']}",
        f"  Borrowed    : {b['borrowed']}",
        f"  Reserved    : {b['reserved']}",
        "",
        "Users:",
        f"  Total Users : {u['total']} "
        f"(Admins: {u['admins']}, Librarians: {u['librarians']}, Members: {u['members']})",
        "",
        "Borrowing & Fees:",
        f"  Total Loans          : {l['total']} (Active: {l['active']}, Returned: {l['returned']})",
        f"  Overdue Active Loans : {l['overdue_count']}",
        f"  Fees Collected       : ${l['fees_collected']:.2f}",
        f"  Accrued Overdue Fees : ${l['accrued_overdue_fees']:.2f}",
    ]

    if report["categories"]:
        lines.append("")
        lines.append("Books by Category:")
        for category, count in report["categories"].items():
            lines.append(f"  {category}: {count}")

    if report["top_books"]:
        lines.append("")
        lines.append("Most Borrowed Books:")
        for book_id, title, count in report["top_books"]:
            lines.append(f"  [{book_id}] {title} - {count} loan(s)")

    if l["overdue_items"]:
        lines.append("")
        lines.append("Overdue Loans:")
        for item in l["overdue_items"]:
            desc = loan_manager.describe(item) if loan_manager else f"[{item['loan_id']}] {item['book_id']}"
            lines.append(f"  {desc} | {item['days_overdue']} day(s) overdue (${item['accrued_fee']:.2f})")

    return "\n".join(lines)


def export_activity_report(report_text, filepath=None):
    """Save a formatted activity report to disk and return its path."""
    if filepath is None:
        stamp = datetime.now().strftime("%Y-%m-%d")
        filepath = os.path.join("data", f"report_{stamp}.txt")
    parent = os.path.dirname(filepath)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report_text + "\n")
    return filepath
