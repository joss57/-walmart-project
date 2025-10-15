import sqlite3
from pprint import pprint

conn = sqlite3.connect('../walmart.db')
cur = conn.cursor()
for t in ['dim_customer','dim_product','fact_transaction','fact_sales','dim_store','dim_date']:
    try:
        cur.execute(f'SELECT COUNT(*) FROM {t}')
        print(t, cur.fetchone()[0])
    except Exception as e:
        print(t, 'ERROR', e)

print('\nSample product rows:')
for row in cur.execute('SELECT * FROM dim_product LIMIT 5'):
    pprint(row)

print('\nSample transaction rows:')
for row in cur.execute('SELECT * FROM fact_transaction LIMIT 5'):
    pprint(row)

conn.close()
