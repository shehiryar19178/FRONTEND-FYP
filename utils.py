import os
import re
import sqlite3
from datetime import date, time, datetime
import streamlit as st
from PIL import Image
import psycopg2
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()


def display_logo():
    try:
        logo = Image.open("assets/medico_logo.png")
    except FileNotFoundError:
        st.error("Logo file not found. Please ensure the path is correct.")
        return

    st.markdown(
        """
        <style>
        .logo-container {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 250px;
        }
        .logo-container img {
            max-width: 250px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.image(logo, width=250)


class SQLiteCursorAdapter:
    """Translates PostgreSQL parameterized queries and date/time objects seamlessly for SQLite."""

    def __init__(self, cursor):
        self._cursor = cursor

    def _normalize_params(self, params):
        if params is None:
            return None
        normalized = []
        for p in params:
            if isinstance(p, (date, time, datetime)):
                normalized.append(str(p))
            else:
                normalized.append(p)
        return tuple(normalized)

    def execute(self, query, params=None):
        q = query.replace("%s", "?")
        q = re.sub(r"SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT", q, flags=re.IGNORECASE)
        clean_params = self._normalize_params(params)
        if clean_params is not None:
            return self._cursor.execute(q, clean_params)
        return self._cursor.execute(q)

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()

    def close(self):
        self._cursor.close()


class SQLiteConnAdapter:
    """Wraps sqlite3 connection so all existing PostgreSQL modules work without changes."""

    def __init__(self, db_path="medico_local.db"):
        self._conn = sqlite3.connect(db_path, check_same_thread=False)

    def cursor(self):
        return SQLiteCursorAdapter(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()


def connect_db():
    """Connects to PostgreSQL first; automatically falls back to local SQLite if PostgreSQL is offline."""
    raw_url = os.getenv("DATABASE_URL")
    if raw_url:
        try:
            db_url = urlparse(raw_url)
            conn = psycopg2.connect(
                host=db_url.hostname,
                database=db_url.path[1:],
                user=db_url.username,
                password=db_url.password,
                port=db_url.port,
                connect_timeout=2,
            )
            return conn
        except Exception:
            pass

    # Seamless fallback to local SQLite database
    try:
        return SQLiteConnAdapter("medico_local.db")
    except Exception as e:
        st.error(f"Database initialization error: {e}")
        return None