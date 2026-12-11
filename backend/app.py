"""Flask app and REST API for student records."""

import re
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from backend.database import add_student, delete_student, get_all_students, get_student, init_db, update_student

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"
app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="/frontend")


# Create the database as soon as the application starts.
init_db()


@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


def validate_student(data):
    """Check required fields and return normalized student values."""
    if not isinstance(data, dict):
        raise ValueError("Send student details as a JSON object.")

    text_fields = ("name", "usn", "email", "department", "phone")
    student = {}
    for field in text_fields:
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field.replace('_', ' ').title()} is required.")
        student[field] = value.strip()

    student["usn"] = student["usn"].upper()
    student["email"] = student["email"].lower()

    if len(student["name"]) > 100:
        raise ValueError("Student name must be 100 characters or fewer.")
    if len(student["usn"]) > 30:
        raise ValueError("USN must be 30 characters or fewer.")
    if len(student["email"]) > 120 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", student["email"]
    ):
        raise ValueError("Enter a valid email address.")
    if len(student["department"]) > 80:
        raise ValueError("Department must be 80 characters or fewer.")
    if len(student["phone"]) > 20 or not re.fullmatch(
        r"\+?[0-9][0-9 ()-]*", student["phone"]
    ):
        raise ValueError("Enter a valid phone number using digits and basic phone symbols.")
    phone_digits = re.sub(r"\D", "", student["phone"])
    if not 7 <= len(phone_digits) <= 15:
        raise ValueError("Phone number must contain 7 to 15 digits.")

    semester = data.get("semester")
    if isinstance(semester, bool) or not str(semester).isdigit():
        raise ValueError("Semester must be a number from 1 to 8.")
    student["semester"] = int(semester)
    if not 1 <= student["semester"] <= 8:
        raise ValueError("Semester must be a number from 1 to 8.")

    return student


def validation_error(error):
    return jsonify({"error": str(error)}), 400


def duplicate_error(error):
    message = str(error).lower()
    if "students.usn" in message:
        return jsonify({"error": "That USN is already registered."}), 409
    if "students.email" in message:
        return jsonify({"error": "That email is already registered."}), 409
    return jsonify({"error": "A student with those details already exists."}), 409


@app.get("/api/students")
def list_students():
    return jsonify(get_all_students())


@app.post("/api/students")
def create_student():
    try:
        student = validate_student(request.get_json(silent=True))
        student_id = add_student(student)
    except ValueError as error:
        return validation_error(error)
    except sqlite3.IntegrityError as error:
        return duplicate_error(error)
    return jsonify(get_student(student_id)), 201


@app.put("/api/students/<int:student_id>")
def edit_student(student_id):
    try:
        student = validate_student(request.get_json(silent=True))
        updated = update_student(student_id, student)
    except ValueError as error:
        return validation_error(error)
    except sqlite3.IntegrityError as error:
        return duplicate_error(error)
    if not updated:
        return jsonify({"error": "Student not found."}), 404
    return jsonify(get_student(student_id))


@app.delete("/api/students/<int:student_id>")
def remove_student(student_id):
    if not delete_student(student_id):
        return jsonify({"error": "Student not found."}), 404
    return jsonify({"message": "Student deleted."})


if __name__ == "__main__":
    app.run(debug=True)
