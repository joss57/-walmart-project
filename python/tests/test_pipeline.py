import subprocess
import sys
import importlib

# Quick smoke test: import modules and run a couple of quick queries
def test_imports():
    import python.etl as etl
    import python.schema as schema
    import python.refine_schema as refine
    import python.analysis as analysis
    import python.queries as queries
    import python.api as api

    # run small analysis functions (non-empty)
    cat = analysis.revenue_by_category()
    assert cat is not None

    top = queries.get_top_stores(limit=1)
    assert top is not None

    # store trend should return a dataframe (may be empty but callable)
    # pick an existing store_sk  from top if available
    if not top.empty:
        sk = int(top.iloc[0]['store_sk'])
        trend = queries.get_store_trend(sk)
        assert trend is not None
