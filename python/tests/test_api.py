import json
from python.api import app


def test_kpi_summary_endpoint():
    client = app.test_client()
    resp = client.get('/kpi_summary')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'total_revenue' in data
    assert 'avg_weekly_revenue' in data


def test_monthly_endpoint():
    client = app.test_client()
    resp = client.get('/monthly')
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)


def test_health_endpoints():
    client = app.test_client()
    resp = client.get('/health')
    assert resp.status_code == 200
    assert resp.get_json().get('status') == 'ok'

    resp = client.get('/ready')
    assert resp.status_code in (200, 500)


def test_metrics_endpoint():
    client = app.test_client()
    resp = client.get('/metrics')
    # metrics text may be empty or contain counters, but endpoint should be reachable
    assert resp.status_code == 200
    assert resp.data is not None


def test_etl_status_endpoint(tmp_path, monkeypatch):
    # write a fake meta file next to the DB path used by the app
    from python import api
    db_meta = api.DB_PATH.with_suffix('.meta.json')
    payload = {'generated_at': '2025-10-05T00:00:00Z', 'fact_sales_rows': 123}
    db_meta.write_text(__import__('json').dumps(payload), encoding='utf8')
    client = app.test_client()
    resp = client.get('/etl_status')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data.get('fact_sales_rows') == 123
    # cleanup
    try:
        db_meta.unlink()
    except Exception:
        pass
