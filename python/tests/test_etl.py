import tempfile
import sqlite3
from python.etl import run_etl


def test_run_etl_creates_tables_and_rows(tmp_path):
    db_file = tmp_path / 'test_etl.db'
    # run ETL writing to this temp DB
    run_etl(db_path=str(db_file))

    # connect and check tables
    conn = sqlite3.connect(str(db_file))
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {r[0] for r in cur.fetchall()}
    assert 'dim_store' in tables
    assert 'dim_date' in tables
    assert 'fact_sales' in tables

    # check counts are non-zero
    cur.execute('SELECT COUNT(*) FROM fact_sales')
    facts_n = cur.fetchone()[0]
    assert facts_n > 0
    conn.close()
