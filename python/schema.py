"""
Create a normalized schema (customers, products, transactions) and populate
with synthetic/demo data derived from the existing star-schema in walmart.db.

This is designed for demo/analysis purposes only.
"""
from pathlib import Path
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy import insert
import pandas as pd
import random

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / 'walmart.db'
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", echo=False)
meta = MetaData()

# normalized tables
customers = Table('dim_customer', meta,
                  Column('customer_id', Integer, primary_key=True, autoincrement=True),
                  Column('name', String(100)),
                  Column('region', String(50))
                 )

products = Table('dim_product', meta,
                 Column('product_id', Integer, primary_key=True, autoincrement=True),
                 Column('product_name', String(200)),
                 Column('category', String(100))
                )

transactions = Table('fact_transaction', meta,
                     Column('transaction_id', Integer, primary_key=True, autoincrement=True),
                     Column('date_sk', Integer),
                     Column('store_sk', Integer),
                     Column('customer_id', Integer),
                     Column('product_id', Integer),
                     Column('quantity', Integer),
                     Column('revenue', Float)
                    )


def create_and_populate(sample_customers=50, sample_products=50):
    # create tables if not exist
    meta.create_all(engine)

    # load existing fact to sample realistic dates and stores
    df_fact = pd.read_sql_table('fact_sales', engine)
    if df_fact.empty:
        print('fact_sales empty — run ETL first')
        return

    # create synthetic customers
    regions = ['North', 'South', 'East', 'West', 'Central']
    from sqlalchemy import text
    # Use a transaction so inserts are committed to disk
    with engine.begin() as conn:
        existing = conn.execute(text('SELECT COUNT(*) FROM dim_customer')).scalar()
        if existing == 0:
            customer_rows = []
            for i in range(sample_customers):
                customer_rows.append({'name': f'Customer_{i+1}', 'region': random.choice(regions)})
            conn.execute(insert(customers), customer_rows)
            print(f'Inserted {len(customer_rows)} customers')
        else:
            print('customers already exist, skipping')

        # create synthetic products
        existing_p = conn.execute(text('SELECT COUNT(*) FROM dim_product')).scalar()
        categories = ['Grocery', 'Electronics', 'Clothing', 'Home', 'Toys']
        if existing_p == 0:
            product_rows = []
            for i in range(sample_products):
                product_rows.append({'product_name': f'Product_{i+1}', 'category': random.choice(categories)})
            conn.execute(insert(products), product_rows)
            print(f'Inserted {len(product_rows)} products')
        else:
            print('products already exist, skipping')

        # populate transactions by mapping each fact_sales row to a random customer/product
        existing_t = conn.execute(text('SELECT COUNT(*) FROM fact_transaction')).scalar()
        if existing_t == 0:
            cust_ids = [r[0] for r in conn.execute(text('SELECT customer_id FROM dim_customer')).fetchall()]
            prod_ids = [r[0] for r in conn.execute(text('SELECT product_id FROM dim_product')).fetchall()]
            tx_rows = []
            for _, r in df_fact.iterrows():
                tx_rows.append({
                    'date_sk': int(r['date_sk']),
                    'store_sk': int(r['store_sk']),
                    'customer_id': random.choice(cust_ids),
                    'product_id': random.choice(prod_ids),
                    'quantity': random.randint(1,5),
                    'revenue': float(r['revenue'])
                })
            # insert in chunks to avoid huge single transaction
            chunk = 500
            for i in range(0, len(tx_rows), chunk):
                conn.execute(insert(transactions), tx_rows[i:i+chunk])
            print(f'Inserted {len(tx_rows)} transactions')
        else:
            print('transactions already exist, skipping')


if __name__ == '__main__':
    create_and_populate()
