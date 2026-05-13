import pandas as pd
from datetime import date, timedelta
import logging

def build_dim_temps(date_debut: str, date_fin: str) -> pd.DataFrame:
    dates = pd.date_range(start=date_debut, end=date_fin, freq='D')
    feries_maroc = [
        '2022-01-01', '2022-01-11', '2022-05-01', '2022-07-30', '2022-08-14', '2022-11-06', '2022-11-18',
        '2023-01-01', '2023-01-11', '2023-05-01', '2023-07-30', '2023-08-14', '2023-11-06', '2023-11-18',
        '2024-01-01', '2024-01-11', '2024-05-01', '2024-07-30', '2024-08-14', '2024-11-06', '2024-11-18',
        '2025-01-01', '2025-01-11', '2025-05-01', '2025-07-30', '2025-08-14', '2025-11-06', '2025-11-18'
    ]
    ramadan_periodes = [
        ('2022-04-02', '2022-05-01'),
        ('2023-03-22', '2023-04-20'),
        ('2024-03-10', '2024-04-09'),
        ('2025-02-28', '2025-03-29')
    ]

    df = pd.DataFrame({
        'id_date': dates.strftime('%Y%m%d').astype(int),
        'date_complete': dates,
        'jour': dates.day,
        'mois': dates.month,
        'trimestre': dates.quarter,
        'annee': dates.year,
        'semaine': dates.isocalendar().week,
        'libelle_jour': dates.strftime('%A'),
        'libelle_mois': dates.strftime('%B'),
        'est_weekend': dates.dayofweek >= 5,
        'est_ferie_maroc': dates.strftime('%Y-%m-%d').isin(feries_maroc)
    })

    df['periode_ramadan'] = False
    for debut, fin in ramadan_periodes:
        masque = (df['date_complete'] >= pd.to_datetime(debut)) & (df['date_complete'] <= pd.to_datetime(fin))
        df.loc[masque, 'periode_ramadan'] = True

    return df.drop(columns=['date_complete'])

def calculer_segments_clients(df_commandes: pd.DataFrame) -> pd.DataFrame:
    try:
        date_max = df_commandes['date_commande'].max()
        if pd.isna(date_max): date_max = pd.Timestamp(date.today())
        date_limite = date_max - timedelta(days=365)

        df_recents = df_commandes[
            (df_commandes['date_commande'] >= date_limite) &
            (df_commandes['statut'] == 'livré')
        ].copy()

        df_recents['montant_ttc'] = df_recents['quantite'] * df_recents['prix_unitaire']
        ca_par_client = df_recents.groupby('id_client')['montant_ttc'].sum().reset_index()
        
        def segmenter(ca):
            if ca >= 15000: return 'Gold'
            elif ca >= 5000: return 'Silver'
            else: return 'Bronze'

        ca_par_client['segment_client'] = ca_par_client['montant_ttc'].apply(segmenter)
        return ca_par_client[['id_client', 'segment_client']]
    except Exception as e:
        logging.error(f"Erreur segment client {e}")
        return pd.DataFrame(columns=['id_client', 'segment_client'])

def build_dim_client(df_clients: pd.DataFrame, df_commandes: pd.DataFrame) -> pd.DataFrame:
    segments = calculer_segments_clients(df_commandes)
    df = df_clients.merge(segments, on='id_client', how='left')
    df['segment_client'] = df['segment_client'].fillna('Bronze')
    
    df['date_debut'] = date.today()
    df['date_fin'] = date(9999, 12, 31)
    df['est_actif'] = True
    
    df = df.rename(columns={'id_client': 'id_client_nk'})
    # Convertir tranche_age categorical en str
    df['tranche_age'] = df['tranche_age'].astype(str)
    
    # On ajoute la SK artificielle dans Pandas pour faire les jointures 
    df['id_client_sk'] = range(1, len(df) + 1)
    col_order = ['id_client_sk', 'id_client_nk', 'nom', 'prenom', 'tranche_age', 'sexe', 'ville', 'segment_client', 'canal_acquisition', 'date_debut', 'date_fin', 'est_actif']
    
    # Creation nom_complet
    df['nom_complet'] = df['nom'] + ' ' + df['prenom']
    
    return df[['id_client_sk', 'id_client_nk', 'nom_complet', 'tranche_age', 'sexe', 'ville', 'segment_client', 'canal_acquisition', 'date_debut', 'date_fin', 'est_actif']]

def build_dim_produit(df_produits: pd.DataFrame) -> pd.DataFrame:
    df = df_produits.copy()
    df['date_debut'] = date.today()
    df['date_fin'] = date(9999, 12, 31)
    df['est_actif'] = df['actif']
    
    df = df.rename(columns={'id_produit': 'id_produit_nk', 'nom': 'nom_produit', 'prix_catalogue': 'prix_standard'})
    df['id_produit_sk'] = range(1, len(df) + 1)
    
    return df[['id_produit_sk', 'id_produit_nk', 'nom_produit', 'categorie', 'sous_categorie', 'marque', 'fournisseur', 'prix_standard', 'origine_pays', 'date_debut', 'date_fin', 'est_actif']]

def build_dim_region(df_regions: pd.DataFrame) -> pd.DataFrame:
    df = df_regions.copy()
    df['id_region'] = range(1, len(df) + 1)
    df['pays'] = 'Maroc'
    df = df.rename(columns={'nom_ville_standard': 'ville'})
    return df[['id_region', 'ville', 'province', 'region_admin', 'zone_geo', 'pays']]

def build_dim_livreur(df_commandes: pd.DataFrame) -> pd.DataFrame:
    livreurs = df_commandes['id_livreur'].unique()
    df = pd.DataFrame({'id_livreur_nk': livreurs})
    df['id_livreur'] = range(1, len(df) + 1)
    df['nom_livreur'] = 'Livreur ' + df['id_livreur_nk']
    df['type_transport'] = 'Camionnette'
    df['zone_couverture'] = 'Nationale'
    
    # Cas livreur inconnu
    df.loc[df['id_livreur_nk'] == '-1', 'nom_livreur'] = 'Inconnu'
    
    return df[['id_livreur', 'id_livreur_nk', 'nom_livreur', 'type_transport', 'zone_couverture']]

def build_fait_ventes(df_commandes: pd.DataFrame, dim_temps: pd.DataFrame, 
                      dim_client: pd.DataFrame, dim_produit: pd.DataFrame, 
                      dim_region: pd.DataFrame, dim_livreur: pd.DataFrame) -> pd.DataFrame:
    
    faits = df_commandes.copy()
    
    # 1. Joindre Temps
    faits['id_date'] = faits['date_commande'].dt.strftime('%Y%m%d').astype(int)
    
    # 2. Joindre Produit
    faits = faits.merge(dim_produit[['id_produit_sk', 'id_produit_nk']], left_on='id_produit', right_on='id_produit_nk', how='inner')
    
    # 3. Joindre Client
    faits = faits.merge(dim_client[['id_client_sk', 'id_client_nk']], left_on='id_client', right_on='id_client_nk', how='inner')
    
    # 4. Joindre Region
    faits = faits.merge(dim_region[['id_region', 'ville']], left_on='ville_livraison', right_on='ville', how='inner')
    
    # 5. Joindre Livreur
    faits = faits.merge(dim_livreur[['id_livreur', 'id_livreur_nk']], left_on='id_livreur', right_on='id_livreur_nk', how='left')
    
    # Calculs metriques
    faits['montant_ht'] = (faits['quantite'] * faits['prix_unitaire']) / 1.2
    faits['montant_ttc'] = faits['quantite'] * faits['prix_unitaire']
    faits['cout_livraison'] = 20.0
    faits['remise_pct'] = 0.0
    
    faits = faits.rename(columns={
        'id_produit_sk': 'id_produit_fk',
        'id_client_sk': 'id_client_fk',
        'statut': 'statut_commande',
        'id_commande': 'id_vente_nk' # Just for tracking, we'll let SQL generate id_vente
    })
    
    # Mapping final pour la DB (subset des colonnes avant renommage)
    cols_pre_rename = [
        'id_date', 'id_produit_fk', 'id_client_fk', 'id_region', 'id_livreur_y',
        'quantite', 'montant_ht', 'montant_ttc', 'cout_livraison', 
        'delai_livraison_jours', 'remise_pct', 'statut_commande'
    ]
    faits = faits[cols_pre_rename]
    
    # Renommer id_livreur_y -> id_livreur, id_produit_fk -> id_produit, id_client_fk -> id_client, quantite -> quantite_vendue
    faits = faits.rename(columns={
        'id_livreur_y': 'id_livreur',
        'id_produit_fk': 'id_produit',
        'id_client_fk': 'id_client',
        'quantite': 'quantite_vendue'
    })
    
    return faits
