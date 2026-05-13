import pandas as pd
import json
import logging

def extract_commandes(filepath: str) -> pd.DataFrame:
    """Extrait les commandes depuis le CSV source."""
    try:
        df = pd.read_csv(filepath, encoding='utf-8', dtype=str)
        logging.info(f"[EXTRACT] Commandes : {len(df)} lignes extraites depuis {filepath}")
        return df
    except Exception as e:
        logging.error(f"[EXTRACT] Erreur lecture commandes : {e}")
        raise

def extract_produits(filepath: str) -> pd.DataFrame:
    """Extrait les produits depuis le JSON source."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        df = pd.DataFrame(data['produits'])
        logging.info(f"[EXTRACT] Produits : {len(df)} lignes extraites depuis {filepath}")
        return df
    except Exception as e:
        logging.error(f"[EXTRACT] Erreur lecture produits : {e}")
        raise

def extract_clients(filepath: str) -> pd.DataFrame:
    """Extrait les clients depuis le CSV source."""
    try:
        df = pd.read_csv(filepath, encoding='utf-8', dtype=str)
        logging.info(f"[EXTRACT] Clients : {len(df)} lignes extraites depuis {filepath}")
        return df
    except Exception as e:
        logging.error(f"[EXTRACT] Erreur lecture clients : {e}")
        raise

def extract_regions(filepath: str) -> pd.DataFrame:
    """Extrait le référentiel des régions depuis le CSV source."""
    try:
        df = pd.read_csv(filepath, encoding='utf-8', dtype=str)
        logging.info(f"[EXTRACT] Régions : {len(df)} lignes extraites depuis {filepath}")
        return df
    except Exception as e:
        logging.error(f"[EXTRACT] Erreur lecture régions : {e}")
        raise
