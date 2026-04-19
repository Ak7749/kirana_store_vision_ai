"""database.py
Simple SQLite helpers for the Kirana Streamlit AI project.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).with_name("kirana.db")


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection for the local app database."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Create the users and predictions tables if they do not exist."""
    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT UNIQUE
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_email TEXT,
                location TEXT,
                daily_sales TEXT,
                monthly_sales TEXT,
                confidence REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.commit()


def save_user(name: str, email: str) -> None:
    """Insert or update a user by email."""
    init_db()

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO users (name, email)
            VALUES (?, ?)
            ON CONFLICT(email) DO UPDATE SET
                name = excluded.name
            """,
            (name, email),
        )
        connection.commit()


def save_prediction(
    user_email: str,
    location: str,
    daily_sales: str,
    monthly_sales: str,
    confidence: float,
) -> None:
    """Save one prediction result for a user."""
    init_db()

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO predictions (
                user_email,
                location,
                daily_sales,
                monthly_sales,
                confidence
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_email, location, daily_sales, monthly_sales, confidence),
        )
        connection.commit()


def get_predictions_by_user(email: str) -> list[dict]:
    """Return all predictions for a user, newest first."""
    init_db()

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT id, user_email, location, daily_sales, monthly_sales, confidence, timestamp
            FROM predictions
            WHERE user_email = ?
            ORDER BY timestamp DESC, id DESC
            """,
            (email,),
        )
        rows = cursor.fetchall()

    return [dict(row) for row in rows]


def get_user_predictions(email: str) -> list[dict]:
    """Compatibility wrapper for older imports in the app."""
    return get_predictions_by_user(email)
