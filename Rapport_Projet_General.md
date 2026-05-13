# RAPPORT DE PROJET DATA ENGINEERING
**Titre : Conception et Déploiement du Data Warehouse Mexora Analytics**

---

## 1. INTRODUCTION ET CONTEXTE

**Mexora** est une marketplace e-commerce opérant sur tout le territoire marocain (Tanger, Casablanca, etc.). Son système de base de données d'origine (MySQL) était un système transactionnel (OLTP) pur, parfaitement adapté pour enregistrer les commandes individuelles des clients, mais incapable de réaliser des calculs d'analyse massifs sans s'effondrer.
Le Directeur Général a formulé le besoin critique de pouvoir analyser le Chiffre d'Affaires, la segmentation client (Gold/Silver), les taux de retours produits, et les effets saisonniers (Ramadan) de manière instantanée.
Ce projet a donc eu pour objectif la création complète d'un **Système d'Information Décisionnel (SID)** depuis la récupération des données sales jusqu'au tableau de bord.

---

## 2. ARCHITECTURE GLOBALE DU SYSTÈME

La solution déployée repose sur une architecture moderne typique du Data Engineering en 3 piliers :
1. **L'ETL (Extract, Transform, Load)** : Développé intégralement en langage Python via la librairie `pandas`. Son rôle est de pomper les données hétérogènes (CSV, JSON), de les nettoyer, et de les charger.
2. **L'Entrepôt de Données (PostgreSQL)** : Base de données modélisée en schéma en étoile (OLAP) optimisée pour la lecture statistique grâce à des Index et des Vues Matérialisées.
3. **Le Dashboard (Power BI)** : L'outil de restitution "Business Intelligence" interactif connecté nativement à PostgreSQL pour la prise de décision.

---

## 3. PHASE ETL (NETTOYAGE ET GESTION DES DONNÉES)

Les données fournies initialement contenaient de nombreuses anomalies intentionnelles qui ont été réparées mathématiquement par notre pipeline Python.

* **Données des Commandes :** Suppression des 3% de doublons bloqués sur `id_commande`, retrait des lignes tests (prix = 0) et des quantités impossibles (négatives).
* **Données Géographiques :** Utilisation d'un référentiel officiel pour redresser les fautes de frappe (ex: "tng" ou "Tanja" sont devenues uniformément "Tanger").
* **Données Temporelles :** Les dates "15/11/2024" ou "Nov 15" ont été unifiées sous format ISO (`YYYY-MM-DD`). 
* **Création d'Indicateurs :** Algorithmes calculant dynamiquement l'âge des clients à la volée, et attribuant des statuts RFM dynamiques (Gold, Silver, Bronze) basés sur leurs dépenses annuelles respectives.

---

## 4. MODÉLISATION DÉCISIONNELLE (L'ENTREPÔT)

Nous avons adopté le modèle de conception géométrique **"En Étoile"** (Star Schema) popularisé par Ralph Kimball. La table centrale de notre base (`fait_ventes`) contient les mesures quantifiables (Montant, Quantité), pointant vers 5 dimensions analytiques.

### 4.1. Granularité
La maille d'analyse retenue est la **"Ligne de commande unitaire"**. Ce choix d'un grain le plus fin possible offre à l'analyste la liberté de répondre à n'importe quelle question croisée (Exemple : "Analyser tous les produits de type Électronique renvoyés le samedi dans la région de Tanger").

### 4.2. Historisation (SCD Type 2)
Le monde de l'entreprise n'est pas figé : un client évolue, un produit change de département. Pour ne pas effacer le passé, les tables Clients et Produits utilisent le standard du **SCD de Type 2 (Slowly Changing Dimension)**. 
Un client passant de Bronze à Gold ne voit pas son historique de l'an 2022 écrasé : à l'aide des colonnes `date_debut`, `date_fin` et `est_actif=True/False`, nous fermons la ligne Bronze du client, et nous ouvrons une nouvelle ligne Gold. Ainsi, tous les calculs statistiques restent vrais dans le temps (Time-Variant).

### 4.3. Optimisation SQL
Étant donné le volume, nous avons créé dans PostgreSQL :
* Des **Index B-Tree** sur les dates et identifiants, accélérant les agrégations.
* **3 Vues Matérialisées** (ex: `mv_ca_mensuel`) qui "pré-calculent" le chiffre d'affaires et gèlent ce résultat dans le cache, empêchant l'application de ramer lors de l'ouverture du tableau de bord.

---

## 5. RÉSULTATS BUSINESS ET DASHBOARD POWER BI

Le fruit du travail de code se concrétise dans un tableau de bord Power BI permettant à la Direction de piloter visuellement Mexora.

### Indicateur 1 : Le CA Global et son évolution 
Le Chiffre d'Affaires net s'élève à ~194 Millions de Dirhams, polarisé quasi-exclusivement sur la région vitale de l'axe central marocain (Casablanca-Settat / Tanger). 

### Indicateur 2 : La loi de Pareto et le segment "Gold"
Bien que minoritaires en volume brut d'individus, les clients marqués sous le segment "Gold" par nos algorithmes ont un "Panier Moyen" qui truste la première place écrasante du podium, s'élevant à plus de 11 900 MAD par transaction. Le segment "Silver" tombe à 7 500 MAD, prouvant la nécessité urgente d'investir dans la pérennité commerciale des clients Gold en marketing et SAV.

### Indicateur 3 : L'Effet de Saisonnalité (Indice Ramadan)
Un "Indice de surperformance" a été expressément développé en macro-dax (`DIVIDE(MoyenneRamadan, MoyenneNormale)`).
La courbe chronologique avec formatage montre que le volume de ventes de classe "Alimentation" subit une envolée incontestable exactement dans la fenêtre booléenne "Vrai" des jours de Ramadan identifiés, démontrant une hyperconsommation à forte valeur.

### Indicateur 4 : Qualité et Alerte de Retour Produit
Un visuel à barres intègre un formatage conditionnel automatisé sous forme de "Feu Tricolore" (Vert < 3% / Orange / Rouge > 5%). Dès que l'entrepôt remonte une catégorie de produit franchissant ce taux de retour délétère (Souvent la gamme Électronique ou Mode), un audit interne auprès des chaînes logistiques fournisseurs doit être déclenché car la situation dégrade considérablement le P&L (Profits & Losses) de Mexora en coûts de réexpédition incompressibles.

---

## 6. CONCLUSION

Le projet Data Engineering Mexora Analytics est à ce jour un succès technologique intégral. D'un simple fichier log incohérent, nous avons extrait tout le potentiel des données de l'entreprise pour fonder une vérité financière indestructible. L'entreprise peut s'appuyer sur le modèle dimensionnel central robuste et ses rapports en temps réel pour asseoir sa pérennité face à la concurrence féroce de l'e-commerce marocain.
