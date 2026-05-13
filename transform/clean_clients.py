import pandas as pd
import logging
import re
from datetime import date

def transform_clients(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie et standardise les données clients."""
    initial = len(df)
    
    # R1 - Déduplication
    df['email_norm'] = df['email'].str.lower().str.strip()
    df = df.sort_values('date_inscription').drop_duplicates(subset=['email_norm'], keep='last').copy()
    logging.info(f"[TRANSFORM] Clients R1 doublons : {initial - len(df)} supprimés")

    # R2 - Sexe
    mapping_sexe = {
        'm': 'm', '1': 'm', 'homme': 'm', 'male': 'm', 'h': 'm',
        'f': 'f', '0': 'f', 'femme': 'f', 'female': 'f'
    }
    df['sexe'] = df['sexe'].str.lower().str.strip().map(mapping_sexe).fillna('inconnu')

    # R3 - Dates de naissance
    df['date_naissance'] = pd.to_datetime(df['date_naissance'], errors='coerce')
    today = pd.Timestamp(date.today())
    df['age'] = (today - df['date_naissance']).dt.days // 365
    df.loc[(df['age'] < 16) | (df['age'] > 120), 'date_naissance'] = pd.NaT
    df['tranche_age'] = pd.cut(
        df['age'].fillna(-1),
        bins=[-2, 0, 18, 25, 35, 45, 55, 65, 200],
        labels=['Inconnu', '<18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+']
    )

    # R4 - Email validation
    pattern_email = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    invalides = ~df['email'].str.match(pattern_email, na=False)
    df.loc[invalides, 'email'] = None

    return df
