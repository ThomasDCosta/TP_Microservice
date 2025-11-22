from flask import Flask, request, jsonify, Response, redirect, url_for, render_template
from functools import wraps
import json
import sqlite3
import secrets
from werkzeug.security import generate_password_hash, check_password_hash
import pybreaker
import random
import time


breaker = pybreaker.CircuitBreaker(fail_max=3, reset_timeout=30)
TIMEOUT = 2

def appeler_banque(nom):
    # Simulation d’un temps de réponse entre 1.5 et 3 secondes
    duree = random.uniform(1.5, 3)
    time.sleep(duree)

    # Si trop lent → erreur → breaker l’enregistre
    if duree > TIMEOUT:
        raise Exception(f"Service trop lent ({duree:.2f}s)")

    return f"Transaction approuvée pour {nom} en {duree:.2f} secondes"



def get_db_connection():
    conn = sqlite3.connect('utilisateurs.db')
    conn.row_factory = sqlite3.Row
    return conn

def generate_simple_token(nom):
    random_part = secrets.token_hex(8)  # 16 caractères hexadécimaux
    return f"{nom}_{random_part}"



app = Flask(__name__)



# Décorateur pour protéger les routes (HTML et API)
def require_token(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        token = request.args.get('token') or request.form.get('token')

        if not token:
            return redirect(url_for('login'))

        # Extraction du nom depuis le token nom_xxxxx
        if "_" not in token:
            return redirect(url_for('login'))

        username = token.split("_")[0]

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT token FROM utilisateurs WHERE nom = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if not user or user["token"] != token:
            return redirect(url_for('login'))

        return func(*args, **kwargs)
    return wrapper

# Page de connexion / inscription
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        action = request.form.get('action')
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            return "Nom et mot de passe requis", 400

        conn = get_db_connection()
        cursor = conn.cursor()

        # ----- INSCRIPTION -----
        if action == 'register':

            cursor.execute("SELECT * FROM utilisateurs WHERE nom = ?", (username,))
            user = cursor.fetchone()

            if user:
                conn.close()
                return "Nom déjà utilisé", 400

            password_hash = generate_password_hash(password)
            token = generate_simple_token(username)

            cursor.execute(
                "INSERT INTO utilisateurs (nom, mdp, token) VALUES (?, ?, ?)",
                (username, password_hash, token)
            )
            conn.commit()
            conn.close()

            return redirect(url_for('article_page', token=token, username=username))

        # ----- CONNEXION -----
        elif action == 'login':

            cursor.execute("SELECT * FROM utilisateurs WHERE nom = ?", (username,))
            user = cursor.fetchone()

            if not user or not check_password_hash(user["mdp"], password):
                conn.close()
                return "Nom ou mot de passe invalide", 401

            token = generate_simple_token(username)

            cursor.execute("UPDATE utilisateurs SET token = ? WHERE nom = ?", (token, username))
            conn.commit()
            conn.close()

            return redirect(url_for('article_page', token=token, username=username))

    return render_template('login.html')



# Page des articles (protégée)
@app.route('/article_page', methods=['GET', 'POST'])
@require_token
def article_page():
    token = request.args.get('token')
    username = token.split("_")[0]
    return render_template('article.html', username=username, token=token)



# Ajout d’articles → Panier (protégé)
@app.route('/panier', methods=['POST'])
@require_token
def articles():
    token = request.form.get('token')
    username = token.split("_")[0]
    articles_nouveaux = request.form.getlist('article')

    return render_template('panier.html', articles=articles_nouveaux, username=username, token=token)



# Route protégée JSON
@app.route('/protected')
@require_token
def protected():
    token = request.args.get('token')
    data = {"message": f"Accès autorisé pour {token} !"}
    return Response(json.dumps(data, ensure_ascii=False), mimetype='application/json; charset=utf-8')


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/banque', methods=['POST'])
@require_token
def banque():
    nom = request.form.get('username') or request.form.get('nom')
    token = request.form.get('token')

    # Selon ton HTML il peut s’appeler username ou nom

    if breaker.current_state == "open":
        resultat = "Le service bancaire est temporairement désactivé (circuit open)."
    else:
        try:
            resultat = breaker.call(appeler_banque, nom)
        except Exception as e:
            resultat = str(e)

    etat = breaker.current_state

    return render_template(
        'banque.html',
        nom=nom,
        resultat=resultat,
        etat=etat,
        token=token
    )



if __name__ == '__main__':
    app.run(debug=True)
