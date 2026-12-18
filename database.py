import os
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(
    os.getenv("BOOKS_DATABASE_PATH", Path(__file__).with_name("books.db"))
)


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection to the configured library database."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    """Create the books table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER NOT NULL
            )
            """
        )
