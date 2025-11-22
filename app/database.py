import sqlite3
from datetime import datetime

DB_PATH = 'utilisateurs.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Table utilisateurs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT UNIQUE NOT NULL,
            mdp TEXT NOT NULL
        )
    """)

    # Table clients OAuth2
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            client_id TEXT PRIMARY KEY,
            client_secret TEXT NOT NULL,
            redirect_uris TEXT NOT NULL
        )
    """)

    # Table grants (codes d'autorisation)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS grants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id TEXT NOT NULL,
            code TEXT NOT NULL,
            redirect_uri TEXT NOT NULL,
            expires DATETIME NOT NULL
        )
    """)

    # Table tokens (access / refresh)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id TEXT NOT NULL,
            access_token TEXT NOT NULL,
            refresh_token TEXT,
            expires DATETIME NOT NULL
        )
    """)

    # Ajouter un client test
    cursor.execute("SELECT * FROM clients WHERE client_id='TESTCLIENT'")
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO clients (client_id, client_secret, redirect_uris)
            VALUES (?, ?, ?)
        """, ('TESTCLIENT', 'secret123', 'http://localhost:5000/authorized'))

    conn.commit()
    conn.close()
    print("Base de données créée avec succès !")

if __name__ == "__main__":
    init_db()
