"""Unit tests for the Library Management System."""
import os
import tempfile
import unittest
from datetime import datetime, timedelta

from accounts import AccountManager
from books import BookManager
from fees import calculate_late_fee, generate_due_date
from loans import LoanManager
from reports import format_activity_report, generate_activity_report


class TestLibrarySystem(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.books_file = os.path.join(self.tmp.name, "books.json")
        self.users_file = os.path.join(self.tmp.name, "users.json")
        self.loans_file = os.path.join(self.tmp.name, "loans.json")

        self.books = BookManager(self.books_file)
        self.accounts = AccountManager(self.users_file)
        self.loans = LoanManager(self.books, self.accounts, self.loans_file)

        self.admin = self.accounts.register("Admin User", "admin", "pass123")
        self.librarian = self.accounts.register(
            "Lib User", "lib1", "pass123", role="librarian", by=self.admin
        )
        self.member1 = self.accounts.register("Alice", "alice", "pass123")
        self.member2 = self.accounts.register("Bob", "bob", "pass123")

        self.books.add_book("B001", "Clean Code", "Robert Martin", "Software")
        self.books.add_book("B002", "Dune", "Frank Herbert", "Sci-Fi")

    def tearDown(self):
        self.tmp.cleanup()

    def test_roles_and_auth(self):
        self.assertEqual(self.admin["role"], "admin")
        self.assertEqual(self.librarian["role"], "librarian")
        self.assertEqual(self.member1["role"], "member")
        self.assertIsNotNone(self.accounts.login("alice", "pass123"))
        self.assertIsNone(self.accounts.login("alice", "wrong"))
        with self.assertRaises(ValueError):
            self.accounts.register("Rogue", "rogue", "pass123", role="admin", by=self.member1)

    def test_book_crud_and_search(self):
        self.assertEqual(len(self.books.get_all_books()), 2)
        self.assertEqual(len(self.books.search_books("dune", "title")), 1)
        self.assertEqual(len(self.books.search_books("martin", "author")), 1)
        self.assertEqual(len(self.books.search_books("sci-fi", "category")), 1)

        self.assertTrue(self.books.update_book("B001", title="Clean Code 2nd Ed"))
        self.assertEqual(self.books.get_book("b001").title, "Clean Code 2nd Ed")

        self.assertTrue(self.books.remove_book("B002"))
        self.assertEqual(len(self.books.get_all_books()), 1)

    def test_checkout_return_and_late_fees(self):
        loan = self.loans.checkout("B001", self.member1["user_id"])
        self.assertFalse(self.books.get_book("B001").available)
        self.assertEqual(len(self.books.get_available_books()), 1)

        with self.assertRaises(ValueError):
            self.loans.checkout("B001", self.member2["user_id"])

        returned = self.loans.return_book(loan["loan_id"])
        self.assertIsNotNone(returned["returned_on"])
        self.assertTrue(self.books.get_book("B001").available)

        due = generate_due_date("2026-01-01", loan_days=14)
        self.assertEqual(due, "2026-01-15")
        self.assertEqual(calculate_late_fee(due, "2026-01-15"), 0.0)
        self.assertEqual(calculate_late_fee(due, "2026-01-18"), 6.0)

    def test_reservations_workflow(self):
        # Member 1 checks out B001; Member 2 reserves it while borrowed
        loan = self.loans.checkout("B001", self.member1["user_id"])
        reserved = self.loans.reserve_book("B001", self.member2["user_id"])
        self.assertEqual(reserved.reserved_by, self.member2["user_id"])
        self.assertEqual(len(self.books.get_reserved_books(self.member2["user_id"])), 1)

        # Member 1 cannot reserve a book they already hold, and nobody else can overwrite reservation
        with self.assertRaises(ValueError):
            self.loans.reserve_book("B001", self.member1["user_id"])
        with self.assertRaises(ValueError):
            self.loans.reserve_book("B001", self.member2["user_id"])

        # After return, only Member 2 can check out B001
        self.loans.return_book(loan["loan_id"])
        with self.assertRaises(ValueError):
            self.loans.checkout("B001", self.member1["user_id"])

        loan2 = self.loans.checkout("B001", self.member2["user_id"])
        self.assertIsNone(self.books.get_book("B001").reserved_by)
        self.loans.return_book(loan2["loan_id"])

        # Reserve and cancel
        self.loans.reserve_book("B002", self.member1["user_id"])
        with self.assertRaises(ValueError):
            self.loans.cancel_reservation("B002", self.member2["user_id"])
        self.loans.cancel_reservation("B002", self.member1["user_id"])
        self.assertIsNone(self.books.get_book("B002").reserved_by)

    def test_activity_report_and_overdue_tracking(self):
        loan = self.loans.checkout("B001", self.member1["user_id"])
        self.loans.reserve_book("B002", self.member2["user_id"])

        future_date = (datetime.now().date() + timedelta(days=20)).strftime("%Y-%m-%d")
        overdue = self.loans.overdue_loans(as_of_date=future_date)
        self.assertEqual(len(overdue), 1)
        self.assertEqual(overdue[0]["loan_id"], loan["loan_id"])
        self.assertEqual(overdue[0]["days_overdue"], 6)
        self.assertEqual(overdue[0]["accrued_fee"], 12.0)

        report = generate_activity_report(self.books, self.accounts, self.loans, as_of_date=future_date)
        self.assertEqual(report["books"]["total"], 2)
        self.assertEqual(report["books"]["available"], 1)
        self.assertEqual(report["books"]["borrowed"], 1)
        self.assertEqual(report["books"]["reserved"], 1)
        self.assertEqual(report["users"]["members"], 2)
        self.assertEqual(report["loans"]["overdue_count"], 1)
        self.assertEqual(report["loans"]["accrued_overdue_fees"], 12.0)

        formatted = format_activity_report(report, self.loans)
        self.assertIn("Library Activity Report", formatted)
        self.assertIn("Clean Code", formatted)

    def test_admin_account_management(self):
        # Non-admin cannot update or delete
        with self.assertRaises(ValueError):
            self.accounts.update_user(self.member1["user_id"], name="Hack", by=self.librarian)
        with self.assertRaises(ValueError):
            self.accounts.delete_user(self.member1["user_id"], by=self.librarian)

        # Admin cannot demote or delete self when sole admin
        with self.assertRaises(ValueError):
            self.accounts.update_user(self.admin["user_id"], role="member", by=self.admin)
        with self.assertRaises(ValueError):
            self.accounts.delete_user(self.admin["user_id"], by=self.admin)

        # Admin updates member name, role, and password
        updated = self.accounts.update_user(
            self.member2["user_id"],
            name="Bob Updated",
            username="bob2",
            role="librarian",
            password="newpass",
            by=self.admin,
        )
        self.assertEqual(updated["name"], "Bob Updated")
        self.assertEqual(updated["role"], "librarian")
        self.assertIsNotNone(self.accounts.login("bob2", "newpass"))

        # Admin deletes member1 and next registered user gets a fresh unique ID (U005)
        deleted = self.accounts.delete_user(self.member1["user_id"], by=self.admin)
        self.assertEqual(deleted["user_id"], self.member1["user_id"])
        self.assertIsNone(self.accounts.get_user(self.member1["user_id"]))

        charlie = self.accounts.register("Charlie", "charlie", "pass123")
        self.assertEqual(charlie["user_id"], "U005")


if __name__ == "__main__":
    unittest.main()
