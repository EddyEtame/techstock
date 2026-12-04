"""Couche DONNÉES – accès à la base SQLite.

Règles :
- une fonction = une requête SQL (ou presque) ;
- requêtes TOUJOURS paramétrées avec ? (jamais de f-string dans du SQL) ;
- aucune règle métier ici (ce module ne décide pas si une vente est autorisée) ;
- AUCUNE fonction de ce module ne fait commit() : c'est metier.py qui décide quand une
  opération est terminée et la valide (commit) ou l'annule (rollback).
"""
import sqlite3

import config


def get_connexion(db_path=None):
    """Ouvre une connexion (config.DB_PATH par défaut, ":memory:" pour les tests).
    
    Active row_factory = sqlite3.Row et PRAGMA foreign_keys = ON. Retourne la connexion.
    """
    if db_path is None:
        db_path = config.DB_PATH
    connexion = sqlite3.connect(db_path)
    connexion.row_factory = sqlite3.Row
    connexion.execute("PRAGMA foreign_keys = ON") 
    return connexion


def initialiser_base(connexion):
    """Lit config.SCHEMA_PATH et exécute le script (executescript)."""
    path = config.SCHEMA_PATH
    contenu_fichier = path.read_text(encoding="utf-8")
    
    return connexion.executescript(contenu_fichier)

    
def vider_tables(connexion):
    """Supprime toutes les ventes puis tous les produits (pourquoi dans cet ordre ?). Pas de commit()."""
    # TODO (étape 5)
    connexion.execute("DELETE FROM ventes")
    connexion.execute("DELETE FROM produits")

def inserer_produit(connexion, produit):
    """Insère un produit (dict propre issu de valider_produit). Retourne l'id créé. Pas de commit()."""
    new = connexion.execute("INSERT INTO produits (reference, nom, quantite, prix, seuil_alerte, categorie, fournisseur) VALUES (?, ?, ?, ?, ?, ?, ?)", (produit["reference"], produit["nom"], produit["quantite"], produit["prix"], produit["seuil_alerte"], produit["categorie"], produit["fournisseur"]),)
    return new.lastrowid

def lister_produits(connexion):
    """Retourne tous les produits triés par référence."""
    # TODO (étape 5)
    show = connexion.execute("SELECT * FROM produits ORDER BY reference")
    return show.fetchall()

def trouver_par_reference(connexion, reference):
    """Retourne le produit (sqlite3.Row) ou None."""
    # TODO (étape 5)
    search = connexion.execute("SELECT * FROM produits WHERE reference = ?", (reference,),)

    return search.fetchone()

def rechercher_produits(connexion, mot_cle):
    """Produits dont le nom OU la catégorie contient mot_cle, triés par nom.

    La recherche doit ignorer la casse, y COMPRIS pour les lettres accentuées :
    "écran", "ÉCRAN" et "Écran" doivent trouver les mêmes produits.
    Piège : LIKE de SQLite n'ignore la casse que pour les lettres sans accent.
    Piste : récupérer les produits puis filtrer en Python avec .casefold().
    """
    # TODO (étape 5)
    mot_cle = mot_cle.casefold()
    trouves = []
    list_by_names = connexion.execute("SELECT * FROM produits ORDER BY nom")
    for list_by_name in list_by_names:
        if mot_cle in list_by_name["nom"].casefold() or mot_cle in list_by_name["categorie"].casefold():
            trouves.append(list_by_name)

    return trouves


def modifier_quantite(connexion, produit_id, quantite):
    """Met à jour le stock d'un produit. Pas de commit()."""
    # TODO (étape 6)
    changement = connexion.execute("UPDATE produits SET quantite = ? WHERE id = ?", (quantite, produit_id))

def inserer_vente(connexion, produit_id, date_vente, quantite, prix_unitaire):
    """Insère une vente. Pas de commit()."""
    # TODO (étape 6)
    new = connexion.execute("INSERT INTO ventes (date_vente, quantite, prix_unitaire, produit_id) VALUES (?, ?, ?, ?)", (date_vente, quantite, prix_unitaire, produit_id,))

    return new.lastrowid


def produits_en_alerte(connexion):
    """Produits dont quantite <= seuil_alerte (RG6), du plus faible stock au plus élevé."""
    # TODO (étape 6)
    alerts = connexion.execute("SELECT * FROM produits WHERE quantite <= seuil_alerte ORDER BY quantite ASC")
    
    return alerts.fetchall()

    
def chiffre_affaires_total(connexion):
    """Somme de quantite * prix_unitaire sur toutes les ventes (0 s'il n'y en a aucune)."""
    # TODO (étape 7)
    ca = connexion.execute("SELECT SUM(prix_unitaire * quantite) FROM ventes").fetchone()[0]
    if ca is None:
       ca = 0

    return ca

    
def valeur_stock(connexion):
    """Somme de prix * quantite sur tous les produits."""
    # TODO (étape 7)
    valeur_stock = connexion.execute("SELECT SUM(prix * quantite) FROM produits").fetchone()[0]
    if valeur_stock is None:
       valeur_stock = 0

    return valeur_stock

# ---------------------------------------------------------------- BONUS
def modifier_prix(connexion, reference, prix):
    """BONUS – Modifie le prix. Retourne le nombre de lignes modifiées (rowcount). Pas de commit()."""
    raise NotImplementedError


def supprimer_produit(connexion, reference):
    """BONUS – Supprime un produit. Retourne le nombre de lignes supprimées. Pas de commit()."""
    raise NotImplementedError


def compter_ventes_produit(connexion, produit_id):
    """BONUS – Nombre de ventes d'un produit (utile pour RG7)."""
    raise NotImplementedError


def ca_par_categorie(connexion):
    """BONUS – CA et nombre d'articles par catégorie (JOIN + GROUP BY), CA décroissant."""
    raise NotImplementedError


def top_produits(connexion, limite=5):
    """BONUS – Les produits les plus vendus en quantité."""
    raise NotImplementedError
