"""Accounts: registration and login for admin, librarian and member."""
import os
import hashlib
from storage import load_json, save_json

USERS_FILE = os.path.join("data", "users.json")
ROLES = ("admin", "librarian", "member")


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


class AccountManager:
    def __init__(self, filepath=USERS_FILE):
        self.filepath = filepath

    def get_all_users(self):
        return load_json(self.filepath)

    def get_user(self, user_id):
        for u in self.get_all_users():
            if u["user_id"] == user_id:
                return u
        return None

    def get_members(self):
        return [u for u in self.get_all_users() if u["role"] == "member"]

    def register(self, name, username, password, role="member", by=None):
        """The first account ever created becomes the admin.
        Only an admin can create librarian or admin accounts."""
        users = self.get_all_users()
        if not name.strip() or not username.strip():
            raise ValueError("Name and username cannot be empty.")
        if len(password) < 4:
            raise ValueError("Password must be at least 4 characters.")
        if role not in ROLES:
            raise ValueError("Role must be admin, librarian or member.")
        if any(u["username"].lower() == username.strip().lower() for u in users):
            raise ValueError("Username already taken.")

        if not users:
            role = "admin"
        elif role != "member" and (by is None or by["role"] != "admin"):
            raise ValueError("Only an admin can create staff accounts.")

        user = {
            "user_id": f"U{len(users) + 1:03d}",
            "name": name.strip(),
            "username": username.strip(),
            "password": hash_password(password),
            "role": role,
        }
        users.append(user)
        save_json(self.filepath, users)
        return user

    def login(self, username, password):
        for u in self.get_all_users():
            if (u["username"].lower() == username.strip().lower()
                    and u["password"] == hash_password(password)):
                return u
        return None
