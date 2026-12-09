from db import lire, ecrire
from auth import hacher_mot_de_passe


# ---------- Utilisateurs ----------
def trouver_utilisateur_par_login(login):
    sql = "SELECT id, login, mot_de_passe, role FROM utilisateurs WHERE login = %s"
    lignes = lire("admin", sql, (login,))
    return lignes[0] if lignes else None


def creer_utilisateur(login, mot_de_passe, role):
    sql = "INSERT INTO utilisateurs (login, mot_de_passe, role) VALUES (%s, %s, %s)"
    return ecrire("admin", sql, (login, hacher_mot_de_passe(mot_de_passe), role))


def lister_utilisateurs():
    return lire("admin", "SELECT id, login, role FROM utilisateurs")


# ---------- Clients ----------
def lister_clients(nom=None):
    if nom:
        sql = "SELECT id, nom, prenom, email, telephone FROM clients WHERE nom LIKE %s"
        return lire("lecteur", sql, (f"%{nom}%",))
    return lire("lecteur", "SELECT id, nom, prenom, email, telephone FROM clients")


def trouver_client(id_client):
    sql = "SELECT id, nom, prenom, email, telephone FROM clients WHERE id = %s"
    lignes = lire("lecteur", sql, (id_client,))
    return lignes[0] if lignes else None


def creer_client(nom, prenom, email, telephone):
    sql = "INSERT INTO clients (nom, prenom, email, telephone) VALUES (%s, %s, %s, %s)"
    return ecrire("gestionnaire", sql, (nom, prenom, email, telephone))


def modifier_client(id_client, nom, prenom, email, telephone):
    sql = "UPDATE clients SET nom=%s, prenom=%s, email=%s, telephone=%s WHERE id = %s"
    ecrire("gestionnaire", sql, (nom, prenom, email, telephone, id_client))


def supprimer_client(id_client):
    ecrire("admin", "DELETE FROM clients WHERE id = %s", (id_client,))


# ---------- Comptes et transactions ----------
def lister_comptes():
    return lire("lecteur", "SELECT id, client_id, iban, solde FROM comptes")


def trouver_compte(id_compte):
    sql = "SELECT id, client_id, iban, solde FROM comptes WHERE id = %s"
    lignes = lire("lecteur", sql, (id_compte,))
    return lignes[0] if lignes else None


def lister_transactions(compte_id=None):
    if compte_id:
        sql = "SELECT * FROM transactions WHERE compte_id = %s ORDER BY date_operation DESC"
        return lire("lecteur", sql, (compte_id,))
    return lire("lecteur", "SELECT * FROM transactions ORDER BY date_operation DESC")


def virement(source, destination, montant):
    ecrire("gestionnaire", "UPDATE comptes SET solde = solde - %s WHERE id = %s", (montant, source))
    ecrire("gestionnaire", "UPDATE comptes SET solde = solde + %s WHERE id = %s", (montant, destination))
    ecrire("gestionnaire",
           "INSERT INTO transactions (compte_id, montant, libelle) VALUES (%s, %s, %s)",
           (source, -montant, "Virement émis"))
    ecrire("gestionnaire",
           "INSERT INTO transactions (compte_id, montant, libelle) VALUES (%s, %s, %s)",
           (destination, montant, "Virement reçu"))
