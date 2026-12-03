import os
from models import Book
from storage import load_json, save_json

BOOKS_FILE = os.path.join("data", "books.json")


class BookManager:
    def __init__(self, filepath=BOOKS_FILE):
        self.filepath = filepath

    def get_all_books(self):
        return [Book.from_dict(item) for item in load_json(self.filepath)]

    def _save_all(self, books):
        save_json(self.filepath, [book.to_dict() for book in books])

    def add_book(self, book_id, title, author, category):
        if not all([book_id.strip(), title.strip(), author.strip(), category.strip()]):
            raise ValueError("All book fields (ID, title, author, category) are required.")
        books = self.get_all_books()
        if any(b.book_id.lower() == book_id.strip().lower() for b in books):
            raise ValueError(f"Book ID '{book_id}' already exists.")
        books.append(Book(book_id, title, author, category))
        self._save_all(books)

    def update_book(self, book_id, title=None, author=None, category=None):
        books = self.get_all_books()
        for book in books:
            if book.book_id.lower() == book_id.strip().lower():
                if title and title.strip():
                    book.title = title.strip()
                if author and author.strip():
                    book.author = author.strip()
                if category and category.strip():
                    book.category = category.strip()
                self._save_all(books)
                return True
        return False

    def remove_book(self, book_id):
        books = self.get_all_books()
        updated = [b for b in books if b.book_id.lower() != book_id.strip().lower()]
        if len(updated) == len(books):
            return False
        self._save_all(updated)
        return True

    def search_books(self, query, field="title"):
        valid_fields = {"title", "author", "category"}
        if field not in valid_fields:
            raise ValueError(f"Search field must be one of: {', '.join(valid_fields)}.")
        q = query.strip().lower()
        return [b for b in self.get_all_books() if q in getattr(b, field).lower()]

    def get_book(self, book_id):
        target = book_id.strip().lower()
        for book in self.get_all_books():
            if book.book_id.lower() == target:
                return book
        return None

    def get_available_books(self):
        return [b for b in self.get_all_books() if b.available]

    def get_reserved_books(self, member_id=None):
        books = [b for b in self.get_all_books() if b.reserved_by is not None]
        if member_id is not None:
            target = member_id.strip().upper()
            books = [b for b in books if b.reserved_by == target]
        return books