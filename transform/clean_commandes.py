import pandas as pd
import logging

def transform_commandes(df: pd.DataFrame, df_regions: pd.DataFrame) -> pd.DataFrame:
    """Nettoie les commandes."""
    initial = len(df)

    # R1 - Doublons
    df = df.drop_duplicates(subset=['id_commande'], keep='last').copy()
    logging.info(f"[TRANSFORM] R1 doublons : {initial - len(df)} lignes supprimées")

    # R2 - Dates
    df['date_commande'] = pd.to_datetime(df['date_commande'], format='mixed', dayfirst=True, errors='coerce')
    dates_invalides = df['date_commande'].isna().sum()
    df = df.dropna(subset=['date_commande']).copy()
    logging.info(f"[TRANSFORM] R2 dates : {dates_invalides} dates invalides supprimées")

    # R3 - Harmonisation villes
    mapping_villes = dict(zip(
        df_regions['nom_ville_standard'].str.lower(), 
        df_regions['nom_ville_standard']
    ))
    df['ville_livraison'] = df['ville_livraison'].str.strip().str.lower()
    # Simple mapping for common errors based on our data generation
    # 'tanger', 'tng', 'tnja' -> 'tanger'
    def corriger_ville(v):
        v = str(v).lower()
        if 'tng' in v or 'tnja' in v or 'tang' in v: return 'tanger'
        if 'casa' in v: return 'casablanca'
        if 'rbt' in v or 'rabat' in v: return 'rabat'
        if 'kech' in v or 'marra' in v: return 'marrakech'
        if 'fes' in v or 'fès' in v: return 'fes'
        if 'aga' in v: return 'agadir'
        return v
    
    df['ville_livraison'] = df['ville_livraison'].apply(corriger_ville)
    df['ville_livraison'] = df['ville_livraison'].map(mapping_villes).fillna('Non renseignée')

    # R4 - Statuts
    mapping_statuts = {
        'livré': 'livré', 'done': 'livré',
        'annulé': 'annulé', 'ko': 'annulé',
        'en_cours': 'en_cours', 'ok': 'en_cours',
        'retourné': 'retourné'
    }
    df['statut'] = df['statut'].str.lower().replace(mapping_statuts)
    invalides = ~df['statut'].isin(['livré', 'annulé', 'en_cours', 'retourné'])
    logging.warning(f"[TRANSFORM] R4 statuts : {invalides.sum()} valeurs non reconnues -> 'inconnu'")
    df.loc[invalides, 'statut'] = 'inconnu'

    # R5 - Quantités
    avant = len(df)
    df['quantite'] = pd.to_numeric(df['quantite'], errors='coerce')
    df = df[df['quantite'] > 0].copy()
    logging.info(f"[TRANSFORM] R5 quantités : {avant - len(df)} lignes supprimées (quantité <= 0)")

    # R6 - Prix nuls
    avant = len(df)
    df['prix_unitaire'] = pd.to_numeric(df['prix_unitaire'], errors='coerce')
    df = df[df['prix_unitaire'] > 0].copy()
    logging.info(f"[TRANSFORM] R6 prix : {avant - len(df)} commandes test supprimées")

    # R7 - Livreurs manquants
    nb_manquants = df['id_livreur'].isna().sum() + (df['id_livreur'] == '').sum()
    df['id_livreur'] = df['id_livreur'].replace('', '-1').fillna('-1')
    logging.info(f"[TRANSFORM] R7 livreurs : {nb_manquants} valeurs remplacées par -1")

    # Calcul Délai de livraison
    df['date_livraison'] = pd.to_datetime(df['date_livraison'], format='mixed', errors='coerce')
    df['delai_livraison_jours'] = (df['date_livraison'] - df['date_commande']).dt.days

    logging.info(f"[TRANSFORM] Commandes : {initial} -> {len(df)} lignes valides.")
    return df
