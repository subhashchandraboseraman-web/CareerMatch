
import re

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import get_connection


ALLOWED_ROLES = {"student", "recruiter"}


def register_user(name, email, password, role="student"):
    name = name.strip()
    email = email.strip().lower()
    role = role.strip().lower()

    if len(name) < 2:
        return False, "Name must contain at least 2 characters."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if role not in ALLOWED_ROLES:
        return False, "Invalid registration role."

    password_hash = generate_password_hash(password)

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (name, email, password_hash, role))

        user_id = cursor.lastrowid

        if role == "student":
            cursor.execute("""
                INSERT INTO student_profiles (user_id)
                VALUES (?)
            """, (user_id,))

        conn.commit()

        return True, "Account created successfully."

    except Exception as error:
        conn.rollback()

        if "UNIQUE constraint failed" in str(error):
            return False, "An account with this email already exists."

        return False, "Unable to create account. Please try again."

    finally:
        conn.close()


def authenticate_user(email, password):
    email = email.strip().lower()

    conn = get_connection()

    try:
        user = conn.execute("""
            SELECT id, name, email, password_hash, role
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

        if user and check_password_hash(
            user["password_hash"], password
        ):
            return dict(user)

        return None

    finally:
        conn.close()


def get_user_by_id(user_id):
    conn = get_connection()

    try:
        user = conn.execute("""
            SELECT id, name, email, role
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

        return dict(user) if user else None

    finally:
        conn.close()
