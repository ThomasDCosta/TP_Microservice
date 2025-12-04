# -*- coding: utf-8 -*-
"""
Created on Tue Oct 21 12:08:50 2025

@author: thomd
"""

from flask import Flask
app = Flask(__name__)

from app import views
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

init_db()