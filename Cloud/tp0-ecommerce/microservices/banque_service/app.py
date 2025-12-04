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



app = Flask(__name__)


@app.route('/banque', methods=['POST'])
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
    app.run(host="0.0.0.0", port=5003)