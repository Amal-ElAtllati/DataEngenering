# Rapport Final du Projet Mexora (Livrables L2 & L8)

---
## PARTIE 1 : JUSTIFICATION DES CHOIX ARCHITECTURAUX (Livrable L2)
---

### 1.1. Granularité de la table de faits
La granularité choisie pour la table `fait_ventes` est la **ligne de commande unitaire** (un produit spécifique acheté par un client spécifique lors d'une transaction unique). 

**Justification :** 
C’est la maille la plus fine disponible (grain atomique). L'adoption de cette granularité nous permet d'offrir une flexibilité analytique maximale. Si nous avions agrégé la table au niveau de la commande entière (le ticket de caisse total), nous n'aurions pas pu croiser les données financières avec la dimension `dim_produit` pour répondre aux questions analytiques comme l’analyse des catégories en retour ou le Top 10 des produits vendus.

### 1.2. Mesures et règles d'additivité
Les mesures intégrées au Data Warehouse ont été soigneusement modélisées en fonction de leurs comportements mathématiques :

1. **Mesures Totalement Additives :** `quantite_vendue`, `montant_ht`, `montant_ttc`, `cout_livraison`.
   *Justification :* Ces mesures peuvent être additionnées sans aucune perte de sens géométriquement, quels que soient les axes d'analyse (ex: la somme des montants par mois, par région ou par livreur est toujours valide).
2. **Mesure Semi-Additive :** `delai_livraison_jours`.
   *Justification :* On ne peut pas "sommer" les délais de livraison pour un mois donné (cela donnerait un chiffre absurde). Cependant, on peut les moyenner ou obtenir un min/max. Elle est donc semi-additive.
3. **Mesure Non-Additive :** `remise_pct` et `Taux de retour` (calculé dans Power BI).
   *Justification :* Un pourcentage ne s'additionne jamais entre plusieurs régions. Si Casablanca a 3% de remise et Tanger 5%, le total marocain n'est pas 8%. Il s'agit de mesures non-additives calculées dynamiquement.

### 1.3. Gestion des SCD (Slowly Changing Dimensions)
Afin de préserver la vérité historique des données (Time-Variant), nous avons acté de recourir à des **SCD de Type 2** dans deux contextes critiques :

- **Cas N°1 : La dimension Produit (`dim_produit`)**
  *Justification et choix :* SCD Type 2. Un iPhone peut passer de la catégorie "Téléphones" à "Smartphones". Si nous utilisions un SCD Type 1 (écrasement), toutes les ventes d'il y a 3 ans seraient faussement rattachées aux "Smartphones", altérant le rapport de CA historique. Le SCD 2 crée une nouvelle version de la ligne produit et ferme l'ancienne via les champs `date_fin` et `est_actif = FALSE`.
- **Cas N°2 : La dimension Client (`dim_client`)**
  *Justification et choix :* SCD Type 2. Le `segment_client` évolue (passage de Bronze à Silver puis Gold). L'entreprise a besoin de savoir si le client était "Bronze" lorsqu'il a acheté en 2022, et "Gold" en 2024. Le SCD 2 nous garantit des rapports de "Panier Moyen par Segment" exacts, étanches et non antidatés.

---
## PARTIE 2 : INSIGHTS MÉTIER DÉCOUVERTS (Livrable L8)
---

Après le déploiement du pipeline ETL et l'exploration de notre Data Warehouse sous Power BI, voici les conclusions analytiques saillantes qui peuvent piloter les décisions du Directeur Général de Mexora :

### 1. Phénomène de saisonnalité : « L'Effet Ramadan »
Notre KPI "Indice Ramadan" modélisé en DAX démontre mathématiquement une **surperformance nette des ventes dans la catégorie « Alimentation »** durant le mois sacré comparé au volume de consommation normal du reste de l'année. 
*Recommandation :* Redimensionner les chaînes logistiques (froid) et augmenter significativement le budget d'acquisition sur la gamme Alimentation dès la fin du mois de Chaâbane pour sécuriser la disponibilité physique en entrepôt.

### 2. Typologie client et stratégie de rétention
L’analyse par segment met en relief une véritable loi de Pareto.  Le panier moyen d'un client **Gold** est extraordinairement plus élevé (proche des 12 000 MAD en moyenne) face aux clients de rang Bronze. Les clients Gold trustent l'achat des produits "Électroniques / Smartphones", expliquant cette différence.
*Recommandation :* Il est mathématiquement plus rentable de créer des campagnes promotionnelles (push SMS) visant à convertir les clients "Silver" actuels en clients "Gold" plutôt que de financer l'acquisition au clic de profils "Bronze" aléatoires sur les réseaux sociaux. 

### 3. Point d'alerte : Taux de retour
Notre tableau de bord équipé d'alertes visuelles (formatting conditionnel) indique que certaines rubriques frôlent ou pulvérisent le seuil tolérable de **5% de retours**. La corrélation pointe souvent du doigt soit la "Mode" (erreurs de tailles mal documentées sur le site de e-commerce), soit du matériel électronique d'entrée de gamme touché par des pannes au déballage (DoA).
*Recommandation :* Auditer immédiatement les fiches descriptives des catégories dans le "Rouge", et appliquer des pénalités financières aux fournisseurs dont le taux de produit défectueux plombe la réputation logistique de Mexora.

### 4. Expansion sectorielle
Graphiquement, la carte choroplèthe prouve l'hypercentralisation du Chiffre d'Affaires sur les axes majeurs (Casablanca-Settat, puis le pôle Tanger-Tétouan où se situe la majorité de l'activité).
*Recommandation :* Explorer des facilités de livraison vers l’Oriental ou l’axe Sud, pour y capturer des parts de marché inexploitées, quitte à subir des coûts de livraison (mesure `cout_livraison`) légèrement plus pénalisants au démarrage.
