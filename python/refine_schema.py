"""
Refine the synthetic schema to add realistic product prices and rebuild transactions
so each original weekly fact may map to 1-3 item transactions. This keeps total
revenue balanced while making product-level analysis more realistic.

Run:
    python refine_schema.py
"""
from pathlib import Path
from sqlalchemy import create_engine, text
import random
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / 'walmart.db'
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", echo=False)

def add_product_prices(min_price=1.0, max_price=500.0):
    with engine.begin() as conn:
        # add column if not exists (SQLite allows ADD COLUMN)
        try:
            conn.execute(text('ALTER TABLE dim_product ADD COLUMN price FLOAT'))
        except Exception:
            # column may already exist
            pass
        # assign a random price per product
        rows = conn.execute(text('SELECT product_id FROM dim_product')).fetchall()
        updates = []
        for (pid,) in rows:
            price = round(random.uniform(min_price, max_price), 2)
            updates.append({'product_id': pid, 'price': price})
        for u in updates:
            conn.execute(text('UPDATE dim_product SET price = :price WHERE product_id = :product_id'), u)
    print(f'Assigned prices to {len(updates)} products')


def rebuild_transactions():
    # read fact_sales to get original weekly revenues and date/store keys
    df = pd.read_sql('SELECT * FROM fact_sales', engine)
    if df.empty:
        print('fact_sales empty — run ETL first')
        return

    # load product prices
    products = pd.read_sql('SELECT product_id, price FROM dim_product', engine)
    prod_ids = products['product_id'].tolist()
    prod_prices = dict(zip(products['product_id'], products['price']))

    tx_rows = []
    for _, r in df.iterrows():
        original_rev = float(r['revenue'])
        n_items = random.choice([1,1,2,2,3])  # bias to 1-2 items
        chosen = random.sample(prod_ids, n_items)
        qtys = [random.randint(1,5) for _ in chosen]
        weights = [prod_prices[p]*q for p,q in zip(chosen, qtys)]
        total_weight = sum(weights) or 1.0
        # allocate revenue proportionally so sums match original_rev
        for p,q,w in zip(chosen, qtys, weights):
            rev = original_rev * (w/total_weight)
            tx_rows.append({
                'date_sk': int(r['date_sk']),
                'store_sk': int(r['store_sk']),
                'customer_id': random.randint(1, max(1, int(pd.read_sql('SELECT COUNT(*) FROM dim_customer', engine).iloc[0,0]))),
                'product_id': int(p),
                'quantity': int(q),
                'revenue': float(rev)
            })

    # replace transactions table content
    with engine.begin() as conn:
        conn.execute(text('DELETE FROM fact_transaction'))
        # insert in chunks
        chunk = 500
        for i in range(0, len(tx_rows), chunk):
            conn.execute(text('INSERT INTO fact_transaction (date_sk, store_sk, customer_id, product_id, quantity, revenue) VALUES (:date_sk, :store_sk, :customer_id, :product_id, :quantity, :revenue)'), tx_rows[i:i+chunk])
    print(f'Rebuilt fact_transaction with {len(tx_rows)} rows (from {len(df)} weekly facts)')


if __name__ == '__main__':
    add_product_prices()
    rebuild_transactions()
