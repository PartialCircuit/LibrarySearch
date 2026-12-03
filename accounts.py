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

        next_num = max(
            (int(u["user_id"][1:]) for u in users if u["user_id"].startswith("U") and u["user_id"][1:].isdigit()),
            default=0,
        ) + 1
        user = {
            "user_id": f"U{next_num:03d}",
            "name": name.strip(),
            "username": username.strip(),
            "password": hash_password(password),
            "role": role,
        }
        users.append(user)
        save_json(self.filepath, users)
        return user

    def update_user(self, user_id, name=None, username=None, role=None, password=None, by=None):
        """Allow an admin to update a user's name, username, role, or password."""
        if by is None or by["role"] != "admin":
            raise ValueError("Only an admin can update user accounts.")

        users = self.get_all_users()
        target_id = user_id.strip().upper()
        user = next((u for u in users if u["user_id"] == target_id), None)
        if user is None:
            raise ValueError("User ID not found.")

        if name is not None:
            if not name.strip():
                raise ValueError("Name cannot be empty.")
            user["name"] = name.strip()

        if username is not None:
            clean_username = username.strip()
            if not clean_username:
                raise ValueError("Username cannot be empty.")
            if any(u["user_id"] != target_id and u["username"].lower() == clean_username.lower() for u in users):
                raise ValueError("Username already taken.")
            user["username"] = clean_username

        if role is not None:
            if role not in ROLES:
                raise ValueError("Role must be admin, librarian or member.")
            if user["role"] == "admin" and role != "admin":
                admin_count = sum(1 for u in users if u["role"] == "admin")
                if admin_count <= 1:
                    raise ValueError("Cannot demote the last remaining admin.")
            user["role"] = role

        if password is not None and password != "":
            if len(password) < 4:
                raise ValueError("Password must be at least 4 characters.")
            user["password"] = hash_password(password)

        save_json(self.filepath, users)
        return user

    def delete_user(self, user_id, by=None):
        """Allow an admin to remove an account (cannot delete self or last admin)."""
        if by is None or by["role"] != "admin":
            raise ValueError("Only an admin can delete user accounts.")

        users = self.get_all_users()
        target_id = user_id.strip().upper()
        user = next((u for u in users if u["user_id"] == target_id), None)
        if user is None:
            raise ValueError("User ID not found.")
        if user["user_id"] == by["user_id"]:
            raise ValueError("You cannot delete your own logged-in account.")
        if user["role"] == "admin":
            admin_count = sum(1 for u in users if u["role"] == "admin")
            if admin_count <= 1:
                raise ValueError("Cannot delete the last remaining admin.")

        updated = [u for u in users if u["user_id"] != target_id]
        save_json(self.filepath, updated)
        return user

    def login(self, username, password):
        for u in self.get_all_users():
            if (u["username"].lower() == username.strip().lower()
                    and u["password"] == hash_password(password)):
                return u
        return None
