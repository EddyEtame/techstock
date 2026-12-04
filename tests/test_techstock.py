"""Tests automatisés – à compléter (étape 9). Lancer : python -m pytest -v

Ces 3 exemples échouent tant que le code n'est pas écrit (NotImplementedError) : normal.
"""
import pytest

import metier
from validation import ErreurValidation, convertir_prix
import database
from metier import ErreurMetier


# --- Exemple fourni : un test de validation (passe après l'étape 4) -------------
def test_prix_avec_virgule():
    assert convertir_prix("7,50") == 7.5


# --- Exemple fourni : un test qui attend une exception (passe après l'étape 4) --
def test_prix_vide_refuse():
    with pytest.raises(ErreurValidation):
        convertir_prix("")


# --- Exemple fourni : un test qui utilise la base en mémoire (fixture) ----------
# Passe seulement quand les étapes 3, 4 et 5 sont terminées ET que le dictionnaire
# CATEGORIES de config.py est complet (sinon des produits valides sont rejetés).
def test_import_produits(connexion):
    nb, rejets = metier.importer_produits(connexion)
    assert nb == 24
    assert len(rejets) == 8


def test_vente_decremente_stock(connexion):
    metier.importer_produits(connexion)
    montant, stock, alerte = metier.enregistrer_vente(connexion, "REF001", 5)
    assert montant == 99.50
    assert stock == 40
    produit = database.trouver_par_reference(connexion, "REF001")
    assert produit["quantite"] == 40


def test_vente_superieure_au_stock(connexion):
    metier.importer_produits(connexion)
    with pytest.raises(ErreurMetier):
        metier.enregistrer_vente(connexion, "REF011", 1)
    produit = database.trouver_par_reference(connexion, "REF011")
    assert produit["quantite"] == 0


def test_vente_quantite_nulle(connexion):
    metier.importer_produits(connexion)
    with pytest.raises(ErreurMetier):
        metier.enregistrer_vente(connexion, "REF001", 0)


def test_alerte_quantite_egale_seuil(connexion):
    metier.importer_produits(connexion)
    montant, stock, alerte = metier.enregistrer_vente(connexion, "REF002", 7)
    assert stock == 5
    assert alerte is True


def test_recherche_avec_accents(connexion):
    metier.importer_produits(connexion)
    attendus = {"REF003", "REF004", "REF022"}
    for mot in ("écran", "ÉCRAN", "Écran"):
        trouves = {p["reference"] for p in database.rechercher_produits(connexion, mot)}
        assert trouves == attendus