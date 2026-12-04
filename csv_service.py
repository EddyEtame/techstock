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
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=colonnes, delimiter=config.SEPARATEUR, extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)