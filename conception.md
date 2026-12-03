# Conception – TechStock

## 1. Rôle de chaque fichier

| Fichier | Rôle | Ce qu'il ne fait jamais |
|---|---|---|
| `config.py` | Constantes : chemins, séparateur `;`, valeurs par défaut, catégories autorisées | contenir de la logique |
| `csv_service.py` | Lire un CSV en liste de dictionnaires, écrire une liste de dictionnaires en CSV | appliquer une règle métier |
| `validation.py` | Nettoyer et valider une ligne brute : dictionnaire propre ou `ErreurValidation` | lire un fichier ou accéder à la base |
| `database.py` | Connexion SQLite et requêtes SQL, une fonction par requête | décider si une opération est permise, faire `commit()` |
| `metier.py` | Règles RG1 à RG10, enchaînement CSV → validation → base, `commit()` / `rollback()` | `print()` ou `input()` |
| `main.py` | Menu, saisies, affichage, messages d'erreur | contenir du SQL |
| `schema.sql` | Création des tables et de leurs contraintes | |
| `tests/` | Tests pytest sur une base en mémoire | toucher `techstock.db` |

## 2. Règles de gestion → fonctions

Plusieurs règles sont protégées deux fois : un contrôle en Python, qui donne un message clair, et une contrainte SQL, qui sert de filet de sécurité si un bug laisse passer une mauvaise donnée.

| Règle | Fonction(s) | Fichier(s) | Python / SQL |
|---|---|---|---|
| RG1 – référence unique | `importer_produits` (ensemble des références déjà vues, le doublon est rejeté) + contrainte d'unicité sur `reference` | metier.py, schema.sql | les deux |
| RG2 – prix ≥ 0, quantité entière ≥ 0 | `convertir_prix`, `convertir_entier` (appelées par `valider_produit`) + contraintes ≥ 0 sur `prix` et `quantite` | validation.py, schema.sql | les deux |
| RG3 – seuil absent → 5, fournisseur absent → « Inconnu » | `valider_produit` (valeurs `SEUIL_ALERTE_DEFAUT` et `FOURNISSEUR_DEFAUT` de config.py) + valeur par défaut 5 sur `seuil_alerte` | validation.py, schema.sql | les deux |
| RG4 – quantité vendue > 0 et ≤ stock | `enregistrer_vente` + contrainte > 0 sur `ventes.quantite` | metier.py, schema.sql | les deux |
| RG5 – une vente diminue le stock | `enregistrer_vente` appelle `modifier_quantite` | metier.py, database.py | les deux |
| RG6 – alerte quand quantite <= seuil_alerte | `produits_en_alerte` (requête) ; `enregistrer_vente` renvoie l'alerte après une vente | database.py, metier.py | les deux |
| RG7 – pas de suppression d'un produit déjà vendu (bonus) | `supprimer_produit` vérifie avec `compter_ventes_produit` + clé étrangère de `ventes` | metier.py, database.py, schema.sql | les deux |
| RG8 – lignes invalides rejetées avec la raison | `importer_produits` écrit `exports/rejets_produits.csv` avec `ecrire_csv` ; `importer_ventes` en bonus | metier.py, csv_service.py | Python |
| RG9 – l'historique des ventes ne modifie pas le stock (bonus) | `importer_ventes` appelle `inserer_vente` mais jamais `modifier_quantite` | metier.py, database.py | Python |
| RG10 – prix de la vente = prix au moment de la vente | `enregistrer_vente` passe le prix actuel du produit à `inserer_vente`, gardé dans `prix_unitaire` | metier.py, database.py, schema.sql | les deux |

Remarque : si le contrôle du stock dans `enregistrer_vente` avait un bug, la contrainte ≥ 0 sur `produits.quantite` refuserait quand même un stock négatif.

## 3. Parcours d'une donnée

### Import de produits.csv (choix 1 du menu)

```
data/produits.csv                une ligne de texte = un produit
        │
        ▼  csv_service.lire_csv()
liste de dictionnaires           toutes les valeurs sont des chaînes : "19.90", "  Webcam HD 1080p  ", ""
        │
        ▼  metier.lire_csv_verifie()
même liste                       colonnes de l'en-tête vérifiées, sinon ErreurMetier
        │
        ▼  metier.importer_produits(), pour chaque ligne :
        ├─ validation.valider_produit()
        │     ├─ ligne correcte → dictionnaire propre et typé (prix en float, quantite en int, référence en majuscules…)
        │     └─ ligne invalide → ErreurValidation, la ligne part dans les rejets avec la raison (RG8)
        ├─ référence déjà vue → rejet du doublon (RG1)
        └─ database.inserer_produit() → INSERT dans produits, sans commit
        │
        ▼  un seul commit() à la fin, dans metier
techstock.db, table produits     24 produits avec le fichier fourni
exports/rejets_produits.csv      8 lignes rejetées (fichier réécrit à chaque import, même vide)
```

Le choix 1 passe par `reinitialiser_et_importer()` : le CSV est lu et vérifié avant de vider les tables (`vider_tables`), puis vider et importer forment une seule transaction. Si le fichier est absent ou mal formé, la base n'est pas touchée.

### Vente (choix 4 du menu)

```
main.py                     saisie de la référence et de la quantité
   ▼
metier.enregistrer_vente()  vérifie RG4 et décide
   ├─ database.trouver_par_reference()
   ├─ database.inserer_vente()       prix du moment (RG10)
   └─ database.modifier_quantite()   nouveau stock (RG5)
   ▼
un seul commit(), ou rollback() en cas d'erreur
   ▼
main.py                     affiche le montant, le stock restant et l'alerte éventuelle (RG6)
```

## 4. Brouillon des tables

### produits

| Colonne | Type | Contraintes |
|---|---|---|
| id | INTEGER | clé primaire, auto-incrémentée |
| reference | TEXT | obligatoire, unique (RG1) |
| nom | TEXT | obligatoire |
| categorie | TEXT | obligatoire |
| prix | REAL | obligatoire, ≥ 0 (RG2) |
| quantite | INTEGER | obligatoire, ≥ 0 (RG2) |
| seuil_alerte | INTEGER | obligatoire, 5 par défaut (RG3) |
| fournisseur | TEXT | facultatif (« Inconnu » est mis par la validation, RG3) |

### ventes

| Colonne | Type | Contraintes |
|---|---|---|
| id | INTEGER | clé primaire, auto-incrémentée |
| produit_id | INTEGER | obligatoire, clé étrangère vers produits(id) |
| date_vente | TEXT | obligatoire, format AAAA-MM-JJ |
| quantite | INTEGER | obligatoire, > 0 (RG4) |
| prix_unitaire | REAL | obligatoire, prix au moment de la vente (RG10) |

Relation : un produit a de 0 à N ventes. Dans SQLite, les clés étrangères sont désactivées par défaut : il faut exécuter `PRAGMA foreign_keys = ON` à chaque connexion.

## 5. Questions de conception

**Pourquoi la vérification « stock suffisant » est-elle dans metier.py et pas dans database.py ?**
C'est une règle de gestion (RG4) : c'est au métier de décider si une vente est autorisée. database.py exécute des requêtes sans rien décider. Si la règle change un jour, seul metier.py change, et on peut la tester sans toucher au SQL.

**Pourquoi `modifier_quantite` et `inserer_vente` ne font-elles pas `commit()` ?**
Une vente, c'est deux écritures : la ligne dans `ventes` et la mise à jour du stock. Elles doivent réussir ensemble ou pas du tout : c'est une transaction. `enregistrer_vente` fait un seul `commit()` après les deux, ou `rollback()` en cas d'erreur. Si chaque fonction validait de son côté, une erreur entre les deux laisserait une vente enregistrée avec un stock faux.

**Pourquoi stocker `prix_unitaire` dans `ventes` alors que le prix est déjà dans `produits` ?**
RG10 : le prix d'une vente est celui du jour de la vente. Si le prix du produit change ensuite, le chiffre d'affaires des ventes passées ne doit pas bouger. Le CA se calcule donc avec `ventes.prix_unitaire`, pas avec `produits.prix`.

**Quelle contrainte SQL garantit RG1 ? Laquelle garantit qu'une vente référence un produit existant ?**
RG1 : la contrainte UNIQUE sur `produits.reference`. Pour la vente : la clé étrangère `produit_id` qui référence `produits(id)`, à condition d'activer `PRAGMA foreign_keys = ON`.

**Pourquoi `vider_tables` supprime-t-elle les ventes avant les produits ?**
Les ventes pointent vers les produits. Avec les clés étrangères actives, supprimer d'abord un produit encore utilisé par une vente serait refusé.
