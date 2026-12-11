"""Build a checked, credential-free course handover from the saved project.

No web, CDS or database-server requests are made. The ZIP contains tracked
project materials and a file/hash manifest, not raw downloads or recordings.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import sqlite3
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pandas as pd

from price_sensitivity import country_anova
from cerra_v2_review import MEMBERS as V2_MEMBERS, SAVED as V2_SAVED, saved_review as saved_v2_review
from cerra_v2_winter_review import (MEMBERS as V2_WINTER_MEMBERS, SAVED as V2_WINTER_SAVED,
                                    SUMMARY_COUNTS, SUMMARY_METRICS, saved_review as saved_v2_winter_review)
from snow_validation import load_observations, project_root
from postgres_review import RECEIPT as PG_RECEIPT, RESULTS as PG_RESULTS, saved_review as saved_postgres_review
from assessment_evidence import PDF as APPENDIX_PDF, RECEIPT as APPENDIX_RECEIPT, saved_review as saved_appendix_review

SOURCE_FILES = ["resorts_features.csv", "resorts_snow_roster.csv", "country_stats.csv",
                "meteoswiss_station_winters.csv", "snow_measured_elevation_summary.csv",
                "snow_station_changes.csv", "snow_validation_metrics.csv",
                "cerra_land_2025_metrics.csv", "cerra_land_2025_station_depths.csv",
                "price_sensitivity_models.csv", "price_sensitivity_coefficients.csv",
                "price_sensitivity_heldout_predictions.csv", "price_sensitivity_status.json",
                "sq5_chi_squared_results.csv", "sq5_status.json"]


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def table(frame):
    def cell(v):
        return str(v).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(map(cell, frame.columns)) + " |",
                      "| " + " | ".join("---" for _ in frame.columns) + " |"] +
                     ["| " + " | ".join(map(cell, row)) + " |" for row in frame.itertuples(index=False, name=None)])


def collect_evidence(root):
    root = Path(root)
    folder = root / "data/processed"
    features = pd.read_csv(folder / "resorts_features.csv")
    roster = pd.read_csv(folder / "resorts_snow_roster.csv")
    selected = features.loc[features.in_alpine_analysis_set].copy()
    if not features.resort_id.is_unique or set(features.resort_id) != set(roster.resort_id):
        raise ValueError("Feature/roster IDs disagree.")
    paired = features[["resort_id", "latitude", "longitude"]].merge(roster[["resort_id", "latitude", "longitude"]], on="resort_id", validate="one_to_one", suffixes=("_f", "_r"))
    if not np.allclose(paired[["latitude_f", "longitude_f"]], paired[["latitude_r", "longitude_r"]], rtol=0, atol=1e-8):
        raise ValueError("Feature/roster coordinates disagree.")
    observations = load_observations(root)
    stations = observations.groupby(["station_id", "elev_m", "period"]).snow_days_30cm.mean().unstack("period").reset_index()
    snow = []
    for label, mask in [("All 20 stations", stations.elev_m.notna()),
                        ("Below 1500 m", stations.elev_m.lt(1500)),
                        ("At least 1500 m", stations.elev_m.ge(1500))]:
        group = stations.loc[mask]
        snow.append({"group": label, "n_stations": len(group), "past_days": float(group.past.mean()),
                     "recent_days": float(group.recent.mean()), "lost_days": float((group.past-group.recent).mean())})
    models = pd.read_csv(folder / "price_sensitivity_models.csv")
    coefficients = pd.read_csv(folder / "price_sensitivity_coefficients.csv")
    predictions = pd.read_csv(folder / "price_sensitivity_heldout_predictions.csv")
    if predictions.duplicated(["scenario", "resort_id", "model"]).any():
        raise ValueError("Repeated held-out prediction keys.")
    for row in models.itertuples(index=False):
        held = predictions.loc[predictions.scenario.eq(row.scenario) & predictions.model.eq(row.model)]
        error = float(np.sqrt(np.mean((held.actual_eur-held.predicted_eur)**2)))
        if len(held) != row.n_areas or not np.isclose(error, row.rmse_eur_5fold_training_only_pipeline, atol=1e-9):
            raise ValueError("Held-out predictions do not reproduce saved model errors.")
    model_rows = []
    for row in models.loc[models.scenario.eq("current_sample")].itertuples(index=False):
        coef = coefficients.loc[coefficients.scenario.eq(row.scenario) & coefficients.model.eq(row.model)]
        p = len(coef)  # Includes intercept; this is full-sample adjusted R-squared.
        model_rows.append({"model": row.model, "specification": row.specification, "n": row.n_areas,
                           "r_squared_log_relative": row.r_squared_log_relative_in_sample,
                           "adjusted_r_squared_log_relative": 1 - (1-row.r_squared_log_relative_in_sample)*(row.n_areas-1)/(row.n_areas-p),
                           "cv_rmse_eur": row.rmse_eur_5fold_training_only_pipeline,
                           "group_difference_pct": None if pd.isna(row.highest_group_effect_pct) else row.highest_group_effect_pct})
    stats = pd.read_csv(folder / "country_stats.csv")
    latest = stats.dropna(subset=["net_earnings_hour_eur"]).sort_values("year").groupby("country").tail(1).set_index("country")
    country = selected.groupby("country").price_day_eur.agg(["size", "mean", "median", "std", "min", "max"])
    order = ["CH", "AT", "FR", "IT"]
    matrix = pd.DataFrame({destination: country.loc[destination, "mean"] / latest.net_earnings_hour_eur for destination in order}).loc[order, order]
    f, p_value, eta = country_anova(selected)
    closure = pd.read_csv(folder / "sq5_chi_squared_results.csv")
    main = closure.loc[closure.test_id.eq("A_main")].iloc[0]
    db_path = root / "db/sci_alpi.db"
    with sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True) as con:
        if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("SQLite integrity check failed.")
        sql = pd.read_sql_query("SELECT resort_id, latitude, longitude, price_day_eur FROM resorts", con)
        counts = {name: con.execute('SELECT COUNT(*) FROM "' + name.replace('"', '""') + '"').fetchone()[0]
                  for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    check = features[["resort_id", "latitude", "longitude", "price_day_eur"]].merge(sql, on="resort_id", validate="one_to_one", suffixes=("_csv", "_sql"))
    if len(check) != len(features) or any(not np.allclose(check[c+"_csv"], check[c+"_sql"], rtol=0, atol=1e-8) for c in ["latitude", "longitude", "price_day_eur"]):
        raise ValueError("The saved SQLite resort rows differ from current source tables.")
    evidence = {"as_of": "2026-12-11", "retained_resorts": len(features), "selected_alpine_resorts": len(selected),
                "excluded_outside_scope": len(features)-len(selected), "measured_station_winters": len(observations),
                "snow_definition": "Depth >= 30 cm, daily 06 UTC, 1 Dec--15 Apr; winter labelled by ending year",
                "periods": {"past": "1986--1995", "recent": "2016--2025"}, "measured_snow": snow,
                "country_prices": country.reset_index().to_dict(orient="records"),
                "country_anova_269_prices": {"n": len(selected), "F": f, "p_value": p_value, "eta_squared": eta},
                "price_models": model_rows, "price_cv": "Five random folds; scaling, k selection, clustering and regression fitted in each training fold",
                "affordability_hours": matrix.to_dict(orient="index"),
                "earnings_year_by_origin": {c: int(latest.loc[c, "year"]) for c in order},
                "earnings_proxy": "Annual Eurostat net earnings divided by 1760 assumed working hours; not actual hourly pay of each skier",
                "cerra_original_one_winter": pd.read_csv(folder / "cerra_land_2025_metrics.csv").to_dict(orient="records"),
                "closures_main": {key: float(main[key]) for key in ["n", "closed_at_risk", "closed_not", "other_at_risk", "other_not", "p_value", "odds_ratio", "or_ci_low", "or_ci_high"]},
                "sqlite_table_counts": counts,
                "not_established": ["Four-country snow change", "Validated snow risk for 269 resorts", "Climate-risk price premium", "Snow as a cause of closure"],
                "cerra_v2": {"announced": "2026-12-04", "required_api_selection": {"version": "2"},
                             "coverage": "May 2021--July 2025", "status": "Public metadata verified; authenticated V2 snow test not yet available here",
                             "announcement": "https://forum.ecmwf.int/t/new-version-for-cerra-land-data-for-the-period-may-2021-july-2025/15720"},
                "source_sha256": {name: digest(folder / name) for name in SOURCE_FILES},
                "sqlite_sha256": digest(db_path),
                "software": {name: importlib.metadata.version(name) for name in ["numpy", "pandas", "scipy", "scikit-learn", "statsmodels"]}}
    v2 = saved_v2_review(root)
    if v2 is not None:
        evidence["cerra_v2"].update({"status": "One-field authenticated handover received; hashes and station comparison recomputed; winter accuracy remains unvalidated",
                                      "probe_review": v2})
        evidence["source_sha256"].update({str(Path(V2_SAVED).relative_to("data/processed")/name): digest(Path(root)/V2_SAVED/name)
                                            for name in [*V2_MEMBERS, "review.json"]})
    winter_review = saved_v2_winter_review(root)
    if winter_review is not None:
        evidence["cerra_v2"].update({"status": "Complete winter 2025 handover checked; finer depths do not improve snow-day error; resort risk remains unvalidated",
                                      "winter_review": winter_review})
        evidence["source_sha256"].update({str(Path(V2_WINTER_SAVED).relative_to("data/processed")/name): digest(Path(root)/V2_WINTER_SAVED/name)
                                            for name in [*V2_WINTER_MEMBERS, "review.json", "model_metrics.csv", "version_station_comparison.csv"]})
        evidence["source_sha256"].update({str(Path(name).relative_to("data/processed")): digest(Path(root)/name)
                                            for name in (SUMMARY_COUNTS, SUMMARY_METRICS)})
    postgres = saved_postgres_review(root)
    if postgres is not None:
        evidence["postgresql"] = postgres
        evidence["source_sha256"].update({str(Path(name).relative_to("data")):digest(Path(root)/name) for name in (PG_RECEIPT,PG_RESULTS)})
    course = Path(root)/"data/config/course_handover_20261211.json"
    if course.exists():
        evidence["course_handover"] = json.loads(course.read_text())
        if evidence["course_handover"].get("group_number_verified") is not True or not re.fullmatch(r"[0-9]+",str(evidence["course_handover"].get("group_number",""))):
            raise ValueError("A verified course group number is required before using its filename.")
        evidence["source_sha256"]["config/course_handover_20261211.json"] = digest(course)
    appendix = saved_appendix_review(root)
    if appendix is not None:
        evidence["assessment_appendix"] = {k: appendix[k] for k in ("pdf", "pages", "pdf_sha256", "scope")}
        evidence["source_sha256"].update({name: digest(root/name) for name in (APPENDIX_RECEIPT,APPENDIX_PDF)})
    return evidence, pd.DataFrame(snow), country.reset_index(), pd.DataFrame(model_rows), matrix


def write_report(root, evidence, snow, countries, models, matrix):
    folder = Path(root) / "data/processed"
    (folder / "final_project_evidence.json").write_text(json.dumps(evidence, indent=2, allow_nan=False) + "\n")
    matrix.rename_axis("origin").to_csv(folder / "final_affordability_hours.csv")
    models.to_csv(folder / "final_model_metrics.csv", index=False)
    countries.to_csv(folder / "final_country_prices.csv", index=False)
    snow_show = snow.copy()
    for c in ["past_days", "recent_days", "lost_days"]:
        snow_show[c] = snow_show[c].map(lambda x: f"{x:.2f}")
    model_show = models[["model", "n", "r_squared_log_relative", "adjusted_r_squared_log_relative", "cv_rmse_eur"]].copy()
    for c in model_show.columns[2:]:
        model_show[c] = model_show[c].map(lambda x: f"{x:.3f}")
    country_show = countries[["country", "size", "mean", "median"]].copy()
    country_show[["mean", "median"]] = country_show[["mean", "median"]].round(2)
    a = evidence["country_anova_269_prices"]
    v2 = evidence["cerra_v2"].get("probe_review")
    v2_text = (f"The user has now supplied the Version 2 one-field handover for 15 February 2025 at 06 UTC. All member hashes and the same-station/time/grid comparison reproduce: {v2['n_changed_depths']}/20 depths change, all {v2['n_off_old_0_125m_lattice']} nonzero sampled depths are off the old 12.5 cm steps, and {v2['n_changed_30cm_classifications']}/20 stations change their 30 cm classification ({v2['n_above_30cm_v2']} remain above the cutoff). The largest depth difference is {v2['max_absolute_depth_difference_cm']:.2f} cm. All original depths equal the new values rounded to the nearest 12.5 cm in this sample, consistent with coarse rounding. This does not prove that rounding was the only production change. The small ZIP contains CSV and inspection receipts, not the underlying GRIB for a fresh independent decode. Finer sampled values are now demonstrated; the new full-winter bias/MAE, terrain representation and long-run validity remain unresolved. The original 48.05-day winter MAE is unchanged until a complete new winter is evaluated. See `docs/cerra_v2_probe_review_20261209.md`."
               if v2 else "Authenticated V2 data have not been verified in this executor.")
    winter_review = evidence["cerra_v2"].get("winter_review")
    if winter_review is not None:
        winter_models = pd.DataFrame(winter_review["models"])
        v2_text = f'''The complete Version 2 winter handover was received and checked on 10 December: 2720 daily values, the same 20 Swiss stations, 136 days at 06 UTC. Hashes, explicit-version selections, header receipts, unchanged grid points, seasonal counts and reported metrics reproduce. The new V2 bias is +21.65 days, MAE 48.85 and RMSE 63.29. MAE rises by 0.80 days from the original 48.05; two stations improve, five worsen and thirteen tie. These are descriptive results for one selected winter, not proof that V2 is generally worse.

{table(winter_models.round(2))}

All 2570 nonzero new depths are finer than the original 12.5 cm steps, and every original depth equals the new depth rounded to those steps. Twenty station-days change their 30 cm classification, all becoming qualifying days. Finer numbers have therefore not solved the accuracy problem in this comparison. The received ZIP contains CSVs and reported GRIB inspection/hash receipts, not binary GRIB for a fresh independent decode. Grid elevation, terrain representation and historical trend validity remain unverified. No further bulk download is needed for the final measured-station and separate-price scope. See `docs/cerra_v2_winter_review_20261210.md`; the original results are retained alongside V2.'''
    postgres_text = ("Notebook 05.2 has now been executed against a real disposable PostgreSQL 17 server: 19 code cells, nine loaded tables and nine query result sets passed their CSV/SQLite checks. The execution used sequential in-process IPython, not an external Jupyter kernel. Source/code/result hashes and actual outputs are retained; the builder verifies them offline. The server was stopped afterwards. This is execution evidence, not a deployed service or proof that bonus points are awarded. See `docs/postgresql_execution_20261211.md`." if evidence.get("postgresql") else "No real PostgreSQL execution is verified in this handover.")
    text = f'''# Final evidence and interpretation — 11 December 2026

Climate Change, Snow Economics, and Ski Pass Pricing across the Alps. Group 4, verified from the course registration list. Team: Luca, Lorenzo and Matthias Gander. Repository: https://github.com/lucaricco12/sci-alpi

## Question and final scope

We asked how natural snow reliability changed, whether change differs by elevation and country, and whether pass prices reflect climate risk after accounting for resort characteristics. The checked project answers part of this question: measured change at selected Swiss stations, the limitations of modelled snow, resort-price differences, a wage-based affordability comparison and an exploratory Italian closure comparison. It does not establish a four-country climate effect or a climate-risk price premium. Those omissions are results of the data-quality checks, not evidence of zero effects.

## Data and methods

There are {evidence['retained_resorts']} retained resort records; {evidence['selected_alpine_resorts']} selected Alpine areas enter price descriptions. The complete-feature price sample is 268: Aiguille du Midi lacks verified slope/lift information. Sources include Skiresort listings, OSM locations and hotel tags, Eurostat, ECB/Frankfurter, MeteoSwiss and Legambiente. SQL joins use stable resort IDs; the SQLite snapshot has passed integrity and CSV/coordinate agreement checks. Source URLs and limitations are in `docs/data_dictionary.md`, the integration log and source receipts.

The measured snow indicator counts days with **ground depth at least 30 cm**, using 06 UTC readings from 1 December to 15 April. It is not fresh snowfall, a whole-year count or the classical 100-day rule over the complete ski season. A winter is labelled by its ending year. We compare the station's ten-winter means for 1986–1995 and 2016–2025, then average stations equally. There are 400 complete station-winters at 20 selected Swiss stations (1028–2691 m).

## Measured snow findings

{table(snow_show)}

The average loss is 15.38 qualifying days per winter. Lower stations in this sample lost more days. The stations are selected, Swiss only and not a random Alpine sample. Elevation groups also differ in location and other characteristics; the table does not isolate a causal elevation effect. Country snow differences remain untested.

## Model quality: why no all-resort risk result is reported

The ERA5-Land check over the 400 station-winters overcounts by about 54 days on average and misses the observed decline (0.58 versus 15.38 days). This rules out using that extraction uncritically for the proposed resort-risk calculation.

A **separate one-winter check** for winter ending 2025 compares both models with the same 20 stations. Original CERRA-Land bias is +20.65 days, mean absolute error 48.05 and RMSE 62.79; ERA5-Land bias is +65.50, MAE 66.20 and RMSE 78.11. Lower bias can coexist with large station errors because positive and negative errors cancel. All 2720 extracted original CERRA daily depths lie on 12.5 cm steps, including files encoded at 24 bits. Encoding capacity alone cannot prove source precision. Grid-cell elevation and point representation remain unresolved.

Copernicus publicly released **Version 2 on 4 December** for May 2021–July 2025. Its form states that requests without `"version": "2"` still return Version 1. The new form, constraints and public notice are saved separately with hashes. `src/cerra_v2_check.py` keeps new requests and caches separate and publishes no risk classes. Even a successful one-day or one-winter check would not validate the twenty-winter trend.

{v2_text}

## Prices and grouping

{table(country_show)}

Prices are one season's listed adult day-pass prices, converted using 1 CHF = 1.05 EUR. National price levels use the 2024 Eurostat index. The raw-price country ANOVA uses all 269 selected prices: F = {a['F']:.2f}, p = {a['p_value']:.3g}, eta squared = {a['eta_squared']:.3f}. About {a['eta_squared']*100:.1f}% of the **observed raw-price variance in this sample** lies between country means. This does not prove why countries differ or that wages cause the price gap. ANOVA on the 268 complete-feature cases is a different sample and gives a slightly different percentage.

K-means uses summit height, vertical drop, rating, slope length, lift count and tagged four/five-star hotels within 10 km. Each feature is standardised. We compare 2–6 groups, exclude groups smaller than 15 and select the eligible solution with the best silhouette score, using 50 starts. Two groups are selected. This is a combined size/prestige proxy, not an official reputation ranking. Neither price nor snow enters the clustering. Hotel tags are incomplete, may contain duplicate OSM objects, and do not measure all luxury accommodation.

The outcome is log(price in EUR / (national price-level index / 100)). M0 guesses the training mean of this log outcome; M1 uses country; M2 uses group, base elevation and distance to the nearest feeder city; M3 adds country to M2. The model has **no validated snow-risk variable**.

{table(model_show)}

R-squared and adjusted R-squared refer to full-sample **log relative prices**, not raw euro prices. Cross-validated RMSE is in EUR: each resort is predicted once while held out. In the stricter check the scaler, group-count selection, clusters and regression are all fitted using the training fold only. M2's larger-group association is +27.55%; M3's is +26.17%. These percentages are conditional associations, not percentage points of explained variance and not a causal prestige premium. M3's prediction RMSE is EUR 11.97 versus EUR 19.24 for M0. These are root-mean-square errors, not average absolute errors.

Six documented sensitivity scenarios cover border/country cases, FX, manual prices, location flags and combined exclusions. The larger-group association remains positive; with country included it ranges roughly +24% to +29.5%. Different exclusion samples must not be ranked merely by their RMSE. Random folds do not establish next-season or new-country prediction performance; exponentiating a log prediction is not guaranteed to produce the arithmetic mean euro price.

## Affordability

{table(matrix.round(2).rename_axis('Origin / destination').reset_index())}

Rows identify whose earnings count; columns identify where the pass is bought. Entries are hours of the origin country's earnings proxy needed for the mean destination pass. For example, the Italian proxy needs {matrix.loc['IT','CH']:.2f} hours for the mean Swiss pass, while the Swiss proxy needs {matrix.loc['CH','IT']:.2f} hours for the mean Italian pass. Annual Eurostat net earnings are divided by **1760 assumed hours**. Available earnings years differ: CH 2023, others 2025. This is a national index, not an individual's affordability or a total trip budget; travel, hotels and equipment are excluded.

## Italian closures

The main exploratory table compares **68/116 closed Alpine facilities** below a 1500 m midpoint proxy (58.6%) with **6/69 operating areas** (8.7%). The chi-squared p-value is about 2.0e-11; the odds ratio is 14.875 (approximate 95% interval 5.96–37.15). Odds are not probabilities: do not call this a fifteen-times closure probability. Closed facilities and operating ski areas are different units. Other altitude definitions can weaken or reverse the association. The result does not show that climate change caused the closures, and altitude is not a validated snow-risk class.

## Conclusion and remaining hand-in work

Measured snow-cover days declined at the selected Swiss stations, especially the lower group. Resort prices are associated with country and the combined size/prestige group. The cross-border affordability index differs markedly by earnings origin. The closure comparison is exploratory and sensitive to its definitions. The originally proposed snow-risk price question remains unanswered because a trustworthy common resort-level snow variable has not been established.

The supplied materials support the documented limited scope without another bulk snow download. The user has deferred video work. The course excerpt supplied on 11 December confirms 15 minutes (three students x five minutes), MP4 + materials ZIP + presentation PDF, AI reflection in slides and video, and a mandatory evidence appendix with screenshots/code snippets. The eight-page `docs/assessment_appendix_group_4.pdf` is prepared for attachment to the actual final deck; it does not certify that deck or award marks. Deadline, numeric upload cap, any webcam rule and the full technical-project scoring grid were not supplied. Historical internal/concept dates are not newly verified deadlines. Everyone must record their contribution when ready. Group confirmation of the working scope, currency, border and inclusion choices remains open; see `docs/next_group_meeting_20261211.md`.

{postgres_text}

## AI reflection and reproducibility

Claude, Gemini Notebook, GitHub Copilot and ChatGPT/Codex assisted the documented design, collection, code, repairs, checks and explanations. Advantages included quicker routine code/debugging; disadvantages included plausible but incorrect sources/values. The wrong Eurostat table, invented quota-filling rows and a non-source-based hotel feature were corrected through source audits and rebuilt data. Tests alone had not caught all these failures. AI did not solve resort snow validity. The dated log and `docs/ai_reflection_for_slides.md` provide the required tools/tasks, benefits, drawbacks and failures for the main slides and spoken video. The group must understand and justify the work it presents.

`final_project_evidence.json` records values, input hashes and software versions. `src/build_final_materials.py` rebuilds this report and the handover ZIP without API calls. The ZIP excludes credentials, raw provider queues, private correspondence and video files. See `docs/final_submission_checklist.md` for the evidence index, `docs/final_video_recording.md` for the recording plan and `docs/cerra_v2_update_20261209.md` for the exact new request.
'''
    (Path(root) / "docs/final_project_report.md").write_text(text)


def material_paths(root):
    root = Path(root)
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    allowed_dirs = {"src", "tests", "notebooks", "docs", "data", "db"}
    allowed_root = {"README.md", "README_Matthias.md", "requirements.txt", "requirements-cerra-land.txt", "LICENSE"}
    paths = []
    for item in raw.decode().split("\0"):
        if not item:
            continue
        p = Path(item)
        if p.is_absolute() or ".." in p.parts or any(part.startswith(".") for part in p.parts):
            continue
        if p.parts[0] not in allowed_dirs and item not in allowed_root:
            continue
        if p.parts[:2] == ("data", "raw") or p.suffix.lower() in {".grib", ".grb", ".mp4", ".mov", ".zip", ".log"}:
            continue
        # The historical support draft is already public, but correspondence is
        # unnecessary in the course handover; use the public V2 announcement.
        if p.name == "cerra_land_provider_question.md":
            continue
        absolute = root / p
        if absolute.is_symlink() or not absolute.is_file():
            raise ValueError("Only regular tracked project files can enter the handover: " + item)
        if absolute.resolve().is_relative_to(root.resolve()) is False:
            raise ValueError("Path escaped project root.")
        paths.append(p)
    required = {"docs/final_project_report.md", "docs/final_video_recording.md", "docs/final_submission_checklist.md",
                "data/processed/final_project_evidence.json", "src/build_final_materials.py", "src/assemble_project_video.py",
                "src/cerra_v2_review.py", "src/cerra_v2_winter_review.py", "src/cerra_resume.py"}
    if (root / V2_WINTER_SAVED).exists():
        required.update(str(Path(V2_WINTER_SAVED)/name) for name in [*V2_WINTER_MEMBERS, "review.json", "model_metrics.csv", "version_station_comparison.csv"])
        required.update((SUMMARY_COUNTS, SUMMARY_METRICS))
    if (root/PG_RECEIPT).exists():
        required.update((PG_RECEIPT,PG_RESULTS,"src/postgres_review.py","notebooks/05.2_postgresql_database.ipynb"))
    if (root/"data/config/course_handover_20261211.json").exists():
        required.add("data/config/course_handover_20261211.json")
        if json.loads((root/"data/config/course_handover_20261211.json").read_text()).get("pdf_evidence_appendix_required"):
            from assessment_evidence import INPUTS as APPENDIX_INPUTS
            required.update((*APPENDIX_INPUTS, APPENDIX_RECEIPT, APPENDIX_PDF,
                             "docs/assessment_appendix_guide.md", "src/assessment_evidence.py"))
            if saved_appendix_review(root) is None:
                raise ValueError("The required evidence appendix must be built before packaging.")
    if not required.issubset({str(p) for p in paths}):
        raise ValueError("New finalisation files must be tracked before packaging. Review and git add them first.")
    return sorted(paths)


def build_archive(root, output):
    root, output = Path(root), Path(output)
    paths = material_paths(root)
    manifest = {str(path): {"sha256": digest(root/path), "bytes": (root/path).stat().st_size} for path in paths}
    output.parent.mkdir(parents=True, exist_ok=True)
    notice = """SCI-ALPI materials — Group 4, checked scope, 11 December 2026

Start with docs/final_project_report.md and docs/final_submission_checklist.md.
Recorded clips and the completed presentation are separate hand-in files.
No credentials, private support correspondence or raw CDS downloads are included.
Processed inputs reproduce the reported statistics; fresh source collection needs
network access and optional CERRA retrieval needs the user's private account.

Install: python -m pip install -r requirements.txt
Run saved checks: python src/run_project_checks.py
Tests: python -m pytest -q
Verify/rebuild report from an extracted ZIP: python src/build_final_materials.py --report-only
Repack the handover from a Git checkout: python src/build_final_materials.py
The original 269-resort snow-risk / climate-price question is NOT established.
Use the measured Swiss findings and separately checked price/altitude analyses.
Group 4 and video/submission requirements are verified from the supplied excerpt.
Required: 15-minute MP4 + this ZIP + final presentation PDF with evidence appendix.
Prepared appendix: docs/assessment_appendix_group_4.pdf; add to actual final slides.
AI reflection must be in main slides and spoken video too. Deadline/numeric upload
cap, webcam rule and the full technical scoring grid remain unverified.
Video work is deferred. Read docs/next_group_meeting_20261211.md.
Real local PostgreSQL execution evidence is included, not a running service.
The complete CERRA-Land V2 winter check is included: finer depths, MAE 48.85 days
versus original 48.05. Read docs/cerra_v2_winter_review_20261210.md.
"""
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=6) as archive:
        archive.writestr("START_HERE.txt", notice)
        archive.writestr("FILE_MANIFEST.json", json.dumps(manifest, indent=2) + "\n")
        for path in paths:
            archive.write(root/path, str(path))
    with ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP integrity check failed.")
        for name, row in manifest.items():
            if hashlib.sha256(archive.read(name)).hexdigest() != row["sha256"]:
                raise ValueError("ZIP payload hash mismatch: " + name)
    return {"path": str(output), "files": len(manifest), "bytes": output.stat().st_size, "sha256": digest(output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group-id", help="Override the verified saved course group number; without either, use materials_sci_alpi.zip.")
    parser.add_argument("--report-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.group_id and not re.fullmatch(r"[A-Za-z0-9_-]+", args.group_id):
        parser.error("Use a simple group ID with letters, numbers, underscores or hyphens.")
    root = project_root(Path(__file__).resolve().parent)
    evidence, snow, countries, models, matrix = collect_evidence(root)
    write_report(root, evidence, snow, countries, models, matrix)
    print("Report and final tables rebuilt; source and held-out prediction checks passed.")
    if not args.report_only:
        group_id = args.group_id or evidence.get("course_handover",{}).get("group_number")
        name = "materials_group_" + group_id + ".zip" if group_id else "materials_sci_alpi.zip"
        print(json.dumps(build_archive(root, args.output or root / "submission" / name), indent=2))


if __name__ == "__main__":
    main()
