"""Small login store with fictional data: standard library, SQLite, local use only."""
import hashlib
import hmac
import html
import os
import sqlite3

SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1}


def hash_password(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, **SCRYPT)


class Users:
    def __init__(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.execute("CREATE TABLE users (name TEXT PRIMARY KEY, salt BLOB, hash BLOB)")

    def add(self, name, password):
        salt = os.urandom(16)
        self.connection.execute("INSERT INTO users VALUES (?, ?, ?)", (name, salt, hash_password(password, salt)))

    def login(self, name, password):
        """Compare in constant time; an unknown name still costs one hash."""
        row = self.connection.execute("SELECT salt, hash FROM users WHERE name = ?", (name,)).fetchone()
        salt, expected = row or (bytes(16), bytes(64))
        return hmac.compare_digest(hash_password(password, salt), expected) and row is not None

    def close(self):
        self.connection.close()


def greeting(name):
    return "<p>Hello, " + html.escape(name) + "</p>"
