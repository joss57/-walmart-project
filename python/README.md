# Python ETL & API

This folder contains a small ETL script, query helpers, and a Flask API to serve the processed sales data to a frontend dashboard.

Requirements
- Python 3.10+ recommended
- Install dependencies (add Flask if missing):

```powershell
pip install -r ..\requirements.txt
pip install flask
```

Running the ETL

```powershell
python .\etl.py
```
This will write `walmart.db` to the project root.

Start the API

```powershell
python .\api.py
```

Endpoints
- http://127.0.0.1:5000/monthly  -> monthly aggregated sales
- http://127.0.0.1:5000/weekly_temp -> weekly sales + temperature rows
- http://127.0.0.1:5000/avg_temp -> average sales by temperature category
- http://127.0.0.1:5000/top_stores?limit=N -> top N stores by revenue
- http://127.0.0.1:5000/store_trend/<store_sk> -> monthly trend for a store
- http://127.0.0.1:5000/revenue_by_category -> revenue grouped by product category
- http://127.0.0.1:5000/best_products?limit=N -> top N products by quantity sold
- http://127.0.0.1:5000/trend_alerts -> months flagged by simple trend detector

Frontend
The existing `sales_dashboard.html` currently reads CSV files, but you can update it to fetch these endpoints instead (or run both for fallback).

Normalized schema & synthetic demo data
- Run `python .\schema.py` to create `dim_customer`, `dim_product`, and `fact_transaction` tables and populate them with synthetic/demo data derived from `fact_sales`.
- The synthetic schema enables analysis endpoints for products and categories.

Quick test flow
1. python .\etl.py   # build star schema and fact_sales
2. python .\schema.py  # build normalized demo schema (customers/products/transactions)
3. python .\api.py   # start the Flask API
4. open sales_dashboard.html in a browser (or serve it via a static server)

If you want me to make the synthetic data more realistic (product prices, multiple transactions per week, region-level aggregation), tell me which direction and I'll implement it.

Serving the dashboard via a simple static server
If you prefer to serve the dashboard instead of opening the file directly, run:

```powershell
# from project root
python -m http.server 8000
# then open http://localhost:8000/sales_dashboard.html
```

API endpoints (summary)
- GET /monthly -> [{month: 'YYYY-MM', total_sales: number}, ...]
- GET /weekly_temp -> [{Date, Weekly_Sales, Temperature}, ...]
- GET /avg_temp -> [{Temp_Category, Avg_Sales}, ...]
- GET /top_stores?limit=N -> [{store_sk, store_id, total_revenue}, ...]
- GET /store_trend/<store_sk> -> [{month, total_sales}, ...]
- GET /revenue_by_category -> [{category, total_revenue}, ...]
- GET /best_products?limit=N -> [{product_id, product_name, qty_sold, revenue}, ...]
- GET /trend_alerts -> [{month, total_revenue, rolling_mean, pct_change}, ...]

Refinement and real-data import
- `python\refine_schema.py` — assign product prices and rebuild itemized `fact_transaction` rows (1–3 items per weekly fact) to make product-level analysis more realistic.
- `python\validate.py` — quick validation script that prints table counts, top categories, and top products.
- `python\import_real_data.py` — optional: if you have real product/customer CSVs place them in `data/products.csv` and `data/customers.csv`. This script will import them into `dim_product` and `dim_customer` and then rebuild transactions.
