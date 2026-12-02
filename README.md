# Library Management System

A console-based library management system written in Python. It manages books,
user accounts with three roles (admin, librarian, member), and borrowing and
returning of books. Data is saved in JSON files.

## Features

**Core**
- Add, update and remove books
- Search books by title, author or category
- Register library members
- Track borrowed and returned books
- Display available books
- Keep a full borrowing record

**Optional**
- Borrowing deadlines (14-day loan)
- Late return fees ($2.00 per overdue day)
- User roles: admin, librarian, member

## How to run

Requires Python 3.8 or newer. No extra packages are needed.

```
python main.py
```

On the first run there are no accounts. The first account you create becomes
the **admin**.

## Roles

| Action | Member | Librarian | Admin |
|---|:---:|:---:|:---:|
| View, search, see available books | yes | yes | yes |
| See own loans and history | yes | | |
| Add, update, remove books | | yes | yes |
| Register members | | yes | yes |
| Check out and return books | | yes | yes |
| View all loans and records | | yes | yes |
| Calculate deadline and late fee | | yes | yes |
| Create staff accounts, list users | | | yes |

- Anyone can register themselves, but only as a member.
- Only an admin can create librarian or admin accounts.
- Passwords are stored as SHA-256 hashes.

## Borrowing rules

- A book that is checked out cannot be checked out again or removed.
- Checking out marks the book as unavailable and sets a due date 14 days later.
- Returning a book puts it back in stock and calculates the late fee, if any.
- Type `0` at any prompt to go back to the menu.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Login and role-based menus |
| `accounts.py` | Registration, login, password hashing |
| `loans.py` | Checkout, return, loan history |
| `books.py` | Book add, update, remove, search |
| `models.py` | `Book` class |
| `fees.py` | Due date and late fee calculation |
| `storage.py` | JSON file reading and writing |
| `book_menu.py` | Original standalone book and fee menu |
| `data/` | `books.json`, plus `users.json` and `loans.json` created at runtime |

## Not yet implemented

Book reservations and activity reports. The `Book` model already includes a
`reserved_by` field for reservations.
