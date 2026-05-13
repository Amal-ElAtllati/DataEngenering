import logging
import os
from datetime import datetime
import pandas as pd
import sqlalchemy
from config.settings import DB_URI, DATA_DIR
from extract.extractor import extract_commandes, extract_produits, extract_clients, extract_regions
from transform.clean_commandes import transform_commandes
from transform.clean_clients import transform_clients
from transform.clean_produits import transform_produits
from transform.build_dimensions import build_dim_temps, build_dim_client, build_dim_produit, build_dim_region, build_dim_livreur, build_fait_ventes
from load.loader import charger_dimension, charger_faits

# Configuration du logging
if not os.path.exists('logs'):
    os.makedirs('logs')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/etl_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def run_pipeline():
    start = datetime.now()
    logging.info("=" * 60)
    logging.info("DÉMARRAGE PIPELINE ETL MEXORA")
    logging.info("=" * 60)

    try:
        # 1. EXTRACT
        logging.info("--- PHASE EXTRACT ---")
        df_commandes_raw = extract_commandes(os.path.join(DATA_DIR, 'commandes_mexora.csv'))
        df_produits_raw  = extract_produits(os.path.join(DATA_DIR, 'produits_mexora.json'))
        df_clients_raw   = extract_clients(os.path.join(DATA_DIR, 'clients_mexora.csv'))
        df_regions       = extract_regions(os.path.join(DATA_DIR, 'regions_maroc.csv'))

        # 2. TRANSFORM
        logging.info("--- PHASE TRANSFORM ---")
        df_commandes = transform_commandes(df_commandes_raw, df_regions)
        df_clients   = transform_clients(df_clients_raw)
        df_produits  = transform_produits(df_produits_raw)

        # Construction des dimensions
        dim_temps    = build_dim_temps('2022-01-01', '2026-12-31')
        dim_client   = build_dim_client(df_clients, df_commandes)
        dim_produit  = build_dim_produit(df_produits)
        dim_region   = build_dim_region(df_regions)
        dim_livreur  = build_dim_livreur(df_commandes)
        fait_ventes  = build_fait_ventes(df_commandes, dim_temps, dim_client, dim_produit, dim_region, dim_livreur)

        # 3. LOAD
        logging.info("--- PHASE LOAD ---")
        engine = sqlalchemy.create_engine(DB_URI)
        
        from sqlalchemy import text
        # Test connexion et nettoyage
        with engine.connect() as conn:
            logging.info("Connexion à la base de données PostgreSQL réussie.")
            logging.info("Nettoyage des anciennes données (TRUNCATE) pour préserver la structure...")
            conn.execute(text("TRUNCATE TABLE dwh_mexora.dim_temps, dwh_mexora.dim_client, dwh_mexora.dim_produit, dwh_mexora.dim_region, dwh_mexora.dim_livreur, dwh_mexora.fait_ventes CASCADE;"))
            conn.commit()

        charger_dimension(dim_temps,   'dim_temps',   engine)
        charger_dimension(dim_client,  'dim_client',  engine)
        charger_dimension(dim_produit, 'dim_produit', engine)
        charger_dimension(dim_region,  'dim_region',  engine)
        charger_dimension(dim_livreur, 'dim_livreur', engine)
        charger_faits(fait_ventes, engine)

        duree = (datetime.now() - start).seconds
        logging.info(f"PIPELINE TERMINÉ AVEC SUCCÈS EN {duree} SECONDES")

    except Exception as e:
        logging.error(f"ERREUR LORS DE L'EXÉCUTION DU PIPELINE : {e}", exc_info=True)
        print("Fin du script avec erreur.")

if __name__ == '__main__':
    run_pipeline()
