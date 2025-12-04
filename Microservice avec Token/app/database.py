import sqlite3

def get_db_connection():
    conn = sqlite3.connect('utilisateurs.db')
    conn.row_factory = sqlite3.Row  # pour accéder aux colonnes par nom
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            nom TEXT PRIMARY KEY,
            mdp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Appel initial pour créer la table
init_db()
