# Mexora Analytics - Pipeline ETL & Data Warehouse

Ce projet implémente un pipeline ETL complet et un Data Warehouse en étoile pour l'entreprise e-commerce Mexora, répondant aux exigences du miniprojet 1.

## Structure du projet

- `config/` : Fichiers de configuration de la base de données
- `extract/` : Scripts d'extraction des données sources
- `transform/` : Scripts de nettoyage et de création des dimensions
- `load/` : Scripts de chargement dans PostgreSQL
- `logs/` : Fichiers de logs générés par l'ETL
- `main.py` : Entrée principale orchestrant le pipeline

## Prérequis

- Python 3.11+
- PostgreSQL 15+
- Bibliothèque Python (voir `requirements.txt`)

## Installation & Configuration

1. Installez les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
2. Configuration de la base de données :
   - Créez une base de données PostgreSQL nommée `mexora_dwh`.
   - Exécutez le script SQL `create_dwh.sql` situé à la racine pour générer les schémas, tables, index et vues matérialisées.
   - Modifiez le fichier `config/settings.py` si vos identifiants PostgreSQL diffèrent (par défaut `postgres` / `123@hanan`).

## Exécution du pipeline ETL

Placez-vous à la racine du projet et exécutez le script principal :
```bash
python main.py
```
Le pipeline se charge d'extraire les données des dossiers sources, de les nettoyer, de structurer le modèle en étoile et de l'insérer proprement dans PostgreSQL. Vérifiez les logs en cas de besoin.

## Intégrité

Après l'exécution, vous pouvez vérifier la cohérence des données dans PostgreSQL en exécutant le script de test : `check_integrity.sql`.
