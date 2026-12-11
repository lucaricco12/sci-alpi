"""Record a real PostgreSQL notebook run and verify the saved evidence offline.

Only public project inputs/results are saved; no DSN, password or server address.
This documents execution, not course marks or a deployed database service.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd
from sqlalchemy import text

RECEIPT = "data/config/postgresql_verification_20261211.json"
RESULTS = "data/processed/postgresql_query_results.json"
NOTEBOOK = "notebooks/05.2_postgresql_database.ipynb"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_hash(path):
    book = json.loads(Path(path).read_text())
    cells = ["".join(c.get("source", [])) for c in book["cells"] if c["cell_type"] == "code"]
    return hashlib.sha256("\n\n".join(cells).encode()).hexdigest()


def write_verification(root, engine, load_log, queries):
    root = Path(root)
    if engine.dialect.name != "postgresql":
        raise ValueError("Live verification requires PostgreSQL; SQLite is not a substitute.")
    if load_log.empty or not load_log.lost.eq(0).all():
        raise ValueError("Loading did not preserve every source row.")
    with engine.connect() as connection:
        version = connection.execute(text("SELECT version()")).scalar_one()
        if not version.startswith("PostgreSQL "):
            raise ValueError("The connected server did not identify as PostgreSQL.")
        pg = pd.read_sql_query(text("SELECT resort_id, latitude, longitude, price_day_eur FROM resorts ORDER BY resort_id"), connection)
    features = pd.read_csv(root/"data/processed/resorts_features.csv").sort_values("resort_id")
    if list(pg.resort_id) != list(features.resort_id):
        raise ValueError("PostgreSQL resort IDs differ from the current CSV.")
    for column in ("latitude", "longitude", "price_day_eur"):
        if not np.allclose(pg[column], features[column], rtol=0, atol=1e-10):
            raise ValueError("PostgreSQL resort values differ from the current CSV.")
    counts = {str(row.table):int(row.rows_in_table) for row in load_log.itertuples(index=False)}
    with sqlite3.connect((root/"db/sci_alpi.db").as_uri()+"?mode=ro",uri=True) as connection:
        tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for name, count in counts.items():
            if name not in tables or int(connection.execute('SELECT COUNT(*) FROM "'+name.replace('"','""')+'"').fetchone()[0]) != count:
                raise ValueError("PostgreSQL/SQLite row counts differ: "+name)
    expected_queries = {"country_prices", "roster_join", "work_hours", "exchange_rate", "closures", "snow_periods", "pilot_crosswalk", "ranked_prices", "median_prices"}
    if set(queries) != expected_queries:
        raise ValueError("The complete nine-query notebook result set is required.")
    payload = {name:json.loads(frame.to_json(orient="records",date_format="iso")) for name,frame in queries.items()}
    result = root/RESULTS
    result.write_text(json.dumps(payload,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    sources = set(load_log.source)
    if any(Path(name).name != name or not name.endswith(".csv") for name in sources):
        raise ValueError("Unexpected CSV source name.")
    receipt = {"checked_at_utc":datetime.now(timezone.utc).isoformat(),
               "database_engine":"postgresql", "server_version":version,
               "execution_scope":"Disposable local PostgreSQL database; not a deployed service or an award of course points",
               "notebook":NOTEBOOK, "notebook_code_sha256":code_hash(root/NOTEBOOK),
               "checks_passed":True, "n_queries":len(queries), "table_counts":counts,
               "resort_values_match_current_csv":True, "table_counts_match_sqlite":True,
               "source_sha256":{name:digest(root/"data/processed"/name) for name in sorted(sources)},
               "sqlite_sha256":digest(root/"db/sci_alpi.db"), "results_sha256":digest(result)}
    (root/RECEIPT).write_text(json.dumps(receipt,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    return receipt


def saved_review(root):
    root = Path(root)
    if not (root/RECEIPT).exists():
        return None
    receipt = json.loads((root/RECEIPT).read_text())
    if (receipt.get("database_engine") != "postgresql" or receipt.get("checks_passed") is not True
            or not receipt.get("server_version", "").startswith("PostgreSQL ")):
        raise ValueError("The saved record does not report a successful PostgreSQL execution.")
    if (receipt["notebook_code_sha256"] != code_hash(root/NOTEBOOK)
            or receipt["sqlite_sha256"] != digest(root/"db/sci_alpi.db")
            or receipt["results_sha256"] != digest(root/RESULTS)):
        raise ValueError("Saved PostgreSQL evidence is stale or altered; rerun the notebook.")
    for name,value in receipt["source_sha256"].items():
        if Path(name).name != name or digest(root/"data/processed"/name) != value:
            raise ValueError("A PostgreSQL source changed; rerun the notebook.")
    return receipt
