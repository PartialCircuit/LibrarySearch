class Book:
    def __init__(self, book_id, title, author, category, available=True, reserved_by=None):
        self.book_id = book_id.strip()
        self.title = title.strip()
        self.author = author.strip()
        self.category = category.strip()
        self.available = available
        self.reserved_by = reserved_by

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "available": self.available,
            "reserved_by": self.reserved_by,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            book_id=data["book_id"],
            title=data["title"],
            author=data["author"],
            category=data["category"],
            available=data.get("available", True),
            reserved_by=data.get("reserved_by"),
        )