"""
Analysis helpers: revenue by category, top products, simple trend detection.
"""
from pathlib import Path
from sqlalchemy import create_engine, text
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / 'walmart.db'
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", echo=False)


def revenue_by_category():
    sql = text("""
    SELECT p.category, SUM(t.revenue) AS total_revenue
    FROM fact_transaction t
    JOIN dim_product p ON t.product_id = p.product_id
    GROUP BY p.category
    ORDER BY total_revenue DESC
    """)
    return pd.read_sql(sql, engine)


def best_selling_products(limit=10):
    sql = text("""
    SELECT p.product_id, p.product_name, SUM(t.quantity) AS qty_sold, SUM(t.revenue) AS revenue
    FROM fact_transaction t
    JOIN dim_product p ON t.product_id = p.product_id
    GROUP BY p.product_id
    ORDER BY qty_sold DESC
    LIMIT :limit
    """)
    return pd.read_sql(sql, engine, params={"limit": limit})


def detect_trends(window=3):
    """Very simple trend detector: computes rolling mean of monthly revenue and flags large changes."""
    sql = text("""
    SELECT strftime('%Y-%m', d.Date) as month, SUM(t.revenue) as total_revenue
    FROM fact_transaction t
    JOIN dim_date d ON t.date_sk = d.date_sk
    GROUP BY month
    ORDER BY month
    """)
    df = pd.read_sql(sql, engine)
    if df.empty:
        return []
    df['rolling_mean'] = df['total_revenue'].rolling(window=window, min_periods=1).mean()
    df['pct_change'] = df['rolling_mean'].pct_change().fillna(0)
    # flag months where change > 20%
    alerts = df[df['pct_change'].abs() > 0.2]
    return alerts.to_dict(orient='records')


if __name__ == '__main__':
    print(revenue_by_category())
    print(best_selling_products(5))
    print(detect_trends())
