from books import BookManager
from fees import generate_due_date, calculate_late_fee


class BackToMenu(Exception):
    pass


def ask(prompt_text):
    value = input(prompt_text)
    if value.strip().lower() in {"0", "back"}:
        raise BackToMenu()
    return value


def print_books(books):
    if not books:
        print("No books found.")
        return
    print("\n--- Books ---")
    for b in books:
        status = "Available" if b.available else "Borrowed"
        print(f"[{b.book_id}] {b.title} by {b.author} ({b.category}) - {status}")


def main():
    manager = BookManager()

    while True:
        print("\n=== Library Management System (Book & Fee Module) ===")
        print("1. Add Book")
        print("2. Update Book")
        print("3. Remove Book")
        print("4. Search Books")
        print("5. View All Books")
        print("6. View Available Books")
        print("7. Calculate Borrowing Deadline & Late Fee")
        print("0. Exit")

        choice = input("Choose an option: ").strip()

        if choice == "0":
            print("Exiting...")
            break

        try:
            if choice == "1":
                print("\n-- Add Book (type 0 at any prompt to go back) --")
                book_id = ask("Book ID (e.g., B001): ")
                title = ask("Title: ")
                author = ask("Author: ")
                category = ask("Category: ")
                manager.add_book(book_id, title, author, category)
                print("Book added successfully.")

            elif choice == "2":
                print("\n-- Update Book (type 0 at any prompt to go back) --")
                book_id = ask("Enter Book ID to update: ")
                print("Leave blank to keep current value.")
                title = ask("New Title: ")
                author = ask("New Author: ")
                category = ask("New Category: ")
                if manager.update_book(book_id, title, author, category):
                    print("Book updated successfully.")
                else:
                    print("Book ID not found.")

            elif choice == "3":
                print("\n-- Remove Book (type 0 to go back) --")
                book_id = ask("Enter Book ID to remove: ")
                if manager.remove_book(book_id):
                    print("Book removed successfully.")
                else:
                    print("Book ID not found.")

            elif choice == "4":
                print("\n-- Search Books (type 0 at any prompt to go back) --")
                field = ask("Search by (title / author / category): ").strip().lower()
                query = ask("Enter search term: ")
                results = manager.search_books(query, field)
                print_books(results)

            elif choice == "5":
                print_books(manager.get_all_books())

            elif choice == "6":
                print_books(manager.get_available_books())

            elif choice == "7":
                print("\n-- Deadline & Late Fee (type 0 at any prompt to go back) --")
                borrow_date = ask("Borrow date (YYYY-MM-DD, leave blank for today): ").strip()
                due = generate_due_date(borrow_date or None)
                print(f"Calculated Due Date (14-day loan): {due}")
                return_date = ask("Return date (YYYY-MM-DD, leave blank for today): ").strip()
                fee = calculate_late_fee(due, return_date or None)
                print(f"Late Return Fee: ${fee:.2f}")

            else:
                print("Invalid option. Please try again.")
                continue

            input("\nPress Enter to return to the main menu...")

        except BackToMenu:
            print("Cancelled. Returning to main menu...")
        except ValueError as e:
            print(f"Input Error: {e}")
            input("\nPress Enter to return to the main menu...")


if __name__ == "__main__":
    main()
