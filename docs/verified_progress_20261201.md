> **Update, 2 December 2026:** The full tested implementation has now been published to [main, commit 9f8d026](https://github.com/lucaricco12/sci-alpi/commit/9f8d0261af9a458b0943b01bea8eeb04e3cca811). Start with the [current project report](https://github.com/lucaricco12/sci-alpi/blob/main/docs/project_progress_20261201.md) and [notebook 09](https://github.com/lucaricco12/sci-alpi/blob/main/notebooks/09_project_checks.ipynb). The workspace/publication blocker described in the snapshot below is resolved. Its scientific limitations remain applicable.

# Verified project progress — 1 December 2026

## Publication status

The work below was implemented and checked in an isolated local checkout based on main commit `a7eeb2a226f8be4a6c1bbc658eb81950d1f2eeee`. The execution workspace disconnected before the full update could be committed to GitHub.

**This recovery branch publishes this report only. The new scripts, notebooks, derived tables and maps are not yet published. Main is unchanged by this report.** Do not try to run the new commands from this branch until the implementation is recovered and published.

The local update contains 40 staged files. Its verified expected Git tree is `060ea99f8f2e66febe0ed12e65329448d5024085`. Publication should resume from the saved manifest after the workspace reconnects, checking main for concurrent changes first.

## What was completed and verified locally

### 1. Official reference check for the study area

An independent geographic check used the official **Alpine Convention perimeter, Version 2025**. All 269 currently selected resort positions fall inside this reference; all 24 excluded positions fall outside. Retained listed access points give the same inside/outside result. No mismatch was flagged by this particular check.

This checks a stored point against an administrative reference polygon. It does not verify the full resort footprint, exact ski-base altitude, or the group's final scope decisions.

Source: Eurac Research & Permanent Secretariat of the Alpine Convention (2025), *Alpine Convention perimeter*, Version 2025, [DOI 10.48784/VK93-8P54](https://doi.org/10.48784/VK93-8P54), CC BY 4.0. The raw WFS response and a source receipt with its hash were retained in the local update.

### 2. A review map for the flagged positions

The eight distance-flagged areas and 20 manually corrected positions form **27 unique areas**: Lagorai / Passo Brocon belongs to both lists.

A standalone HTML map was prepared with the stored position, the retained listed access reference, a connecting line, source links and a review action for each area. It embeds its scripts, styles and reference outlines, so its default view does not require an external map service.

**All 27 manual reviews remain pending.** Agreement with a perimeter or an access point does not establish an exact representative elevation. No automatic check was recorded as a human approval.

### 3. Six price robustness checks

The original price results were preserved. A separate analysis re-fits the grouping and price models under six scenarios.

- The current selected sample has 269 areas; Aiguille du Midi lacks verified slope/lift information, leaving **268 complete cases**.
- Groups use six size/prestige indicators: summit height, vertical drop, rating, slope length, lift count, and nearby four-/five-star hotel count. Price is not a grouping input.
- Each full-sample scenario tests two to six groups using silhouette score and 50 starts; all six select two groups.
- Prices are modelled on the logarithm of EUR price adjusted using the retained 2024 price-level indices.
- Model M2 uses group, base elevation and distance to the nearest city. M3 additionally includes country.
- The new five-fold prediction check fits scaling, group selection, grouping and regression only on each training fold, then predicts the held-out resorts. The older saved notebook results remain separate.

| Scenario | Areas | M2 large/prestigious group association | M3 association, including country | M2 prediction RMSE, EUR | M3 prediction RMSE, EUR |
| --- | ---: | ---: | ---: | ---: | ---: |
| Current sample | 268 | +27.5% | +26.2% | 15.32 | 11.97 |
| Exclude seven border/country-mismatch areas | 261 | +24.0% | +24.3% | 15.27 | 11.87 |
| Use available 2025 average FX series | 268 | +27.4% | +26.2% | 15.13 | 12.05 |
| Exclude two manually entered prices | 266 | +27.4% | +26.1% | 15.88 | 12.31 |
| Exclude flagged map positions in the model sample | 244 | +31.3% | +29.5% | 15.11 | 11.80 |
| Combine the three exclusions | 236 | +26.1% | +26.9% | 14.91 | 11.48 |

The current-sample mean-log-relative-price baseline has prediction RMSE **EUR 19.24**. These are prediction errors, not percentages of price variation explained.

The positive group association survives these particular checks. It does **not** establish that prestige causes higher prices, or test a climate-risk premium. The group definition is re-fitted in each scenario, so coefficients do not compare a fixed set of resorts across all rows. Compare models within a row rather than ranking scenarios with different samples by prediction error.

The FX scenario uses **1.0672005738609516 EUR per CHF**, defined as the reciprocal of the mean CHF-per-EUR rate from 255 retained observations dated 2 January–31 December 2025. The existing working factor of 1.05 is preserved. The two manual prices remain unverified: Alta Badia, EUR 74; Galtür–Silvapark, EUR 56.50.

Cross-validation uses random resort folds, not future-season or geographic holdouts. Transforming log-price predictions back into EUR without a smearing adjustment does not guarantee predictions of the arithmetic mean price. No snow variable is included.

### 4. Consistent checkpoint map

The older snow checkpoint map still selected 275 candidate resorts. Its local update now uses the same **269 selected areas** as the main analysis and prevents model-reference points from adding excluded resorts back.

The separate 24-area model demonstration is still labelled unvalidated. Approximate closure locations remain municipality-level reference points. Neither layer supplies validated resort snow risk.

### 5. A saved-data rerun workflow

The local update contains a single runner, `src/run_project_checks.py`, and an executed notebook, `notebooks/09_project_checks.ipynb`, which rebuild the source-reference checks, price scenarios, maps and progress report using saved inputs.

These use no CDS account, token or new snow download. They are **not available on this recovery branch yet**.

The workflow also recomputes the station-period summaries from 400 saved station-winter observations and compares them with the existing summaries. The original feature table, snow roster, observed inputs, earlier SQ3 results and database were checked unchanged in the staged update.

## What the snow results currently support

The measured Swiss result and the one-winter model check answer different questions:

| Evidence | Verified result | What it supports |
| --- | --- | --- |
| 20 Swiss stations, two sets of ten winters | Mean days with at least 30 cm fell from 78.34 to 62.96: **15.38 fewer days** | Change in this selected Swiss station sample |
| Eleven stations below 1,500 m | Mean loss **22.25 days** | Descriptive elevation pattern in the selected sample |
| Nine stations at or above 1,500 m | Mean loss **6.98 days** | Descriptive elevation pattern in the selected sample |
| CERRA-Land, winter 2025, 20 stations | Bias **+20.65**, MAE **48.05**, RMSE **62.79 days** | Completed one-winter model-quality check |
| ERA5-Land, same winter/stations | Bias **+65.50**, MAE **66.20**, RMSE **78.11 days** | Comparison benchmark for that winter |

The snow-day window is 1 December–15 April, with the selected 06 UTC reading and a 30 cm threshold. The 2025 model comparison contains **20 × 136 = 2,720 station-days**. CERRA performs better at ten stations, worse at two, and ties at eight.

All supplied CERRA depths occupy 18 values on 12.5 cm steps. The retained local packing checks found no full-array/point/saved-value discrepancy in the inspected fields. This does not resolve original source precision or grid-elevation/site representation. A fine encoding step alone cannot demonstrate fine original precision.

The existing public [technical support record](cerra_land_provider_question.md) already documents a submitted question. This report adds no private follow-up correspondence, case details or account information. It does not claim to have received a provider resolution.

**Full 269-resort snow risk, cross-country climate effects and a climate-risk price premium remain unvalidated or untested.** Do not subtract an average bias from each resort, tune the threshold to improve agreement, or regard a smaller error than ERA5-Land as sufficient validation. Extra pilot winters alone cannot validate two ten-winter means.

The measured Swiss analysis remains a usable fallback for Swiss climate findings. Elevation-only resort comparisons must be labelled as proxies. A Swiss-only sample cannot estimate a four-country snow effect.

## Verification already completed

- **145 tests and 12 subtests passed**, including training-only scaling/grouping, unchanged held-out predictions when only held-out prices change, geographic joins, source integrity, FX date filtering and consistent map membership.
- **14 code cells** across the checkpoint and new progress notebooks executed sequentially with HTTP access blocked.
- Notebook execution used an in-process IPython harness because the executor could not bind the sockets needed by a separate Jupyter kernel. A live Jupyter frontend/transport was not tested.
- Inline map JavaScript passed syntax checks; no external script or stylesheet dependencies were found. A headless browser could not start because its browser binary was missing, so interactive browser behaviour was not independently verified.
- The static price and checkpoint map figures were visually inspected.
- Source-data preservation and staged whitespace checks passed.

These checks establish reproducibility and implementation behaviour within their stated scope. They do not establish snow-model accuracy.

## Remaining actions

1. Reconnect the execution workspace, recover the staged files and publication manifest, recheck the latest main branch, and publish the tested implementation.
2. Review the 27 flagged areas visually with their source context. Record the judgement and representative elevation rather than accepting the automatic point checks as approval.
3. Confirm the proposed group decisions with Lorenzo and Matthias. The sensitivity results now inform those decisions; this report does not approve them on anyone's behalf.
4. Resolve the snow precision and grid/site questions before extending the model to all resorts. Keep the completed one-winter comparison and measured Swiss findings available for presentation.
5. Once the implementation is published, pull main and run the new notebook. Until then, use the currently published notebooks and this report; do not assume the new files are present.

Prepared with ChatGPT/Codex. Results were computed locally before the workspace interruption; this recovery document was assembled from the retained verification record. New private support correspondence was excluded following publication review.
