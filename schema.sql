-- Couche STOCKAGE – script de création de la base TechStock.
-- Exécuté par database.initialiser_base() : la base se recrée toute seule.
-- TODO (étape 5) : écrire les deux tables à partir du dictionnaire de données
-- (support, section 3.5). N'oubliez aucune contrainte : PRIMARY KEY, NOT NULL,
-- UNIQUE, CHECK, DEFAULT, REFERENCES.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS produits (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT UNIQUE NOT NULL,
    nom  TEXT NOT NULL,
    quantite    INTEGER NOT NULL CHECK (quantite >= 0),
    prix REAL NOT NULL CHECK (prix >=0),
    seuil_alerte INTEGER NOT NULL DEFAULT 5,
    categorie TEXT NOT NULL,
    fournisseur TEXT
);
CREATE TABLE IF NOT EXISTS ventes (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    date_vente TEXT NOT NULL,
    quantite    INTEGER NOT NULL CHECK (quantite > 0),
    prix_unitaire REAL NOT NULL CHECK (prix_unitaire >=0),
    produit_id INTEGER NOT NULL REFERENCES produits(id)
);
