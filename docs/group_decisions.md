# Group decisions (29 November 2026)

This file records the four method proposals and the operational assumptions already used by the project. Luca asked the AI assistant to document them on 29 November, using Matthias's recommendations (`docs/matthias_coordinate_handover.md`) where supported. **Status: proposed by Luca and Claude, to be confirmed by Lorenzo and Matthias.** The 1 December checks retain the working assumptions and do not infer anyone else's approval. If an agreed decision changes, change it here first and then the files listed under "Where it is applied".

**9 December follow-up:** the final handover uses the measured Swiss fallback and separate price/altitude analyses. The received explicit-version V2 probe now shows finer values at all 19 nonzero sampled station points, with no changed 30 cm classifications on that one day. See `docs/cerra_v2_probe_review_20261209.md`. Complete-winter accuracy, grid/site representation and long-run resort risk remain unvalidated. This update does not infer other team members' approval or certify the original snow-risk question.

## 1. Snow data for all resorts: CERRA-Land, checked against stations

| | |
| --- | --- |
| **Proposed source, not yet approved for bulk use** | **CERRA-Land** is the regional candidate for a common snow indicator across four countries. Measured station data (MeteoSwiss) are the current benchmark. Source precision, terrain/site representation and suitability for the period comparison remain unresolved. Matiu et al. (2021) supplies literature context rather than the current measured input. |
| **Why investigate it** | In the first complete screening (winter 2025, 20 Swiss stations) CERRA-Land's MAE is 48.1 days against ERA5-Land's 66.2 (RMSE 62.8 vs 78.1; signed bias +20.7 vs +65.5). This is a reason to investigate the candidate, not sufficient evidence of accuracy or proof that no alternative source exists. |
| **Limits that must be stated** | One winter, Switzerland only. The station-level handover now reproduces the original screenshot metrics (`data/processed/cerra_land_2025_metrics.csv`); an average error of 48 days is still large. ERA5-Land is not used for resort conclusions (it counts about 54 to 65 snow days too many and does not reproduce the measured loss of 15.4 days per winter). |
| **Validation gate: not passed** | First review source precision and terrain/site representation. If a suitable extraction is established, assess additional early/recent winters and held-out behaviour for the actual 30 cm counts and period changes. Lower error than ERA5 or one extra winter alone is insufficient. The team must review acceptance criteria before bulk application. **Working fallback:** measured Swiss findings and explicitly labelled altitude comparisons, without a modelled snow-risk covariate. A Swiss-only sample cannot estimate country differences. |
| **Until the gate is passed** | No snow variable enters the price model (notebook 07 says so), and the closures test (notebook 08) uses the altitude proxy, labelled as a proxy. |

## 2. One EUR/CHF rate: the fixed factor 1.05

| | |
| --- | --- |
| **Decision** | All Swiss prices are converted with **1 CHF = 1.05 EUR** (variable `CHF_TO_EUR_RATE` in notebook 02.2, `price_day_eur` in all later files). The raw price in the currency of the listing stays in `price_day_raw`. |
| **Why** | It is the rate already used in every notebook and table since the scraping. Switching to the 2025 average of the Frankfurter series (about 1.067 EUR per CHF) would change the 73 Swiss prices by about 1.6 % (1.2 EUR on the mean Swiss price) and would force a re-run of every price result, for a difference that is small against the 11 to 23 EUR gaps between countries. |
| **How it is reported** | The report states the rate and shows the sensitivity check (notebooks 05 and 06: +1.6 % with the 2025 average). Direction: **EUR per CHF**. |

(Earlier on 29 November the assistant had proposed 1.067. It was changed to 1.05 after checking that every table and test already uses 1.05; the one rate that matters is the same one everywhere.)

## 3. Cross-border areas

| | |
| --- | --- |
| **Decision** | One row per Skiresort URL and one country per row, as in `resorts_features.csv`. Areas that belong to two countries are kept once (never counted twice in totals) and are identifiable: five carry `country_memberships` with two countries (Espace San Bernardo, Ischgl/Samnaun, Portes du Soleil, Via Lattea, Zermatt/Cervinia). Two more areas have a different country on the source page than in our table: **Fellhorn/Kanzelwand** (Germany/Austria) and **Kanin/Sella Nevea/Bovec** (Slovenia/Italy). They keep the current country and are flagged in `data/processed/resort_coordinate_verification.csv` (`country_match = False`); no unilateral reassignment. |
| **For the final project** | Country comparisons with and without the seven border/country-mismatch cases have been run in notebook 09 and `price_sensitivity_*.csv`; source country assignments are retained. |

## 4. Areas outside the Alps

| | |
| --- | --- |
| **Decision** | Main analysis set = **269 Alpine areas**. Excluded: 24 areas, of which 18 were outside the Alpine perimeter from the start and 6 were flagged during the review (Hochficht, Abetone, Cimone/Sestola, Lélex-Crozet, Saint-Lary-Soulan, Font-Romeu). The rows stay in the data and are marked `in_alpine_analysis_set = False`, with the reason in `scope_decision` / `alps_review_flag`. |
| **How it is applied** | The models (07: 268 areas, because Aiguille du Midi lacks a verified slope length) and the closures test (08) use the analysis set. The descriptive analysis uses the same set: the price tests (05.3), the price EDA and its map (06), the SQL tables (05, 05.2) and all figures on the slides filter on `in_alpine_analysis_set`, so every number and every map point is in the Alps (29 November; before, the descriptive parts and the map still showed all 293 areas). |

## Where it is applied

- Notebooks: `02.4`, `05`, `05.3`, `06`, `08` (texts), `07` (status line). All were re-run on 29 November.
- `README.md` (decisions table), `docs/integration_log.md`, `docs/ai_log.md`, `docs/data_dictionary.md`.
- Slides: `docs/concept_presentation_script.md`.

## Still open (not decisions of method)

- Lorenzo and Matthias confirm the four decisions above.
- The station-level CERRA-Land handover has been received and reproduced (see below). Further winter checks remain conditional on resolving source precision and reviewing site representation; they are not an instruction to repeat the completed download.
- The overlapping 8/20 lists have now been visually screened: **27 cases**, with three named access corrections applied on 2 December. See [the completed review and dependent-data refresh](location_review_20261202.md). Climate reference sites/elevations and team sign-off remain separate; no ski-base elevation or snow model was certified.

## Completed robustness checks (1 December)

`python src/run_project_checks.py` now checks the 293 stored points against the official 2025 Alpine Convention reference perimeter, without changing inclusion flags. All 269 selected points are inside and the 24 excluded points outside. This adds systematic spatial evidence; it does not certify the resort footprint or snow-model elevation, and preserves the 15 individually reviewed / 254 pending scope labels.

Price comparisons have been rerun without the seven recognised cross-border/country-mismatch cases, at the available 2025 FX factor (1.067201 EUR/CHF), without the two manual prices, without flagged map positions, and with combined exclusions. The working 1.05 factor and source country assignments are unchanged. Scaling, choosing k and clustering are fitted inside each training fold for the new CV results. The positive group association persists; details and intervals are in the saved outputs. These checks are completed and need not be deferred to the final week.

The earlier 29 November gate relied on "better than ERA5 and direction agreement"; this revision states why that is insufficient. Precision/site prerequisites remain working limits: no bulk use or snow-risk label while they are unresolved, and an additional winter alone cannot validate both ten-winter means. The measured fallback remains Swiss-only. The technical source-precision question is recorded as submitted in the existing public project record; no technical resolution is documented here. Private correspondence is excluded from this update.

## New station-level evidence from Matthias (29 November)

The handover ZIP has now been received: all 2,720 daily values and the 20 station comparisons reproduce the reported metrics. It is no longer only a screenshot-based aggregate. See [the verified CERRA-Land station review](cerra_land_2025_station_review.md). CERRA-Land is better at 10 stations, worse at 2 and tied at 8; absolute errors remain large.

**Additional validation prerequisite proposed by this review:** all supplied depths lie on 12.5 cm steps even though retained headers say 24 bits. Check the already cached files' packing parameters and full-array versus point decoding (`python src/audit_cerra_packing.py`) before requesting more winters. The observed lattice is not proof of the documented provider issue's cause. Lower average error than ERA5-Land alone does not establish suitability for 30 cm or 100-day classifications, and two pilot winters alone cannot validate the two 10-winter means. These are refinements for group review, not confirmation of the four proposed decisions above.

If the fallback uses only the current 20 Swiss stations, its measured claims remain Swiss-only: that sample cannot estimate a four-country effect. The separate 24-area model demonstration does not supply a validated substitute country result. No snow-risk variable has been added to the price or closure models by this update.

**Local-check follow-up:** Matthias's terminal now reports identical full-array, point-decoded and saved values at the selected station points for the February–April first fields visible in the screenshot. Those fields use 24-bit `grid_simple` packing with a nominal step near 0.0000305 m. The check found no decoding discrepancy in these fields; it does not prove a cause for the 12.5 cm station-value lattice or certify original source precision. The [support question](cerra_land_provider_question.md) was submitted on 29 November as **SD-133706**, status Open; no provider answer is available yet. The validation gate remains open, with no request to repeat the completed download. A [concrete checkpoint fallback proposal](checkpoint_fallback_proposal.md) is ready for the team to review, without confirming the four decisions on their behalf.
