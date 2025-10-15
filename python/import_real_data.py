"""
Import real product/customer CSVs into the normalized schema.
Expected files (optional):
 - data/products.csv  (columns: product_id (optional), product_name, category, price (optional))
 - data/customers.csv (columns: customer_id (optional), name, region)

If files are present, this script will replace the synthetic `dim_product` and `dim_customer`
rows and then call refine_schema.rebuild_transactions() to reconstruct itemized transactions.

Run:
    python import_real_data.py
"""
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, insert, text

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / 'data'
DB_PATH = BASE_DIR.parent / 'walmart.db'
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", echo=False)
meta = MetaData()

products_table = Table('dim_product', meta, autoload_with=engine)
customers_table = Table('dim_customer', meta, autoload_with=engine)


def import_products(path):
    df = pd.read_csv(path)
    # Normalize columns
    cols = {c.lower(): c for c in df.columns}
    name_col = next((c for c in df.columns if c.lower() in ('product_name','name','product')), None)
    cat_col = next((c for c in df.columns if c.lower() in ('category','cat')), None)
    price_col = next((c for c in df.columns if c.lower() in ('price','cost')), None)
    pid_col = next((c for c in df.columns if c.lower() in ('product_id','id','pid')), None)
    if not name_col or not cat_col:
        raise SystemExit('products.csv must contain product_name and category columns')
    rows = []
    for _, r in df.iterrows():
        row = {
            'product_name': r[name_col],
            'category': r[cat_col],
            'price': float(r[price_col]) if price_col and not pd.isna(r[price_col]) else None
        }
        if pid_col and not pd.isna(r[pid_col]):
            row['product_id'] = int(r[pid_col])
        rows.append(row)
    with engine.begin() as conn:
        conn.execute(text('DELETE FROM dim_product'))
        if rows:
            conn.execute(products_table.insert(), rows)
    print(f'Imported {len(rows)} products from {path.name}')


def import_customers(path):
    df = pd.read_csv(path)
    name_col = next((c for c in df.columns if c.lower() in ('name','customer_name','customer')), None)
    region_col = next((c for c in df.columns if c.lower() in ('region','state','area')), None)
    cid_col = next((c for c in df.columns if c.lower() in ('customer_id','id','cid')), None)
    if not name_col:
        raise SystemExit('customers.csv must contain name column')
    rows = []
    for _, r in df.iterrows():
        row = {
            'name': r[name_col],
            'region': r[region_col] if region_col and not pd.isna(r[region_col]) else None
        }
        if cid_col and not pd.isna(r[cid_col]):
            row['customer_id'] = int(r[cid_col])
        rows.append(row)
    with engine.begin() as conn:
        conn.execute(text('DELETE FROM dim_customer'))
        if rows:
            conn.execute(customers_table.insert(), rows)
    print(f'Imported {len(rows)} customers from {path.name}')


if __name__ == '__main__':
    prod_path = DATA_DIR / 'products.csv'
    cust_path = DATA_DIR / 'customers.csv'
    changed = False
    if prod_path.exists():
        try:
            import_products(prod_path)
            changed = True
        except Exception as e:
            print('Failed to import products:', e)
    else:
        print('No data/products.csv found — skipping product import')

    if cust_path.exists():
        try:
            import_customers(cust_path)
            changed = True
        except Exception as e:
            print('Failed to import customers:', e)
    else:
        print('No data/customers.csv found — skipping customer import')

    if changed:
        # call rebuild to re-allocate transactions
        try:
            import refine_schema
            refine_schema.rebuild_transactions()
            print('Rebuilt transactions after importing real data')
        except Exception as e:
            print('Failed to rebuild transactions:', e)
    else:
        print('No imports performed; nothing else to do')
