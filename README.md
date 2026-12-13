# Climate Change, Snow Economics, and Ski Pass Pricing across the Alps

## Current project handover — Group 4 (11 December 2026)

The concept presentation is complete. Start with the [final checked findings](docs/final_project_report.md), [hand-in checklist](docs/final_submission_checklist.md) and [15-minute recording guide](docs/final_video_recording.md). The final scope is measured Swiss snow change and separate price, affordability and exploratory closure analyses. Four-country snow change and a climate-risk price premium have not been established.

```bash
python src/build_final_materials.py
```

This rebuilds final tables/report and a verified `submission/materials_group_4.zip` from tracked project files, without network requests. Video work is deferred by the user. When ready, each student records their own part; `src/assemble_project_video.py` joins the three recordings. The completed deck and Moodle submission are separate items, not certified by this command.

**Copernicus V2 winter check completed (10 December):** the received 2,720 daily values reproduce for the same 20 Swiss stations and winter ending 2025. New depths are finer, but mean absolute snow-day error is **48.85 days**, versus **48.05** for the original extraction; signed bias is +21.65 days. Precision improved in the sampled values; accuracy did not improve in this winter. [Read the complete review](docs/cerra_v2_winter_review_20261210.md). The complete daily handover, offline reviewer and both public count summaries are now integrated; `python src/cerra_v2_winter_review.py` rechecks them without downloads. The final scope remains measured Swiss snow findings and separate price analyses; no further bulk download is needed to finish it.

**Transfer follow-up:** all five monthly V2 results have now been collected and the handover reviewed. The [short-step recovery guide](docs/cerra_v2_recovery_20261210.md) remains available for reproducing transfers; completed local caches can be evaluated offline. This completed download does not establish the cause of the earlier interruptions.

**Current non-video follow-up:** The course excerpt supplied on 11 December confirms **15 minutes**, MP4 + ZIP + PDF, AI reflection in slides/video and a mandatory evidence appendix with screenshots and code. The prepared [appendix PDF](docs/assessment_appendix_group_4.pdf) and [AI-reflection draft](docs/ai_reflection_for_slides.md) are ready for the actual final deck. Read [the evidence checklist](docs/project_evidence_checklist.md), [actual PostgreSQL execution](docs/postgresql_execution_20261211.md) and [the next meeting sheet](docs/next_group_meeting_20261211.md). Team choices, the final slide file, deadline and numeric upload cap remain to be checked. No new snow download is assigned.

**Final audit (13 December 2026):** the full test suite passes, every notebook is executed without errors, the SQLite file passes its integrity check and the maps contain only the 269 Alpine analysis areas. The Alpine scope was re-computed independently: all 269 analysis points lie inside the 2025 Alpine Convention perimeter and all 24 excluded points outside (a point check, not a page-by-page review). Each area now also has **one coordinate-quality label** in [`data/processed/resort_coordinate_quality.csv`](data/processed/resort_coordinate_quality.csv) (`python src/coordinate_quality_label.py`): 230 geocoded and verified, 36 from the source, 19 corrected by hand, 3 corrected to a named source access, 5 still to verify (analysis set: 227 / 18 / 16 / 3 / 5). Details in [`docs/integration_log.md`](docs/integration_log.md) and [`docs/ai_log.md`](docs/ai_log.md).

Data Analytics project, ZHAW School of Management and Law, HS2026 (Dr. Mario Gellrich).

**Team:** Luca · Lorenzo · Matthias

## Location follow-up completed (2 December 2026)

All **27 flagged locations were visually screened**, with source arrival pages re-read and individual point-role notes retained. **Three coordinates were corrected** to named access entries: Galtür, Lagorai/Passo Brocon and Monte Bondone. The snow roster, feeder-city distances, affected hotel counts, SQLite database, maps and price outputs were rebuilt. Monte Bondone's tagged hotel-entry count changes from 6 to 12. Read [the dated review and before/after results](docs/location_review_20261202.md).

The screening distinguishes summit/glacier, village and feeder-access positions. It does not certify ski-base elevation, CERRA accuracy or group approval. The original 8/20 review cohorts remain identifiable, including corrected cases. Notebook 02.4 preserves the sourced corrections on reruns; notebook 09 rebuilds the review and price checks offline. Verification: **150 tests and 12 subtests passed; 71 notebook code cells evaluated with HTTP disabled** using an in-process IPython harness.

## Continue the project from the saved data (1 December 2026)

Open **[notebooks/09_project_checks.ipynb](notebooks/09_project_checks.ipynb)** and choose **Run All**, or run `python src/run_project_checks.py`. This adds six price sensitivity checks, training-only preprocessing inside cross-validation, a complete point/perimeter audit and a location-review map. It makes no API or CDS requests. Read **[the progress report](docs/project_progress_20261201.md)** for the completed results and remaining work.

All 269 selected resort points are inside the official 2025 Alpine Convention reference perimeter; all 24 excluded points are outside. This is a sourced point check, not confirmation of every resort footprint or ski-base elevation. The 8 distance flags and 20 hand-corrected positions overlap at one area: **27 unique positions** form the historical review list; their assistant screening is now complete (see the follow-up above). The existing inclusion flags and group-approval status are preserved.

The source-precision question was submitted. The completed V2 winter sample now demonstrates finer values, with no reduction in snow-day error. Site/grid representation and historical suitability remain unresolved; no validated snow-risk variable has been added to the price models. Private support correspondence is not part of this public update.

## Where the project stands

| Part | Notebook / script | Status |
| --- | --- | --- |
| Country statistics (Eurostat, ECB rates) | `01_country_stats` | ✅ done |
| Resort data (scraping, repair) | `02.4_resort_data_repair` (`02.2`, `02.3` are the first, **legacy** versions) | ✅ repaired and verified (293 positions checked, slope/lifts re-parsed, hotels counted in OpenStreetMap as a lower bound; one cable-car area without verified slope length) |
| Closed Italian lifts | `04_legambiente_closures` | ✅ done |
| Snow: measured stations, model checks, map | `03.3_matthias_checkpoints`, `src/run_snow_checkpoints.py` | ✅ 20 Swiss stations; 🔄 all-resort snow remains unvalidated; original and V2 CERRA-Land quality checks complete; no resort-risk validity established |
| SQLite / PostgreSQL | `05_sqlite_database`, `05.2_postgresql_database` | ✅ SQLite checked; real local PostgreSQL 17 run completed (19 code cells, nine tables/queries), with retained outputs and source hashes |
| SQ4 affordability, ANOVA, correlations | `05.3_affordability_and_tests` | ✅ (269 Alpine areas) |
| Price EDA | `06_price_eda` | ✅ (269 Alpine areas; the 24 areas outside the Alps are flagged and excluded everywhere) |
| SQ3 K-means + regression | `07_clustering_and_regression`; additional checks in `09_project_checks` | ✅ six clustering features, two groups; OLS and CV; two manual prices remain flagged; one area (Aiguille du Midi) left out because verified slope/lifts are missing; snow/climate risk is not in the model |
| SQ5 chi-squared (Italian closures) | `08_closures_chi_squared` | 🔄 **provisional** (risk class = altitude proxy, not days with snow) |
| SQ1/SQ2 climate regression and station check | Matthias's checkpoint notebook | ✅ for 20 Swiss stations; four-country result not established in the current limited scope |

**Why some parts are still "provisional":** an audit on 27–28 November found that the resort table contained invented rows, a fabricated hotel column, lost and wrong coordinates and an artefact lift count. It was repaired (see `docs/integration_log.md`, `data/processed/resorts_repair_audit.csv`) and, on 28 November, the Codespace steps were run: all 293 positions were checked against the source pages, hotels were counted, slope length and lifts were parsed again. Anything that cannot be verified is left **empty or flagged** (`data/processed/data_status.json`), and every notebook reads these flags. *Missing is better than invented.*

### Resort collection is complete; the snow-data test is separate

The resort collection steps are done and their results are in the repository. To work on the latest version: `git pull --ff-only https://github.com/lucaricco12/sci-alpi.git main`. Resolve any local changes before pulling. The commands below repeat resort collection; they are not a prerequisite for Matthias's saved-data notebooks or the ongoing CERRA-Land station test. The order matters because hotel counts are computed around the stored positions.

```bash
python src/verify_resort_coordinates.py      # 1. independent check of all 293 positions (about 6 minutes)
# 2. run notebook 02.4 (Run All): it applies the verification
python src/fetch_hotels_overpass.py          # 3. 4-5 star hotel counts from OpenStreetMap
python src/reparse_skiresort.py --download   # 4. slope length, ski routes, lifts
# 5. run notebook 02.4 again: it merges hotels and slope data
bash src/setup_postgres_codespace.sh         # 6. once, before notebook 05.2 (PostgreSQL)
```

Then run the notebooks in this order with **Run All**: `05` → `05.2` → `05.3` → `06` → `07` → `08`. Every notebook ends with "All checks passed." Run `python -m pytest` before and after.

**Presentation of the project concept:** speaker script, time plan and the match with the professor's criteria are in `docs/concept_presentation_script.md`. The 17-slide deck (15 to present, 2 backup) uses the figures and code screenshots in `docs/figures/slides/`, which `python src/make_concept_slide_figures.py` rebuilds from the committed data and source files.

### Group decisions (29 November 2026, see `docs/group_decisions.md`)

| Question | Decision |
| --- | --- |
| Snow data for all resorts | **Not validated:** the completed CERRA-Land V2 winter check has MAE 48.85 days despite finer depths; final snow conclusions use measured Swiss stations. No bulk resort-risk application; see `docs/group_decisions.md` |
| EUR/CHF | One fixed factor, **1 CHF = 1.05 EUR**, everywhere; sensitivity with the 2025 average shown (+1.6 %) |
| Cross-border areas | One row and one country per area, flagged; Fellhorn/Kanzelwand and Kanin/Sella Nevea/Bovec keep the current country; sensitivity without them in the final project |
| Areas outside the Alps | Main analysis set = 269 Alpine areas; the 24 others stay in the data, flagged |

Status: proposed by Luca and Claude; Lorenzo and Matthias still have to confirm.

**Matthias's roster update (28 November):** all 293 snow-roster positions now match the repaired feature table by resort ID; 23 stale positions were corrected. The builder retains those corrections on reruns and publishes a change audit. This does not require restarting the current 20-station CERRA download. Scope/country decisions and existing map/database snapshots are separate; see [the coordinate handover](docs/matthias_coordinate_handover.md) for what needs refreshing and the four decision recommendations.

## Matthias's November 25 / December 2 checkpoints

**CERRA-Land update, 29 November:** the handover is imported and all 2,720 daily records reproduce the 20-station screening: MAE 48.05 days versus 66.20 for ERA5-Land; 10 stations better, 2 worse, 8 tied. All supplied depths lie on 12.5 cm steps, despite retained 24-bit headers. [Read the verified station review](docs/cerra_land_2025_station_review.md), also included in notebook `03.3`. This is a completed one-winter quality result; full-resort risk and decade changes remain unvalidated.

Open **[notebooks/03.3_matthias_checkpoints.ipynb](notebooks/03.3_matthias_checkpoints.ipynb)** and choose **Run All**. It uses saved inputs and shows the exploration, regressions, station checks, map and database handover. No API download is needed by default.

Start with [the short group explanation](docs/matthias_group_update.md) or [the detailed checkpoint report](docs/matthias_checkpoint_report.md). The [interactive map](docs/ski_resorts_closures_map.html) opens after downloading the HTML file; its libraries and country outlines are bundled. A static version is included in the report.

The measured result covers 20 Swiss stations. The four-country regression is a separate **24-area unvalidated model demonstration**, not a completed full-resort climate-risk result. This limitation is retained in the outputs and SQL tables.

```bash
python -m pip install -r requirements.txt
python src/run_snow_checkpoints.py
```

The runner explicitly synchronises only the SQLite roster's latitude/longitude columns with the corrected CSV, preserves all other team values, and adds qualified checkpoint tables. The pilot-ID crosswalk fixes the mismatched source identifiers. The earlier nine-cell notebook `03.2_snow_analysis.ipynb` retains the full validation details. The checkpoint notebook `03.3` now has 10 evaluated code cells, including the imported CERRA review; HTTP was disabled during verification.

The SQLite refresh was verified locally, but the whole database binary is not republished in this update. Run the checkpoint runner above or choose Run All in `03.3` to apply the coordinate refresh to your local database. The coordinate audit and reproducible update code are committed.

**Final snow-data outcome (10 December):** the completed V2 winter check has finer values but a 48.85-day MAE, slightly above the original 48.05. Grid/site representation and historical suitability remain unresolved. The final video can report the measured Swiss findings and this negative quality check; resort-level snow risk and a climate-risk price premium are not established. `python src/cerra_v2_winter_review.py` reproduces the received-data review offline.

## Research question

To what extent has natural snow reliability in Swiss, Italian, Austrian and French ski resorts declined between 1986–1995 and 2016–2025, how does this decline depend on elevation and country, and do day-pass prices reflect this climate risk once resort size, prestige and national price and wage levels are accounted for?

### Sub-questions

| # | Question | Method |
| --- | --- | --- |
| SQ1 Climate | How many days with ≥ 30 cm of natural snow has a typical winter lost? Is the loss larger below 1,500 m and in Italy? | Difference between periods per resort; ANOVA by country and elevation band; linear regression of the loss on elevation × country |
| SQ2 Data quality | Does the ERA5-Land reanalysis (Open-Meteo) show the same trend as MeteoSwiss station measurements? | Correlation with p-value, bias, RMSE |
| SQ3 Prices | Holding size, elevation and prestige cluster constant, are resorts with less reliable snow cheaper? | K-means (prestige clusters) + OLS regression of the log price relative to the national price level, compared across clusters; 5-fold cross-validation |
| SQ4 Affordability | How many working hours does a day pass cost a local skier and a cross-border skier? | "Working hours per ski pass" index; 4 × 4 matrix country of origin × destination; EUR/CHF exchange rate |
| SQ5 Closures (Italy) | Do the ski facilities closed according to Legambiente fall into the "at risk" group? | Chi-squared test: closed facility / operating area × risk class (altitude proxy until the snow-risk class exists), plus status × risk class |

## Definitions

- **Target snow reliability**: number of days per winter with at least 30 cm of natural snow depth between 1 December and 15 April, at the resort's base elevation. A resort is "snow-reliable" with at least 100 days (100-day rule, Witmer 1986).
- **Periods**: winters 1985/86–1994/95 vs 2015/16–2024/25 (10 winters each). A winter is named after the year in which it ends.
- **Risk class** (recent period): reliable (≥ 100 days), at risk (60–99), critical (< 60). The 60/99 thresholds are our own choice.
- **Price**: adult one-day pass, main season, same source and same collection date for all resorts.
- **Design**: prices are cross-sectional (one season). We assume today's prices reflect the climate risk accumulated over time; without historical prices this cannot be tested. Results are associations, not causal effects.

**Current snow-data limitation:** the API's raw snow depth is a grid estimate. Requesting the base elevation does not establish snow depth at that exact height; the provider does not mark snow depth for elevation correction. The matched Swiss validation found substantial error and weak reproduction of observed changes. Raw pilot classifications have not been validated as resort risk labels. See [Matthias's plain-English explanation](docs/matthias_simple_explanation.md) for the measured findings and the unresolved four-country snow method.

## Data sources

| Source | Method | Content |
| --- | --- | --- |
| skiresort.com (formerly skiresort.info) | Web scraping | Elevation, slope km, lifts, day-pass price, snowmaking, ratings |
| Nominatim (OpenStreetMap) | Web API | Coordinates of resorts, closed facilities and large cities |
| Open-Meteo Historical (ERA5-Land) | Web API | Hourly snow depth, 1985–2025 winters (pilot and comparison baseline) |
| Copernicus CDS, CERRA-Land | Web API (account) | Daily snow depth on a 5.5 km grid; first screening winter 2025 (20 stations) |
| MeteoSwiss Open Data | CSV download | Measured daily snow depth at Swiss stations |
| Eurostat (`prc_ppp_ind`, `earn_nt_net`) | Web API | Price level index, average net earnings |
| Frankfurter (ECB rates) | Web API | EUR/CHF exchange rate |
| OSM Overpass | Web API | 4–5 star hotels near each resort (run on 28 November; lower bound because hotels without a star tag are not counted) |
| Legambiente, Nevediversa 2026 | PDF report | Closed ski facilities in Italy |

## Repository structure

```
sci-alpi/
├── data/
│   ├── raw/          # raw HTML and API responses (not pushed to GitHub)
│   └── processed/    # CSV files, audit files, data_status.json, test results (sq3_*, sq5_*)
├── db/               # SQLite database sci_alpi.db (rebuilt by notebook 05)
├── notebooks/        # 01 … 08, see the table at the top
├── src/              # scripts: scraping parser, hotel download, coordinate verification, Matthias's snow workflow
├── tests/            # python -m pytest (145 passed + 12 subtests at the 1 December verification)
├── docs/             # ai_log.md, data_dictionary.md, integration_log.md, figures/, Matthias's reports
├── requirements.txt
└── README.md
```

**Notes.** `src/run_snow_checkpoints.py` rebuilds both checkpoints (notebook `03.3`); `src/run_snow_analysis.py` rebuilds the earlier model–station validation (notebook `03.2`). Notebooks `02.2` and `02.3` are kept as the first, legacy versions (their outputs have the suffix `_legacy_quota75`); the current resort tables come from `02.4`. Never join resort tables by name (the names contain invisible characters): use `resort_id`.

## How to run Matthias's results

**Open [the checkpoint notebook](notebooks/03.3_matthias_checkpoints.ipynb) and choose Run All.** It uses saved data and shows the results under its cells. You do not need to run the scraping notebooks first.

For an existing Codespace, run these commands once in its terminal:

```bash
git pull --ff-only origin main
python -m pip install -r requirements.txt
```

Then open `notebooks/03.3_matthias_checkpoints.ipynb`, choose a Python kernel and **Run All**. The charts also appear in [the short explanation](docs/matthias_simple_explanation.md).

New Codespaces install the requirements and Python/Jupyter extensions automatically. The notebook is selected as the opening file. The container configuration can also be applied to an existing Codespace with **Codespaces: Rebuild Container**.

To rebuild the saved snow tables and figures from the terminal:

```bash
python src/run_snow_checkpoints.py
```

The VS Code task **Snow: reproduce saved results** runs the same command. No API download is needed. Other team notebooks remain separate workflows; some make live downloads.

### Current expansion status

The follow-up includes a source review of all flagged resort identities, a deduplicated climate roster, a matched CERRA screening and a direct Copernicus download plan. The full four-country snow analysis remains pending a suitable full-period snow method and further location checks. See [the expansion status](docs/snow_expansion_status.md) and [Matthias's plain-English explanation](docs/matthias_simple_explanation.md).
