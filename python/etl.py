import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text
import argparse
import json
from datetime import datetime
import logging

from .star_schema import dim_store, dim_date, fact_sales, meta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Default locations relative to this file so the script works from any CWD
BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = BASE_DIR.parent / 'data' / 'Walmart_Sales.csv'
DEFAULT_DB_PATH = BASE_DIR.parent / 'walmart.db'

def extract(data_path: Path) -> pd.DataFrame:
    """Extract data from the source CSV file."""
    logging.info(f"Extracting data from {data_path}")
    return pd.read_csv(data_path.as_posix())

def transform(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Transform the raw data into dimension and fact tables."""
    logging.info("Transforming data")
    # 1. basic cleaning
    for fmt in ('%d-%m-%Y', '%d/%m/%Y', '%Y-%m-%d'):
        try:
            df['Date'] = pd.to_datetime(df['Date'], format=fmt)
            break
        except (ValueError, TypeError):
            continue
    else:
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

    required = {'Store', 'Date', 'Weekly_Sales', 'Holiday_Flag', 'Temperature', 'Fuel_Price', 'CPI', 'Unemployment'}
    missing = required - set(df.columns)
    if missing:
        raise SystemExit(f"Missing required columns: {missing}")

    df.rename(columns={'Weekly_Sales': 'revenue'}, inplace=True)
    df = df.dropna(subset=['Date', 'Store'])
    df['Store'] = df['Store'].astype(int)

    # 2. build surrogate keys
    stores = df[['Store']].drop_duplicates().sort_values('Store').reset_index(drop=True)
    stores = stores.reset_index().rename(columns={'index': 'store_sk'})
    stores['store_sk'] = stores['store_sk'].astype(int)

    dates = df[['Date']].drop_duplicates().sort_values('Date').reset_index(drop=True)
    dates = dates.reset_index().rename(columns={'index': 'date_sk'})
    dates['date_sk'] = dates['date_sk'].astype(int)

    # 3. fact table
    fact = (df.merge(stores, on='Store')
            .merge(dates, on='Date')
            )[['store_sk', 'date_sk', 'revenue', 'Holiday_Flag',
               'Temperature', 'Fuel_Price', 'CPI', 'Unemployment']]

    fact['revenue'] = pd.to_numeric(fact['revenue'], errors='coerce').fillna(0.0)
    fact['Holiday_Flag'] = fact['Holiday_Flag'].astype(int)
    for col in ['Temperature', 'Fuel_Price', 'CPI', 'Unemployment']:
        fact[col] = pd.to_numeric(fact[col], errors='coerce')

    return stores, dates, fact

def load(stores: pd.DataFrame, dates: pd.DataFrame, fact: pd.DataFrame, db_path: Path):
    """Load the transformed data into the database."""
    logging.info(f"Loading data into {db_path}")
    engine = create_engine(f"sqlite:///{db_path.as_posix()}", echo=False)

    try:
        meta.create_all(engine, checkfirst=True)

        with engine.begin() as conn:
            # Load existing dimension data
            existing_stores = pd.read_sql(f'SELECT store_sk FROM {dim_store.name}', conn)
            existing_dates = pd.read_sql(f'SELECT date_sk FROM {dim_date.name}', conn)

            # Filter for new dimension data
            new_stores = stores[~stores['store_sk'].isin(existing_stores['store_sk'])]
            new_dates = dates[~dates['date_sk'].isin(existing_dates['date_sk'])]

            # Clear fact table to avoid duplication on re-runs
            conn.execute(text(f'DELETE FROM {fact_sales.name}'))

            new_stores.to_sql(dim_store.name, conn, if_exists='append', index=False)
            new_dates.to_sql(dim_date.name, conn, if_exists='append', index=False)
            fact.to_sql(fact_sales.name, conn, if_exists='append', index=False)

        with engine.connect() as conn:
            stores_n = conn.execute(text(f'SELECT COUNT(*) FROM {dim_store.name}')).scalar()
            dates_n = conn.execute(text(f'SELECT COUNT(*) FROM {dim_date.name}')).scalar()
            facts_n = conn.execute(text(f'SELECT COUNT(*) FROM {fact_sales.name}')).scalar()

        logging.info(f"SQL star-schema created inside {db_path.as_posix()}")
        logging.info(f"   dim_store rows: {stores_n}\n   dim_date rows: {dates_n}\n   fact_sales rows: {facts_n}")

        # write metadata file next to DB for status displays and CI
        meta_data = {
            'generated_at': datetime.utcnow().isoformat() + 'Z',
            'db_path': db_path.as_posix(),
            'dim_store_rows': int(stores_n or 0),
            'dim_date_rows': int(dates_n or 0),
            'fact_sales_rows': int(facts_n or 0)
        }
        meta_path = db_path.with_suffix('.meta.json')
        try:
            with open(meta_path, 'w', encoding='utf8') as f:
                json.dump(meta_data, f, indent=2)
        except Exception as e:
            logging.warning(f"Could not write metadata file: {e}")

    except SQLAlchemyError as e:
        raise SystemExit(f"DB error: {e}")

def run_etl(data_path: str = None, db_path: str = None):
    data_path = Path(data_path) if data_path else DEFAULT_DATA_PATH
    db_path = Path(db_path) if db_path else DEFAULT_DB_PATH

    df = extract(data_path)
    stores, dates, fact = transform(df)
    load(stores, dates, fact, db_path)

def _cli():
    parser = argparse.ArgumentParser(description='Run ETL for Walmart sales to sqlite')
    parser.add_argument('--data', help='Path to CSV data file', default=str(DEFAULT_DATA_PATH.as_posix()))
    parser.add_argument('--db', help='Path to sqlite DB file', default=str(DEFAULT_DB_PATH.as_posix()))
    args = parser.parse_args()
    run_etl(data_path=args.data, db_path=args.db)

if __name__ == '__main__':
    _cli()
