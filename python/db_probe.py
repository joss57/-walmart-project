import sqlite3
from pathlib import Path

paths = [Path(__file__).resolve().parent.parent / 'walmart.db', Path(__file__).resolve().parent / 'walmart.db']
for p in paths:
    print('\nChecking DB:', p)
    if not p.exists():
        print('  MISSING')
        continue
    conn = sqlite3.connect(p.as_posix())
    cur = conn.cursor()
    # list tables
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    print('  tables:', tables)
    for t in tables:
        try:
            cur.execute(f'SELECT COUNT(*) FROM {t}')
            print(f'   {t}:', cur.fetchone()[0])
        except Exception as e:
            print('   ', t, 'ERROR', e)
    conn.close()
