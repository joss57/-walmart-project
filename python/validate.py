"""
Validation script: prints table counts, sample category revenue, and top products.
"""
from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / 'walmart.db'
conn = sqlite3.connect(DB_PATH.as_posix())
cur = conn.cursor()

tables = [
    'dim_store','dim_date','fact_sales','dim_customer','dim_product','fact_transaction'
]
for t in tables:
    try:
        cur.execute(f'SELECT COUNT(*) FROM {t}')
        print(f'{t}:', cur.fetchone()[0])
    except Exception as e:
        print(f'{t}: ERROR', e)

print('\nSample categories (top 5):')
df = pd.read_sql('SELECT category, SUM(revenue) as total_revenue FROM fact_transaction t JOIN dim_product p ON t.product_id = p.product_id GROUP BY category ORDER BY total_revenue DESC LIMIT 5', conn)
print(df)

print('\nTop products (by qty):')
df2 = pd.read_sql('SELECT p.product_id, p.product_name, SUM(t.quantity) as qty_sold, SUM(t.revenue) as revenue FROM fact_transaction t JOIN dim_product p ON t.product_id = p.product_id GROUP BY p.product_id ORDER BY qty_sold DESC LIMIT 5', conn)
print(df2)

conn.close()
