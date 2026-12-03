from books import BookManager
from fees import generate_due_date, calculate_late_fee
from accounts import AccountManager
from loans import LoanManager
from reports import generate_activity_report, format_activity_report, export_activity_report

books = BookManager()
accounts = AccountManager()
loans = LoanManager(books, accounts)

STAFF = {"admin", "librarian"}
EVERYONE = {"admin", "librarian", "member"}


class BackToMenu(Exception):
    pass


def ask(prompt_text):
    value = input(prompt_text)
    if value.strip().lower() in {"0", "back"}:
        raise BackToMenu()
    return value


def print_books(book_list):
    if not book_list:
        print("No books found.")
        return
    print("\n--- Books ---")
    for b in book_list:
        status = "Available" if b.available else "Borrowed"
        if b.reserved_by:
            status += f" (Reserved by {b.reserved_by})"
        print(f"[{b.book_id}] {b.title} by {b.author} ({b.category}) - {status}")


def print_loans(loan_list):
    if not loan_list:
        print("No records found.")
    for loan in loan_list:
        print(loan_text(loan))


def loan_text(loan):
    return "  " + loans.describe(loan)


# ---------- actions (each takes the logged-in user) ----------
def view_all(user):
    print_books(books.get_all_books())


def view_available(user):
    print_books(books.get_available_books())


def search(user):
    field = ask("Search by (title / author / category): ").strip().lower()
    print_books(books.search_books(ask("Enter search term: "), field))


def my_loans(user):
    print_loans(loans.active_loans(user["user_id"]))


def my_history(user):
    print_loans(loans.history(user["user_id"]))


def add_book(user):
    books.add_book(ask("Book ID (e.g., B001): "), ask("Title: "),
                   ask("Author: "), ask("Category: "))
    print("Book added successfully.")


def update_book(user):
    book_id = ask("Enter Book ID to update: ")
    if not books.get_book(book_id):
        print("Book ID not found.")
        return
    print("Leave blank to keep current value.")
    if books.update_book(book_id, ask("New Title: "), ask("New Author: "), ask("New Category: ")):
        print("Book updated successfully.")
    else:
        print("Book ID not found.")


def remove_book(user):
    book_id = ask("Enter Book ID to remove: ")
    for loan in loans.active_loans():
        if loan["book_id"].lower() == book_id.strip().lower():
            raise ValueError("Cannot remove a book that is checked out.")
    print("Book removed successfully." if books.remove_book(book_id) else "Book ID not found.")


def register_member(user):
    new = accounts.register(ask("Full name: "), ask("Username: "), ask("Password: "), "member", by=user)
    print(f"Member created with ID {new['user_id']}.")


def checkout(user):
    print_books(books.get_available_books())
    book_id = ask("Book ID to check out: ")
    for m in accounts.get_members():
        print(f"  {m['user_id']}  {m['name']}")
    loan = loans.checkout(book_id, ask("Member ID: "))
    print(f"Checked out. Due on {loan['due_on']}.")


def return_book(user):
    print_loans(loans.active_loans())
    loan = loans.return_book(ask("Loan ID to return: "))
    print("Returned. The book is back in stock.")
    if loan["fee"]:
        print(f"Late fee: ${loan['fee']:.2f}")


def active_loans(user):
    print_loans(loans.active_loans())


def all_records(user):
    print_loans(loans.history())


def fee_calculator(user):
    borrow_date = ask("Borrow date (YYYY-MM-DD, leave blank for today): ").strip()
    due = generate_due_date(borrow_date or None)
    print(f"Calculated Due Date (14-day loan): {due}")
    return_date = ask("Return date (YYYY-MM-DD, leave blank for today): ").strip()
    print(f"Late Return Fee: ${calculate_late_fee(due, return_date or None):.2f}")


def my_reservations(user):
    print_books(books.get_reserved_books(user["user_id"]))


def reserve_book(user):
    print_books(books.get_all_books())
    book_id = ask("Book ID to reserve: ")
    if user["role"] == "member":
        member_id = user["user_id"]
    else:
        for m in accounts.get_members():
            print(f"  {m['user_id']}  {m['name']}")
        member_id = ask("Member ID: ")
    book = loans.reserve_book(book_id, member_id)
    print(f"Reserved [{book.book_id}] {book.title} for {book.reserved_by}.")


def cancel_reservation(user):
    if user["role"] == "member":
        reserved = books.get_reserved_books(user["user_id"])
        print_books(reserved)
        if not reserved:
            return
        book_id = ask("Book ID to cancel reservation: ")
        loans.cancel_reservation(book_id, user["user_id"])
    else:
        reserved = books.get_reserved_books()
        print_books(reserved)
        if not reserved:
            return
        book_id = ask("Book ID to cancel reservation: ")
        loans.cancel_reservation(book_id)
    print("Reservation cancelled.")


def overdue_loans(user):
    overdue = loans.overdue_loans()
    if not overdue:
        print("No overdue loans.")
        return
    for item in overdue:
        print(f"  {loans.describe(item)} | {item['days_overdue']} day(s) overdue (${item['accrued_fee']:.2f})")


def activity_report(user):
    report = generate_activity_report(books, accounts, loans)
    text = format_activity_report(report, loans)
    print("\n" + text)
    save_choice = input("\nExport report to text file? (y/N): ").strip().lower()
    if save_choice == "y":
        path = export_activity_report(text)
        print(f"Report saved to {path}")


def create_account(user):
    role = ask("Role (admin / librarian / member): ").strip().lower()
    new = accounts.register(ask("Full name: "), ask("Username: "), ask("Password: "), role, by=user)
    print(f"{new['role'].capitalize()} account created: {new['username']}")


def list_users(user):
    for u in accounts.get_all_users():
        print(f"  {u['user_id']}  {u['name']} ({u['role']})")


# (menu text, roles allowed, function)
MENU = [
    ("View All Books", EVERYONE, view_all),
    ("View Available Books", EVERYONE, view_available),
    ("Search Books", EVERYONE, search),
    ("My Borrowed Books", {"member"}, my_loans),
    ("My Borrowing History", {"member"}, my_history),
    ("My Reservations", {"member"}, my_reservations),
    ("Reserve Book", EVERYONE, reserve_book),
    ("Cancel Reservation", EVERYONE, cancel_reservation),
    ("Add Book", STAFF, add_book),
    ("Update Book", STAFF, update_book),
    ("Remove Book", STAFF, remove_book),
    ("Register Member", STAFF, register_member),
    ("Check Out Book", STAFF, checkout),
    ("Return Book", STAFF, return_book),
    ("View Active Loans", STAFF, active_loans),
    ("View Overdue Loans", STAFF, overdue_loans),
    ("View All Borrowing Records", STAFF, all_records),
    ("Calculate Deadline & Late Fee", STAFF, fee_calculator),
    ("View Library Activity Report", STAFF, activity_report),
    ("Create Account (any role)", {"admin"}, create_account),
    ("List All Users", {"admin"}, list_users),
]


def user_menu(user):
    options = [m for m in MENU if user["role"] in m[1]]
    while True:
        print(f"\n=== Library Management System | {user['name']} ({user['role']}) ===")
        for number, (text, _, _) in enumerate(options, start=1):
            print(f"{number}. {text}")
        print("0. Logout")

        choice = input("Choose an option: ").strip()
        if choice == "0":
            return
        if not choice.isdigit() or not 1 <= int(choice) <= len(options):
            print("Invalid option. Please try again.")
            continue
        try:
            print("\n(type 0 at any prompt to go back)")
            options[int(choice) - 1][2](user)
        except BackToMenu:
            print("Cancelled.")
        except ValueError as e:
            print(f"Input Error: {e}")
        input("\nPress Enter to return to the menu...")


def self_register(by=None):
    try:
        new = accounts.register(ask("Full name: "), ask("Username: "), ask("Password: "))
        print(f"Account created ({new['role']}). You can now log in.")
    except BackToMenu:
        print("Cancelled.")
    except ValueError as e:
        print(f"Input Error: {e}")


def main():
    if not accounts.get_all_users():
        print("No accounts yet. Create the first account (it becomes the admin).")
        self_register()

    while True:
        print("\n=== Library Management System ===")
        print("1. Login\n2. Register as member\n0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Exiting...")
            break
        elif choice == "1":
            user = accounts.login(input("Username: "), input("Password: "))
            if user:
                user_menu(user)
            else:
                print("Wrong username or password.")
        elif choice == "2":
            self_register()
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()
