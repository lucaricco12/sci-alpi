# Actual PostgreSQL execution — 11 December 2026

Notebook `05.2_postgresql_database.ipynb` was executed against **PostgreSQL 17.12**, using a new disposable local database and the saved project CSVs. All **19 code cells** completed. Nine tables loaded with zero lost source rows, all nine analytical query results were retained, and the notebook's CSV/pandas/SQLite checks passed.

| Table | Rows |
| --- | ---: |
| resort_roster | 293 |
| resorts | 293 |
| closures | 184 |
| country_stats | 123 |
| fx_eur_chf_daily | 4098 |
| station_winters | 400 |
| snow_summary_pilot | 10 |
| snow_winters_pilot | 20 |
| pilot_resort_id_crosswalk | 10 |

The query outputs cover country prices, roster joins, work hours, exchange-rate sensitivity, closures, measured snow periods, pilot-ID joins, ranked prices and medians. The legacy pilot tables are integration examples, not validated resort-risk findings.

The execution used sequential **in-process IPython** cell evaluation against a real PostgreSQL server. An external Jupyter kernel could not initialise its network-interface transport in this executor, so no external-kernel execution is claimed. PostgreSQL was not emulated: the server, SQL types/functions, constraints and queries were real. The temporary server was stopped afterwards; this is not a deployed service or an award of course bonus points.

## Retained evidence

- The executed notebook retains its original analysis/SQL source plus the new result recorder and actual outputs.
- `data/config/postgresql_verification_20261211.json` records the server version, notebook-code hash, source CSV hashes, counts and result hash. No connection string, password or server address is retained in that receipt.
- `data/processed/postgresql_query_results.json` contains the nine result tables.
- `src/postgres_review.py` checks that the saved evidence still matches the current notebook source, CSVs and SQLite snapshot without contacting a server. The final-materials builder includes that check.

## Reproduce when a local PostgreSQL server is available

The existing `src/setup_postgres_codespace.sh` sets up a local development server for notebook 05.2. Connection options are environment variables `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`. Use a dedicated project database: the notebook rebuilds its own project tables. Run its cells in order. The final cell writes the public result tables and verification receipt. No provider account is needed.

The final ZIP can be rebuilt from the saved evidence without installing or starting PostgreSQL. The exact marking rubric and bonus rules still need the official course brief.
