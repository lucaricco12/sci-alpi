# Group decisions (29 November 2026)

This file is the one place where the four open methodological choices of the project are fixed. Luca asked the AI assistant to decide and document them on 29 November; the assistant followed the recommendations that Matthias wrote on 28 November (`docs/matthias_coordinate_handover.md`) where they were sound. **Status: proposed by Luca and Claude, to be confirmed by Lorenzo and Matthias.** If a decision changes, change it here first and then the files listed under "Where it is applied".

## 1. Snow data for all resorts: CERRA-Land, checked against stations

| | |
| --- | --- |
| **Decision** | The snow indicator for all resorts (SQ1, and the climate-risk variable in the price model) comes from **CERRA-Land** (5.5 km grid, one method for all four countries). Measured station data (MeteoSwiss) are the benchmark against which the model is checked. Matiu et al. (2021) is the literature reference for observed snow trends and is **not** the data source, because its data end in 2019 and some stations need the consent of the data holders. |
| **Why** | In the first complete screening (winter 2025, 20 Swiss stations) CERRA-Land's mean absolute error is 48.1 snow days per winter against 66.2 for ERA5-Land (RMSE 62.8 against 78.1; signed bias +20.7 against +65.5). It is the only option that covers all four countries and the recent period with one method. |
| **Limits that must be stated** | One winter, Switzerland only, numbers transcribed from Matthias's terminal output (`data/processed/cerra_land_2025_reported_screening.csv`); an average error of 48 days is still large. ERA5-Land is not used for resort conclusions (it counts about 54 to 65 snow days too many and does not reproduce the measured loss of 15.4 days per winter). |
| **Gate before extending to all resorts** | Matthias repeats the comparison for further winters (at least one early and one recent winter). **Go** if CERRA-Land again has a lower error than ERA5-Land and reproduces the direction of the measured change at most stations. **Fallback** if not: no modelled snow variable; the climate part is reported from the measured stations (elevation and country, SQ1/SQ2) and the resorts are ranked by elevation only, with the limit stated. These criteria are the assistant's proposal; Matthias may tighten them. |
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
| **For the final project** | Country comparisons are shown with and without the cross-border areas as a sensitivity check (not yet run). |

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
- Matthias runs the additional-winter check for gate 1 and sends the station-level CERRA-Land table (ZIP of `python src/export_cerra_screening.py`).
- Visual check on a map of 8 areas whose stored position is 5 to 7 km from the listed lift access, and of the 20 hand-corrected positions.

## New station-level evidence from Matthias (29 November)

The handover ZIP has now been received: all 2,720 daily values and the 20 station comparisons reproduce the reported metrics. It is no longer only a screenshot-based aggregate. See [the verified CERRA-Land station review](cerra_land_2025_station_review.md). CERRA-Land is better at 10 stations, worse at 2 and tied at 8; absolute errors remain large.

**Additional validation prerequisite proposed by this review:** all supplied depths lie on 12.5 cm steps even though retained headers say 24 bits. Check the already cached files' packing parameters and full-array versus point decoding (`python src/audit_cerra_packing.py`) before requesting more winters. The observed lattice is not proof of the documented provider issue's cause. Lower average error than ERA5-Land alone does not establish suitability for 30 cm or 100-day classifications, and two pilot winters alone cannot validate the two 10-winter means. These are refinements for group review, not confirmation of the four proposed decisions above.

If the fallback uses only the current 20 Swiss stations, its measured claims remain Swiss-only: that sample cannot estimate a four-country effect. The separate 24-area model demonstration does not supply a validated substitute country result. No snow-risk variable has been added to the price or closure models by this update.

**Local-check follow-up:** Matthias's terminal now reports identical full-array, point-decoded and saved values at the selected station points for the February–April first fields visible in the screenshot. Those fields use 24-bit `grid_simple` packing with a nominal step near 0.0000305 m. The check found no decoding discrepancy in these fields; it does not prove a cause for the 12.5 cm station-value lattice or certify original source precision. The [support question](cerra_land_provider_question.md) was submitted on 29 November as **SD-133706**, status Open; no provider answer is available yet. The validation gate remains open, with no request to repeat the completed download. A [concrete checkpoint fallback proposal](checkpoint_fallback_proposal.md) is ready for the team to review, without confirming the four decisions on their behalf.
