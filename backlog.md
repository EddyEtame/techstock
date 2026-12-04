# Backlog – TechStock

## US1 – Importer les produits (Must)
En tant que gérant, je veux importer les produits du fichier afin de ne pas tout retaper à la main.

Critères d'acceptation :
- Étant donné un fichier avec des produits valides, quand le gérant lance l'import, alors les produits sont enregistrés.
- Étant donné deux lignes avec la même référence, quand le gérant lance l'import, alors la première est gardée et la deuxième est rejetée avec la raison.
- Étant donné un prix vide ou invalide, quand le gérant lance l'import, alors la ligne est rejetée avec la raison.
- Étant donné une quantité négative, quand le gérant lance l'import, alors la ligne est rejetée avec la raison.
- Étant donné un produit sans seuil d'alerte ni fournisseur, quand il est importé, alors le seuil vaut 5 et le fournisseur est « Inconnu ».

## US2 – Chercher un produit (Must)
En tant que vendeur, je veux chercher un produit afin de dire au client s'il est en stock.

## US3 – Enregistrer une vente (Must)
En tant que vendeur, je veux enregistrer une vente afin de mettre le stock à jour.

Critères d'acceptation :
- Étant donné un produit avec 10 en stock, quand je vends 3 unités, alors la vente est enregistrée et le stock passe à 7.
- Étant donné un produit avec 5 en stock, quand je veux en vendre 8, alors la vente est refusée et le stock reste à 5.
- Étant donné une quantité de 0 ou négative, quand j'enregistre la vente, alors elle est refusée.
- Étant donné un produit à 20 €, quand j'en vends 2, alors le montant de la vente est de 40 €.

## US4 – Voir les alertes de stock (Must)
En tant que responsable des achats, je veux voir les produits presque épuisés afin de les recommander à temps.

## US5 – Voir le chiffre d'affaires (Must)
En tant que gérant, je veux voir le total d'argent des ventes afin de savoir si le magasin marche bien.

## US6 – Voir la valeur du stock (Must)
En tant que gérant, je veux connaître la valeur totale de mon stock afin de savoir combien valent les produits restants.