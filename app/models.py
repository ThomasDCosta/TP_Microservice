from app import get_db_connection

class User:
    def __init__(self, id, nom, mdp):
        self.id = id
        self.nom = nom
        self.mdp = mdp

    @staticmethod
    def get_by_name(nom):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM utilisateurs WHERE nom = ?", (nom,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return User(row['id'], row['nom'], row['mdp'])
        return None

class Client:
    def __init__(self, client_id, client_secret, redirect_uris):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uris = redirect_uris

    @staticmethod
    def get_by_client_id(client_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients WHERE client_id = ?", (client_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return Client(row['client_id'], row['client_secret'], row['redirect_uris'])
        return None





    # Formulaire HTML simple
    #html_form = """
    #<h2>Connexion / Inscription</h2>
    #<form method="post">
    #  Nom : <input type="text" name="username"><br>
    #  Mot de passe : <input type="password" name="password"><br>
    #  <button type="submit" name="action" value="login">Se connecter</button>
    #  <button type="submit" name="action" value="register">S'enregistrer</button>
    #</form>
    #"""