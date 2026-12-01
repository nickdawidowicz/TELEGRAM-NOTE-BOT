"""Operacje na bazie SQLite z notatkami użytkowników."""

import os
import sqlite3
from contextlib import closing

DATABASE = os.getenv("NOTES_DB", "notes.sqlite3")


def _polacz():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def inicjalizuj():
    with closing(_polacz()) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.execute(
            "CREATE INDEX IF NOT EXISTS notes_user_id ON notes (user_id, id)"
        )


def dodaj(user_id, tekst):
    with closing(_polacz()) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO notes (user_id, text) VALUES (?, ?)", (user_id, tekst)
        )
        return cursor.lastrowid


def lista(user_id):
    with closing(_polacz()) as connection:
        return connection.execute(
            "SELECT id, text, created_at FROM notes WHERE user_id = ? "
            "ORDER BY id DESC LIMIT 10",
            (user_id,),
        ).fetchall()


def szukaj(user_id, slowo):
    with closing(_polacz()) as connection:
        connection.create_function("casefold", 1, str.casefold)
        return connection.execute(
            "SELECT id, text, created_at FROM notes "
            "WHERE user_id = ? AND instr(casefold(text), ?) > 0 ORDER BY id DESC",
            (user_id, slowo.casefold()),
        ).fetchall()


def usun(user_id, numer):
    with closing(_polacz()) as connection, connection:
        cursor = connection.execute(
            "DELETE FROM notes WHERE user_id = ? AND id = ?", (user_id, numer)
        )
        return cursor.rowcount == 1
