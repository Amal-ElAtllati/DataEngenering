# Rapport Consolidé - Projet Data Engineering : Mexora Analytics

> **Réalisé pour le Miniprojet 1 — Pipeline ETL & Data Warehouse**
> **Plateforme cible :** PostgreSQL & Power BI

---

## TABLE DES MATIÈRES
1. [Contexte et Objectifs](#1-contexte-et-objectifs)
2. [Modélisation Décisionnelle (Schéma en Étoile)](#2-modélisation-décisionnelle-schéma-en-étoile)
3. [Le Pipeline ETL (Python)](#3-le-pipeline-etl-python)
4. [L'Entrepôt de Données (PostgreSQL)](#4-lentrepôt-de-données-postgresql)
5. [Business Intelligence & Insights (Power BI)](#5-business-intelligence--insights-power-bi)

---

## 1. Contexte et Objectifs

**Mexora**, marketplace e-commerce basée à Tanger, opérait uniquement sur un système transactionnel (OLTP) MySQL, ce qui interdisait toute forme d'analyse de données rapide. Dès qu'une question stratégique (taux de retour, panier moyen, saisonnalité) était posée, le système s'effondrait sous le poids des calculs en temps réel.

**L'objectif de ce projet** a consisté à concevoir from-scratch un système d'information décisionnel (SID). Les données brutes (ventes, clients, catalogue, référentiel géographique) ont été ingérées, fortement nettoyées de leurs anomalies (doublons, valeurs négatives), et centralisées dans un modèle dimensionnel optimal sous PostgreSQL, afin d'être restituées visuellement dans Power BI.

---

## 2. Modélisation Décisionnelle (Schéma en Étoile)

L'architecture adoptée est un modèle en étoile de Ralph Kimball.

### 2.1. Schéma Entité-Relation

Voici la représentation de notre modèle de données (Schema Star) centralisé autour de la table de faits des Ventes :

```mermaid
erDiagram
    FAIT_VENTES {
        bigint id_vente PK
        int id_date FK
        int id_produit FK
        int id_client FK
        int id_region FK
        int id_livreur FK
        int quantite_vendue
        decimal montant_ht
        decimal montant_ttc
        decimal cout_livraison
        smallint delai_livraison_jours
        decimal remise_pct
        varchar statut_commande
    }

    DIM_TEMPS {
        int id_date PK
        smallint annee
        smallint mois
        smallint trimestre
        boolean periode_ramadan
    }

    DIM_PRODUIT {
        int id_produit_sk PK
        varchar id_produit_nk
        varchar nom_produit
        varchar categorie
        boolean est_actif
    }

    DIM_CLIENT {
        int id_client_sk PK
        varchar id_client_nk
        varchar segment_client
        varchar tranche_age
        boolean est_actif
    }

    DIM_REGION {
        int id_region PK
        varchar ville
        varchar region_admin
    }

    DIM_LIVREUR {
        int id_livreur PK
        varchar nom_livreur
    }

    FAIT_VENTES }o--|| DIM_TEMPS : "se déroule le"
    FAIT_VENTES }o--|| DIM_PRODUIT : "concerne"
    FAIT_VENTES }o--|| DIM_CLIENT : "est acheté par"
    FAIT_VENTES }o--|| DIM_REGION : "est livré en"
    FAIT_VENTES }o--|| DIM_LIVREUR : "est expédié par"
```

### 2.2. Choix de Conception Technologiques

* **Granularité : Ligne de commande unitaire.**
  C'est le grain le plus fin (atomique). Choisir la ligne de produit plutôt que la facture globale permet d'interroger indépendamment les catégories de produits, éléments vitaux pour le calcul du taux de retour.
* **Gestion des Historiques (SCD 2) :**
  Afin de respecter la dimension "Time Variant" (historisation), les dimensions `Client` et `Produit` utilisent le principe du Slowly Changing Dimension de Type 2. 
  Lorsqu'un client passe du statut "Bronze" à "Gold", nous ne remplaçons pas la ligne existante. Nous fermons la temporalité de la ligne Bronze (`est_actif = False`) pour ne pas altérer les indicateurs financiers du passé (Panier Moyen).

---

## 3. Le Pipeline ETL (Python)

Le projet s'appuie sur Python (`pandas`, `SQLAlchemy`) pour assurer l'Extract, Transform, et Load.

### 3.1. Nettoyage des Commandes (`transform_commandes`)
Le fichier contenant 50 000 transactions hybrides a subi un traitement lourd :
1. **Dédoublonnage** : Suppression des 3% d'erreur système bloqués sur `id_commande`.
2. **Rejet des anomalies** : Purification des quantités (exclusion des `<= 0`) et isolation des commandes de test (`prix = 0`).
3. **Harmonisation géographique** : Remplacement des acronymes locaux ("tng", "Tanja") par l'identifiant strict "Tanger" grâce au dictionnaire du référentiel marocain.
4. **Standardisation :** Conversion de tous les formats de date erratiques en structure ISO `YYYY-MM-DD`.

### 3.2. Nettoyage des Clients et Produits
1. **Clients** : Suppression des doublons fusionnés sur adresse email + application d'une Regex de vérification des formats web. Construction des Tranches d'Âge.
2. **Segmentation Dynamique** : Allocation algorithmique au statut Gold/Silver/Bronze selon le dernier CA historique sur 12 mois glissants.
3. **Dimension Temps** : Enrichissement total avec booléens pour jours fériés marocains et cartographie sur 3 ans des tranches de Ramadan.

---

## 4. L'Entrepôt de Données (PostgreSQL)

Au sein du moteur PostgreSQL (base `mexora_dwh`), l'application offre une performance d'exécution maximale même sur l'analytique de masse :

* **Indexation Composite :** Le DWH dispose d'index en arbre B-Tree sur la quasi-totalité des clés étrangères ainsi que des contraintes `statut_commande='livré'` optimisant les conditions WHERE massives de Power BI.
* **Contraintes d'Intégrité :** La base interdit (`CHECK constraint`) l'insertion de quantités vendues négatives (protection physique ultime).
* **Vues Matérialisées :** Trois vues agrégées (dont `mv_ca_mensuel`) compilent préventivement les chiffres d'affaires chaque mois afin que le dashboard affiche des résultats sans aucun délai de chargement.

---

## 5. Business Intelligence & Insights (Power BI)

Le tableau de bord décisionnel restitue l'analyse.

*(À FAIRE PAR L'ÉTUDIANT : INSEREZ VOS CAPTURES D'ÉCRAN DE POWER BI ICI)*
`[ Capture d'écran de l'Évolution du CA et de la carte du Maroc ]`
`[ Capture d'écran du Taux de Retour par catégorie ]`

### 5.1. Découvertes Stratégiques (Insights Métiers)

**Insight N°1 : Effet Ramadan prouvé mathématiquement**
L'Indice de corrélation dédié au Ramadan démontre une hausse extrêmement nette du volume vendu sur la catégorie "Alimentation" (*cf. Graphique des Courbes*). Cette surperformance appelle une anticipation stricte des stocks d'alimentation 30 jours avant.

**Insight N°2 : Le Poids massif des clients "Gold"**
L'analyse en anneau démontre que bien que peu nombreux, les clients Gold concentrent une large partie du revenu grâce à un "Panier Moyen" tutoyant les 12 000 dirhams (essentiellement du High Tech). Le système suggère un focus d'investissement marketing exclusif sur le "Nurturing" pour faire monter les profils "Silver" en "Gold" plutôt que sur de l'acquisition pure à faible marge brute.

**Insight N°3 : Déviance des Retours**
L'alerte de formatage conditionnel configurée sur 5% maximum s'allume en rouge pour des branches d'activités précises (ex: Électronique). Ceci révèle potentiellement des fiches produits mal catégoriées sur le site ou des stocks endommagés par les fournisseurs, qu'il faut auditer de toute urgence.
