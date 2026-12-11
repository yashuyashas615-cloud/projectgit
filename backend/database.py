"""SQLite helpers for the student management system."""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "database" / "students.db"


@contextmanager
def get_connection():
    """Open a database connection and commit successful changes."""
    os.makedirs(DATABASE_PATH.parent, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db():
    """Create the students table the first time the app runs."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                usn TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
                phone TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def get_all_students():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, name, usn, email, department, semester, phone
            FROM students
            ORDER BY id DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def get_student(student_id):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, name, usn, email, department, semester, phone
            FROM students
            WHERE id = ?
            """,
            (student_id,),
        ).fetchone()
        return dict(row) if row else None


def add_student(student):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO students (name, usn, email, department, semester, phone)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                student["name"],
                student["usn"],
                student["email"],
                student["department"],
                student["semester"],
                student["phone"],
            ),
        )
        return cursor.lastrowid


def update_student(student_id, student):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE students
            SET name = ?, usn = ?, email = ?, department = ?, semester = ?, phone = ?
            WHERE id = ?
            """,
            (
                student["name"],
                student["usn"],
                student["email"],
                student["department"],
                student["semester"],
                student["phone"],
                student_id,
            ),
        )
        return cursor.rowcount > 0


def delete_student(student_id):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM students WHERE id = ?", (student_id,)
        )
        return cursor.rowcount > 0
