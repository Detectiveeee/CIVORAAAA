import re
import sqlite3
import bcrypt
import streamlit as st

from modules.database import get_connection, utc_now


def valid_email(email):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()) is not None


def register_user(name, email, password):
    name, email = name.strip(), email.strip().lower()
    if len(name) < 2:
        return False, "Please enter your full name."
    if not valid_email(email):
        return False, "Please enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)",
                (name, email, password_hash, utc_now()),
            )
        return True, "Account created. Please sign in."
    except sqlite3.IntegrityError:
        return False, "An account already exists for this email."
    except sqlite3.Error:
        return False, "We could not create your account. Please try again."


def authenticate(email, password):
    try:
        with get_connection() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE email=?", (email.strip().lower(),)
            ).fetchone()
        if user and bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8")):
            return dict(user)
        return None
    except (sqlite3.Error, ValueError):
        return None


def login_user(user):
    st.session_state.user = user
    st.session_state.authenticated = True


def logout_user():
    for key in ("user", "authenticated", "chat_history", "scanner_result"):
        st.session_state.pop(key, None)


def current_user():
    return st.session_state.get("user")


def is_moderator(user=None):
    user = user or current_user()
    return bool(user and user["role"] in ("moderator", "admin"))
