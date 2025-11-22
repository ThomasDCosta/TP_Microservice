from flask import Flask
from flask_oauthlib.provider import OAuth2Provider
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "secret123"
oauth = OAuth2Provider(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'utilisateurs.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Table utilisateurs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT UNIQUE NOT NULL,
            mdp TEXT NOT NULL
        )
    """)

    # Table clients OAuth
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            client_id TEXT PRIMARY KEY,
            client_secret TEXT NOT NULL,
            redirect_uris TEXT NOT NULL
        )
    """)

    # Table grants (codes d’autorisation)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS grants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id TEXT NOT NULL,
            code TEXT NOT NULL,
            redirect_uri TEXT NOT NULL,
            expires DATETIME NOT NULL
        )
    """)

    # Table tokens
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id TEXT NOT NULL,
            access_token TEXT NOT NULL,
            refresh_token TEXT,
            expires DATETIME NOT NULL
        )
    """)

    conn.commit()
    conn.close()

init_db()
