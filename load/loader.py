import sqlalchemy
from sqlalchemy.dialects.postgresql import insert
import pandas as pd
import logging

def charger_dimension(df: pd.DataFrame, table_name: str, engine, if_exists='append'):
    """
    Charge une table de dimension dans PostgreSQL.
    """
    try:
        df.to_sql(
            name=table_name,
            con=engine,
            schema='dwh_mexora',
            if_exists=if_exists,
            index=False,
            method='multi',
            chunksize=1000
        )
        logging.info(f"[LOAD] {table_name} : {len(df)} lignes chargées")
    except Exception as e:
        logging.error(f"[LOAD] Erreur dimension {table_name} : {e}")
        raise

def charger_faits(df: pd.DataFrame, engine):
    """
    Charge la table de faits.
    """
    try:
        df.to_sql(
            name='fait_ventes',
            con=engine,
            schema='dwh_mexora',
            if_exists='append',
            index=False,
            method='multi',
            chunksize=5000
        )
        logging.info(f"[LOAD] fait_ventes : {len(df)} lignes chargées")
    except Exception as e:
        logging.error(f"[LOAD] Erreur fait_ventes : {e}")
        raise
