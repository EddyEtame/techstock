"""Couche DONNÉES – lecture et écriture de fichiers CSV.

Règle : ce module ne connaît AUCUNE règle métier. Il lit et écrit, c'est tout.
"""
import csv

import config


def lire_csv(chemin):
  
    if not chemin.exists():
        raise FileNotFoundError(f"Fichier introuvable : {chemin}")
    with open(chemin, encoding="utf-8", newline="") as fichier:
         
      
        lecteur = csv.DictReader(fichier, delimiter=config.SEPARATEUR)
        lignes = list(lecteur)
    return lignes


def ecrire_csv(chemin, lignes, colonnes):
    """Écrit une liste de dictionnaires dans un fichier CSV avec un en-tête.

    chemin  : Path du fichier à créer (le dossier parent est créé s'il n'existe pas)
    lignes  : liste de dictionnaires
    colonnes: liste des noms de colonnes, dans l'ordre souhaité
    Astuce : DictWriter(..., extrasaction="ignore") ignore les clés en trop.
    """
    # TODO (étape 3)
    raise NotImplementedError
