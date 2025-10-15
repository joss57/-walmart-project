"""
Small query helpers to fetch data from the generated SQLite DB.
These are intentionally lightweight and use SQLAlchemy Core for safety.
"""
from pathlib import Path
from sqlalchemy import create_engine, text
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / 'walmart.db'
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", echo=False)


def get_monthly_sales(limit=None):
    """Return a DataFrame with month (YYYY-MM) and total sales aggregated."""
    sql = text("""
    SELECT strftime('%Y-%m', d.Date) AS month,
        SUM(f.revenue) AS total_sales
    FROM fact_sales f
    JOIN dim_date d ON f.date_sk = d.date_sk
    GROUP BY month
    ORDER BY month
    """)
    df = pd.read_sql(sql, engine)
    if limit:
        df = df.tail(limit)
    return df


def get_weekly_sales_vs_temp(limit=1000):
    """Return raw weekly sales and temperature rows for scatter plotting."""
    sql = text("""
    SELECT d.Date, f.revenue as Weekly_Sales, f.Temperature
    FROM fact_sales f
    JOIN dim_date d ON f.date_sk = d.date_sk
    ORDER BY d.Date
    LIMIT :limit
    """)
    return pd.read_sql(sql, engine, params={"limit": limit})


def get_top_stores(limit=10, start_date=None, end_date=None, category=None):
    """Return top N stores by total revenue. Optional filters: start_date, end_date (YYYY-MM-DD), category."""
    where_clauses = []
    params = {"limit": limit}
    if start_date:
        where_clauses.append("d.Date >= :start_date")
        params['start_date'] = start_date
    if end_date:
        where_clauses.append("d.Date <= :end_date")
        params['end_date'] = end_date
    if category:
        where_clauses.append("p.category = :category")
        params['category'] = category

    where_sql = ('WHERE ' + ' AND '.join(where_clauses)) if where_clauses else ''

    sql = text(f"""
    SELECT f.store_sk, s.Store as store_id, SUM(f.revenue) as total_revenue
    FROM fact_transaction f
    JOIN dim_store s ON f.store_sk = s.store_sk
    JOIN dim_product p ON f.product_id = p.product_id
    JOIN dim_date d ON f.date_sk = d.date_sk
    {where_sql}
    GROUP BY f.store_sk
    ORDER BY total_revenue DESC
    LIMIT :limit
    """)
    return pd.read_sql(sql, engine, params=params)


def get_store_trend(store_sk, limit=None, start_date=None, end_date=None, category=None):
    """Return time series for a store (month, total_sales). Optional filters: date range and category."""
    where_clauses = ["f.store_sk = :store_sk"]
    params = {"store_sk": int(store_sk)}
    if start_date:
        where_clauses.append("d.Date >= :start_date")
        params['start_date'] = start_date
    if end_date:
        where_clauses.append("d.Date <= :end_date")
        params['end_date'] = end_date
    if category:
        where_clauses.append("p.category = :category")
        params['category'] = category

    where_sql = ' AND '.join(where_clauses)

    sql = text(f"""
    SELECT strftime('%Y-%m', d.Date) AS month, SUM(f.revenue) AS total_sales
    FROM fact_transaction f
    JOIN dim_date d ON f.date_sk = d.date_sk
    JOIN dim_product p ON f.product_id = p.product_id
    WHERE {where_sql}
    GROUP BY month
    ORDER BY month
    """)
    df = pd.read_sql(sql, engine, params=params)
    if limit:
        df = df.tail(limit)
    return df


def get_avg_sales_by_temp_category():
    """Return average sales by pre-binned temperature categories.
    This is a simple helper that creates categories in SQL.
    """
    sql = text("""
    SELECT
      CASE
        WHEN Temperature < 30 THEN 'Very Cold'
        WHEN Temperature >=30 AND Temperature < 50 THEN 'Cold'
        WHEN Temperature >=50 AND Temperature < 70 THEN 'Moderate'
        WHEN Temperature >=70 AND Temperature < 85 THEN 'Warm'
        ELSE 'Hot'
      END AS Temp_Category,
      AVG(revenue) AS Avg_Sales
    FROM fact_sales
    GROUP BY Temp_Category
    ORDER BY Avg_Sales DESC
    """)
    return pd.read_sql(sql, engine)


def get_revenue_by_region(start_date=None, end_date=None):
    """Aggregate revenue by customer region."""
    where_clauses = []
    params = {}
    if start_date:
        where_clauses.append("d.Date >= :start_date")
        params['start_date'] = start_date
    if end_date:
        where_clauses.append("d.Date <= :end_date")
        params['end_date'] = end_date
    where_sql = ('WHERE ' + ' AND '.join(where_clauses)) if where_clauses else ''

    sql = text(f"""
    SELECT c.region as region, SUM(t.revenue) as total_revenue
    FROM fact_transaction t
    JOIN dim_customer c ON t.customer_id = c.customer_id
    JOIN dim_date d ON t.date_sk = d.date_sk
    {where_sql}
    GROUP BY c.region
    ORDER BY total_revenue DESC
    """)
    return pd.read_sql(sql, engine, params=params)


def get_revenue_timeseries(group_by='category', start_date=None, end_date=None, limit=None):
    """Return monthly timeseries grouped by category or region.
    group_by: 'category' or 'region'
    """
    if group_by == 'category':
        dim = 'dim_product p'
        group_col = 'p.category'
        join = 'JOIN dim_product p ON t.product_id = p.product_id'
    else:
        dim = 'dim_customer c'
        group_col = 'c.region'
        join = 'JOIN dim_customer c ON t.customer_id = c.customer_id'

    where_clauses = []
    params = {}
    if start_date:
        where_clauses.append('d.Date >= :start_date')
        params['start_date'] = start_date
    if end_date:
        where_clauses.append('d.Date <= :end_date')
        params['end_date'] = end_date
    where_sql = ('WHERE ' + ' AND '.join(where_clauses)) if where_clauses else ''

    sql = text(f"""
    SELECT strftime('%Y-%m', d.Date) as month, {group_col} as group_name, SUM(t.revenue) as total_revenue
    FROM fact_transaction t
    {join}
    JOIN dim_date d ON t.date_sk = d.date_sk
    {where_sql}
    GROUP BY month, group_name
    ORDER BY month
    """)
    df = pd.read_sql(sql, engine, params=params)
    if limit:
        # keep only latest `limit` months
        months = sorted(df['month'].unique())[-limit:]
        df = df[df['month'].isin(months)]
    return df


if __name__ == '__main__':
    # quick smoke test
    print('monthly rows:', len(get_monthly_sales()))
    print('weekly sample rows:', len(get_weekly_sales_vs_temp(10)))
    print('temp categories:', get_avg_sales_by_temp_category().to_dict(orient='records'))
