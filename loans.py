"""Loans: check books out to members and return them to stock."""
import os
from datetime import datetime
from storage import load_json, save_json
from fees import generate_due_date, calculate_late_fee

LOANS_FILE = os.path.join("data", "loans.json")


class LoanManager:
    def __init__(self, book_manager, account_manager, filepath=LOANS_FILE):
        self.books = book_manager
        self.accounts = account_manager
        self.filepath = filepath

    def get_all_loans(self):
        return load_json(self.filepath)

    def active_loans(self, member_id=None):
        return [l for l in self.get_all_loans() if l["returned_on"] is None
                and (member_id is None or l["member_id"] == member_id)]

    def history(self, member_id=None):
        return [l for l in self.get_all_loans()
                if member_id is None or l["member_id"] == member_id]

    def checkout(self, book_id, member_id):
        member = self.accounts.get_user(member_id.strip().upper())
        if member is None or member["role"] != "member":
            raise ValueError("Member not found.")

        books = self.books.get_all_books()
        book = next((b for b in books if b.book_id.lower() == book_id.strip().lower()), None)
        if book is None:
            raise ValueError("Book ID not found.")
        if not book.available:
            raise ValueError("This book is already checked out.")
        if book.reserved_by and book.reserved_by != member["user_id"]:
            raise ValueError(f"This book is reserved by member {book.reserved_by}.")

        book.available = False                      # remove from stock
        book.reserved_by = None                     # fulfill reservation if held
        self.books._save_all(books)

        loans = self.get_all_loans()
        loan = {
            "loan_id": f"L{len(loans) + 1:03d}",
            "book_id": book.book_id,
            "member_id": member["user_id"],
            "borrowed_on": datetime.now().strftime("%Y-%m-%d"),
            "due_on": generate_due_date(),
            "returned_on": None,
            "fee": 0.0,
        }
        loans.append(loan)
        save_json(self.filepath, loans)
        return loan

    def return_book(self, loan_id):
        loans = self.get_all_loans()
        loan = next((l for l in loans if l["loan_id"].lower() == loan_id.strip().lower()), None)
        if loan is None:
            raise ValueError("Loan ID not found.")
        if loan["returned_on"]:
            raise ValueError("This book was already returned.")

        loan["returned_on"] = datetime.now().strftime("%Y-%m-%d")
        loan["fee"] = calculate_late_fee(loan["due_on"], loan["returned_on"])
        save_json(self.filepath, loans)

        books = self.books.get_all_books()          # back in stock
        for b in books:
            if b.book_id == loan["book_id"]:
                b.available = True
        self.books._save_all(books)
        return loan

    def reserve_book(self, book_id, member_id):
        """Reserve a book for a member so only they can check it out."""
        member = self.accounts.get_user(member_id.strip().upper())
        if member is None or member["role"] != "member":
            raise ValueError("Member not found.")

        books = self.books.get_all_books()
        book = next((b for b in books if b.book_id.lower() == book_id.strip().lower()), None)
        if book is None:
            raise ValueError("Book ID not found.")
        if any(l["book_id"] == book.book_id and l["member_id"] == member["user_id"]
               for l in self.active_loans()):
            raise ValueError("Member already has this book checked out.")
        if book.reserved_by == member["user_id"]:
            raise ValueError("This book is already reserved by this member.")
        if book.reserved_by is not None:
            raise ValueError(f"This book is already reserved by {book.reserved_by}.")

        book.reserved_by = member["user_id"]
        self.books._save_all(books)
        return book

    def cancel_reservation(self, book_id, member_id=None):
        """Cancel an active book reservation. If member_id is provided, verifies ownership."""
        books = self.books.get_all_books()
        book = next((b for b in books if b.book_id.lower() == book_id.strip().lower()), None)
        if book is None:
            raise ValueError("Book ID not found.")
        if book.reserved_by is None:
            raise ValueError("This book is not currently reserved.")
        if member_id is not None and book.reserved_by != member_id.strip().upper():
            raise ValueError("You can only cancel your own reservation.")

        previous_holder = book.reserved_by
        book.reserved_by = None
        self.books._save_all(books)
        return previous_holder

    def overdue_loans(self, as_of_date=None):
        """Return active loans past their due date with days_overdue and accrued_fee."""
        ref_dt = (datetime.strptime(as_of_date, "%Y-%m-%d").date()
                  if as_of_date else datetime.now().date())
        overdue = []
        for loan in self.active_loans():
            due_dt = datetime.strptime(loan["due_on"], "%Y-%m-%d").date()
            days_overdue = (ref_dt - due_dt).days
            if days_overdue > 0:
                overdue.append({
                    **loan,
                    "days_overdue": days_overdue,
                    "accrued_fee": calculate_late_fee(loan["due_on"], as_of_date),
                })
        return overdue

    def describe(self, loan):
        member = self.accounts.get_user(loan["member_id"])
        who = member["name"] if member else loan["member_id"]
        status = (f"returned {loan['returned_on']}" if loan["returned_on"]
                  else f"due {loan['due_on']}")
        fee = f" | fee ${loan['fee']:.2f}" if loan["fee"] else ""
        return (f"[{loan['loan_id']}] book {loan['book_id']} -> {who} | "
                f"borrowed {loan['borrowed_on']} | {status}{fee}")
