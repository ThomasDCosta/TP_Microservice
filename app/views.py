from flask import render_template, request
from app import app

import pybreaker, random, time
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime

SECRET_KEY = "secret123"

# Circuit breaker bancaire
breaker = pybreaker.CircuitBreaker(fail_max=3, reset_timeout=30)
TIMEOUT = 2


def get_db_connection():
    conn = sqlite3.connect('utilisateurs.db')
    conn.row_factory = sqlite3.Row  # pour accéder aux colonnes par nom
    return conn



@app.route('/')
def formulaire():
    return render_template('index.html')


@app.route('/api/utilisateurs', methods=['POST'])
def utilisateurs():
    nom = request.form.get('nom')
    mdp = request.form.get('mdp')
    action = request.form.get('action')

    conn = get_db_connection()
    cursor = conn.cursor()

    if action == "creation":
    # Vérifie si l'utilisateur existe déjà
        cursor.execute("SELECT * FROM utilisateurs WHERE nom = ?", (nom,))
        utilisateur = cursor.fetchone()
        if utilisateur:
            erreur = "Cet utilisateur existe déjà."
            conn.close()
            return render_template('index.html', erreur=erreur)
        else:
            # Hache le mot de passe
            mdp_hache = generate_password_hash(mdp)

            # 🔹 Génère un token JWT pour le nouvel utilisateur
            expiration = datetime.datetime.utcnow() + datetime.timedelta(hours=1)
            token = jwt.encode({"nom": nom, "exp": expiration}, SECRET_KEY, algorithm="HS256")

            # 🔹 Insère le nouvel utilisateur avec son token
            cursor.execute("INSERT INTO utilisateurs (nom, mdp, token) VALUES (?, ?, ?)", (nom, mdp_hache, token))
            conn.commit()
            conn.close()

            # 🔹 Envoie le token au template article.html
            return render_template('article.html', nom=nom, token=token)


    elif action == "connexion":
        cursor.execute("SELECT * FROM utilisateurs WHERE nom = ?", (nom,))
        utilisateur = cursor.fetchone()

        if utilisateur and check_password_hash(utilisateur["mdp"], mdp):
        # ✅ Génération du token JWT
            expiration = datetime.datetime.utcnow() + datetime.timedelta(hours=1)
            token = jwt.encode({"nom": nom, "exp": expiration}, SECRET_KEY, algorithm="HS256")

        # ✅ Mise à jour du token dans la base
            cursor.execute("UPDATE utilisateurs SET token = ? WHERE nom = ?", (token, nom))
            conn.commit()
            conn.close()

        # ✅ Envoi du token au template
            return render_template('article.html', nom=nom, token=token)
        else:
            conn.close()
            erreur = "Nom d'utilisateur ou mot de passe incorrect."
            return render_template('index.html', erreur=erreur)


@app.route('/api/article', methods=['POST'])
def articles():
    token = request.form.get('token')
    articles_nouveaux = request.form.getlist('article')

    try:
        # ✅ Vérifie la validité du token JWT
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        nom = payload['nom']
    except jwt.ExpiredSignatureError:
        erreur = "Votre session a expiré. Veuillez vous reconnecter."
        return render_template('index.html', erreur=erreur)
    except jwt.InvalidTokenError:
        erreur = "Token invalide. Connexion requise."
        return render_template('index.html', erreur=erreur)

    # ✅ Vérifie si le token correspond à celui stocké en base
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT token FROM utilisateurs WHERE nom = ?", (nom,))
    utilisateur = cursor.fetchone()
    conn.close()

    if not utilisateur or utilisateur['token'] != token:
        erreur = "Session invalide ou utilisateur déconnecté."
        return render_template('index.html', erreur=erreur)

    # ✅ Si tout est bon, on affiche la page panier
    return render_template('panier.html', articles=articles_nouveaux, nom=nom)



# Simulation bancaire
def appeler_banque(nom):
    duree = random.uniform(1.5, 3)
    time.sleep(duree)
    if duree > TIMEOUT:
        raise Exception(f"Service trop lent ({duree:.2f}s)")
    return f"Transaction approuvée pour {nom} en {duree:.2f} secondes"

@app.route('/api/banque', methods=['POST'])
def banque():
    nom = request.form.get('nom')
    if breaker.current_state == "open":
        resultat = "Le service bancaire est temporairement bloqué."
    else:
        try:
            resultat = breaker.call(appeler_banque, nom)
        except Exception as e:
            resultat = str(e)
    etat = breaker.current_state
    return render_template('banque.html', nom=nom, resultat=f"{resultat}<br>État : {etat}")