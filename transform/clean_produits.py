import pandas as pd
import logging

def transform_produits(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie et standardise les données produits."""
    
    # R1 - Casse cohérente pour catégories
    df['categorie'] = df['categorie'].str.title()
    df['sous_categorie'] = df['sous_categorie'].str.title()
    
    # R2 - Prix catalogue nuls
    # S'il est nul, on mettra 0 ou on regardera dans les ventes
    df['prix_catalogue'] = pd.to_numeric(df['prix_catalogue'], errors='coerce').fillna(0.0)
    
    return df
