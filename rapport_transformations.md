# Rapport des Transformations ETL (Livrable L4)

Ce rapport documente les règles de transformation appliquées sur les données sources de Mexora au sein du pipeline ETL. 

## 1. Pipeline des Commandes (`transform_commandes`)

| Règle | Description Métier | Implémentation Code | Impact typique |
|---|---|---|---|
| **R1** | Suppression des commandes dupliquées. | `df.drop_duplicates(subset=['id_commande'], keep='last')` | Environ 3% des lignes ignorées. |
| **R2** | Standardisation des dates hétérogènes. | `pd.to_datetime(df['date_commande'], format='mixed', ...)` | Dates invalides parsées à NaT puis supprimées. |
| **R3** | Harmonisation géographique. | `df['ville_livraison'].map(mapping_villes)` | Les villes "tng", "Tanja" deviennent "Tanger". |
| **R4** | Standardisation des statuts. | `df['statut'].replace(mapping_statuts)` | Uniformisation de "OK", "DONE" vers "livré". |
| **R5** | Invalidité des quantités négatives. | `df = df[df['quantite'].astype(float) > 0]` | Lignes rejetées (erreur de saisie). |
| **R6** | Suppression des commandes tests (prix=0). | `df = df[df['prix_unitaire'].astype(float) > 0]` | Lignes de test ignorées. |
| **R7** | Gestion des livreurs inconnus. | `df['id_livreur'].fillna('-1')` | 7% des lignes récupèrent l'ID livreur générique. |

## 2. Pipeline des Clients (`transform_clients`)

| Règle | Description Métier | Implémentation Code | Impact typique |
|---|---|---|---|
| **R1** | Déduplication sur l'adresse email. | `df.drop_duplicates(subset=['email_norm'], keep='last')` | Les clients créés 2 fois sont fusionnés. |
| **R2** | Harmonisation du sexe. | `df['sexe'].map(mapping_sexe)` | "1", "male", "homme" devient "m". |
| **R3** | Validation des âges. | `(today - df['date_naissance']).dt.days // 365` | Mises à NaT des âges <16 et >100. Création tranches d'âges. |
| **R4** | Validation Regex des emails. | Regex sur le pattern `^[a-zA-Z0-9._%+-]+@...` | Mise à `None` des emails corrompus. |
| **R5** | Segmentation Client RFM. | Fonction `calculer_segments_clients()` | Distribution Gold (>=15k), Silver (>=5k), Bronze (<5k) par année glissante. |

## 3. Autres Pipelines

- **Produit (`build_dim_produit`)** : Application du Slowly Changing Dimension (SCD Type 2). Les changements d'historisation sont gérés logiciellement via les champs `date_debut`, `date_fin`, `est_actif`.
- **Temps (`build_dim_temps`)** : Génération absolue des dates incluant un mapping exhaustif des jours fériés marocains et des fenêtres de Ramadan pour permettre l'étude spécifique (Question 5 du Dashboard).
