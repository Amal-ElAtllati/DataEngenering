# LIVRABLE L2 : Document de justification des choix (Max 2 pages)

## 1. Granularité de la table de faits
La granularité retenue pour la table `fait_ventes` est la **ligne de commande unitaire** (un produit acheté par transaction). 
**Justification :** Cette maille atomique offre la flexibilité maximale. Si la maille était "le ticket de caisse total", il serait impossible de croiser les données avec la dimension Produit (ex: pour isoler les retours de la catégorie "Électronique"). Le grain le plus fin permet des requêtes analytiques profondes.

## 2. Mesures et règles d'additivité
- **Création de mesures totalement additives :** `quantite_vendue`, `montant_ht`, `montant_ttc`, `cout_livraison`. Ces mesures peuvent être sommées de toutes les manières (par mois, par région, par livreur) sans jamais fausser le total de l'entreprise.
- **Création de mesure semi-additive :** `delai_livraison_jours`. Cette mesure a du sens lorsqu'elle est moyennée (AVG) pour évaluer la performance d'un livreur, mais elle ne peut pas être additionnée (SUM).
- **Mesure non-additive :** `remise_pct`. Un taux en pourcentage nécessite un calcul au prorata et ne peut être additionné entre deux régions.

## 3. Gestion des Slowly Changing Dimensions (SCD)
Afin de concevoir un Data Warehouse "Time-Variant", nous avons opté pour le **SCD de Type 2** sur deux dimensions clés au lieu du Type 1 (qui écraserait simplement la donnée).

**Cas d'usage 1 : Dimension `dim_produit`**
*Justification :* Les produits Mexora peuvent changer de catégorie au fil du temps (ex: "Téléphones" devenant "Smartphones"). En SCD Type 2, l'apparition des champs `date_debut`, `date_fin` et `est_actif` permet de créer une nouvelle version du produit sans altérer l'ancienne. Ainsi, le chiffre d'affaires calculé pour la section "Téléphones" en 2022 restera intact au lieu d'être artificiellement vidé.

**Cas d'usage 2 : Dimension `dim_client`**
*Justification :* L'attribution du `segment_client` est dynamique selon les achats des 12 derniers mois. Lors du passage d'un client au statut "Gold", l'historique de ses achats doit rester associé à son ancien statut "Bronze". Le SCD 2 garantit que le calcul du panier moyen par segment (exigé dans le tableau de bord) est historiquement exact et non rétroactif.
