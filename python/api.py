"""Simple Flask API to serve processed Walmart sales data to the frontend.
Endpoints:
 - /monthly -> monthly totals
 - /weekly_temp -> weekly sales with temperature
 - /avg_temp -> average sales by temperature category
Run: FLASK_APP=api.py flask run (or python api.py)
"""
from pathlib import Path
from flask import Flask, jsonify, request
from .queries import (
    get_monthly_sales,
    get_weekly_sales_vs_temp,
    get_avg_sales_by_temp_category,
    get_top_stores,
    get_store_trend,
)
from .analysis import revenue_by_category, best_selling_products, detect_trends
from .queries import get_revenue_by_region, get_revenue_timeseries
from sqlalchemy import create_engine, text
from prometheus_client import generate_latest, Counter

# prometheus metrics
REQUEST_COUNTER = Counter('walmart_api_requests_total', 'Total API requests')

# engine pointing to project DB
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR.parent / 'walmart.db'
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", echo=False)

app = Flask(__name__)


@app.route('/etl_status')
def etl_status():
    # read metadata file written by ETL next to DB
    try:
        meta_file = DB_PATH.with_suffix('.meta.json')
        if meta_file.exists():
            import json
            return json.loads(meta_file.read_text(encoding='utf8'))
        else:
            return jsonify({'status': 'no-meta'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.after_request
def add_cors(resp):
    # simple CORS for local dev only
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return resp


@app.route('/monthly')
def monthly():
    REQUEST_COUNTER.inc()
    df = get_monthly_sales()
    return jsonify(df.to_dict(orient='records'))


@app.route('/weekly_temp')
def weekly_temp():
    df = get_weekly_sales_vs_temp(limit=2000)
    return jsonify(df.to_dict(orient='records'))


@app.route('/avg_temp')
def avg_temp():
    df = get_avg_sales_by_temp_category()
    return jsonify(df.to_dict(orient='records'))


@app.route('/top_stores')
def top_stores():
    limit = int(request.args.get('limit', 10))
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    category = request.args.get('category')
    df = get_top_stores(limit=limit, start_date=start_date, end_date=end_date, category=category)
    return jsonify(df.to_dict(orient='records'))


@app.route('/store_trend/<int:store_sk>')
def store_trend(store_sk):
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    category = request.args.get('category')
    df = get_store_trend(store_sk, start_date=start_date, end_date=end_date, category=category)
    return jsonify(df.to_dict(orient='records'))


@app.route('/revenue_by_category')
def revenue_category():
    # optionally limit by date range
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    # reuse analysis function which could be extended later to accept filters
    df = revenue_by_category()
    return jsonify(df.to_dict(orient='records'))


@app.route('/kpi_summary')
def kpi_summary():
    # simple KPIs: total revenue, avg weekly revenue, total transactions
    with engine.connect() as conn:
        total = conn.execute(text('SELECT SUM(revenue) FROM fact_transaction')).scalar() or 0
        weeks = conn.execute(text('SELECT COUNT(DISTINCT date_sk) FROM fact_transaction')).scalar() or 1
        total_tx = conn.execute(text('SELECT COUNT(*) FROM fact_transaction')).scalar() or 0
    return jsonify({'total_revenue': total, 'avg_weekly_revenue': total/weeks if weeks else 0, 'total_transactions': total_tx})


@app.route('/metrics')
def metrics():
    # expose basic prometheus metrics
    return generate_latest(), 200, {'Content-Type': 'text/plain; version=0.0.4; charset=utf-8'}


@app.route('/health')
def health():
    # basic liveness probe
    return jsonify({'status': 'ok'})


@app.route('/ready')
def ready():
    # readiness probe: check DB connectivity and essential table
    try:
        with engine.connect() as conn:
            # quick, safe read
            r = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('fact_transaction','fact_sales') LIMIT 1"))
            found = r.fetchone() is not None
        return jsonify({'ready': True, 'db_ok': found})
    except Exception as e:
        return jsonify({'ready': False, 'error': str(e)}), 500


@app.route('/revenue_by_region')
def revenue_region():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    df = get_revenue_by_region(start_date=start_date, end_date=end_date)
    return jsonify(df.to_dict(orient='records'))


@app.route('/revenue_timeseries')
def revenue_timeseries():
    group_by = request.args.get('group_by', 'category')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    limit = int(request.args.get('limit', 24))
    df = get_revenue_timeseries(group_by=group_by, start_date=start_date, end_date=end_date, limit=limit)
    return jsonify(df.to_dict(orient='records'))


@app.route('/best_products')
def best_products():
    limit = int(request.args.get('limit', 10))
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    # analysis.best_selling_products currently ignores date filters; could be extended
    df = best_selling_products(limit=limit)
    return jsonify(df.to_dict(orient='records'))


@app.route('/trend_alerts')
def trend_alerts():
    alerts = detect_trends()
    return jsonify(alerts)


if __name__ == '__main__':
    # simple runner for development
    app.run(host='127.0.0.1', port=5000, debug=True)
