# Project progress: completed saved-data checks

> **Current closeout, 11 December:** Group 4. Full V2 winter MAE 48.85 versus original 48.05; real PostgreSQL notebook execution is recorded. The dated checks below remain history; current scope/decisions are in `final_project_report.md` and `next_group_meeting_20261211.md`. Video is deferred.

1 December checks; location-review follow-up on 2 December 2026. Read this first, then open `notebooks/09_project_checks.ipynb` and choose **Run All**. It needs no account, credential or API download. Run from the terminal with `python src/run_project_checks.py`.

## What was completed

### 1. All 293 resort points checked against a sourced Alpine perimeter

The official 2025 Alpine Convention reference layer is bundled with a source URL, retrieval date, licence and SHA-256 receipt. **All 269 selected points are inside it, and all 24 excluded points are outside it.** Sample inclusion and country assignments are preserved. The 2 December follow-up corrects three source access positions; see [the location review](location_review_20261202.md).

This is an independent, coordinate-based reference check for each entry. The perimeter is administrative and a point is not the full resort footprint; the previous **15 individually reviewed / 254 pending** scope labels are preserved. The existing source-listed access references agree with the perimeter classification too. This closes the missing systematic perimeter check, while retaining the limits of point locations.

### 2. A practical map and review register

Open [the standalone location-review map](resort_location_review.html) after downloading the HTML, or serve the repository locally. Its default outlines, boundary, points and lines work offline. Click a coloured point to see the source-page link and review status. Black points are retained listed lift-access references; lines connect them to the stored positions. The access reference was selected in the original source audit; it is not necessarily a new nearest-point search over every access point.

The 8 distance-review cases and 20 hand-corrected cases overlap at **Lagorai/Passo Brocon**, so they are **27 unique areas**, not 28. Their row-by-row checklist is `data/processed/resort_visual_review.csv`. The map contains both review layers and the overlapping area appears in both. All 27 original positions have now been visually screened by the assistant against OpenStreetMap; source access pages were re-read. Three positions were corrected. Original summit, glacier, village and feeder-access roles remain explicit; this does not certify ski-base elevation or team approval. See [the dated review](location_review_20261202.md).

The existing checkpoint map has also been fixed: its main resort layer now uses **269 selected areas**, matching the price analysis, rather than the earlier 275 candidates that included six excluded locations. The full roster is retained, the 24-point unvalidated model demonstration is still labelled, and closure points remain approximate municipality locations.

### 3. Six price robustness checks with complete prediction evaluation

M2 compares groups while including base elevation and distance. M3 also includes country. Prices are adjusted by the 2024 national price-level index before taking logs. The group is a combined size/prestige description, not a direct reputation score or a climate-risk category.

| Check | Model cases | M2 group difference | M3 group difference | M2 CV error EUR | M3 CV error EUR |
| --- | --- | --- | --- | --- | --- |
| Current sample | 268 | +27.6% | +26.2% | 15.32 | 11.97 |
| Exclude 7 border/country cases | 261 | +24.0% | +24.3% | 15.27 | 11.87 |
| Use saved 2025 average FX | 268 | +27.4% | +26.2% | 15.13 | 12.05 |
| Exclude 2 manual prices | 266 | +27.4% | +26.1% | 15.86 | 12.30 |
| Exclude flagged map positions | 244 | +31.3% | +29.5% | 15.11 | 11.80 |
| Combined exclusions | 236 | +26.1% | +26.9% | 14.91 | 11.48 |

All full-sample scenario fits select two groups using the original silhouette/minimum-size rule. The positive size/prestige-group association persists across these checks, but its magnitude varies. The groups are refitted for each scenario and may change composition. These are sensitivity descriptions, not causal effects or a snow-risk premium.

**Stricter cross-validation:** each training fold now fits its own scaler, selects k, fits groups, and fits the price regression; held-out resorts are then assigned using that training fit. No held-out price is used for fitting. Fold means, group counts and every held-out prediction are saved. On the current sample, M2 RMSE is **EUR 15.32**, M3 **EUR 11.97**, versus **EUR 19.24** for the mean-log-relative-price baseline. The earlier notebook-07 values remain labelled as its conditional regression CV; they were not silently overwritten.

Different exclusion checks use different samples: do not choose a preferred scenario merely because its RMSE is smaller. Compare models on the same scenario. Random folds do not prove future-season or new-country performance. Exponentiating a log prediction is not guaranteed to recover an arithmetic mean euro price.

The FX alternative is **1 CHF = 1.067201 EUR**, calculated as the reciprocal of average CHF/EUR over 255 saved daily observations (2025-01-02 to 2025-12-31). The working conversion stays 1.05. Source-price exclusions are Alta Badia and Galtuer/Silvapark; those two manual entries remain flagged, not independently verified by this check.

![Price robustness checks](figures/price_sensitivity_checks.png)

## Snow evidence retained and reproduced

The 400 station-winter input records were rechecked and reproduce the existing summary: **78.34 to 62.96 qualifying days per winter, a loss of 15.38 days**, at 20 selected Swiss stations. The lower/higher losses remain about 22.25 and 6.98 days. Country differences cannot be inferred from this Swiss sample.

The CERRA handover still reproduces all **2,720 daily values and 20 station comparisons for winter 2025**. MAE remains 48.05 days versus ERA5-Land's 66.20. The coarse-depth flag is **True**. No precision cause, grid-elevation match, additional winter, resort risk class or climate-risk price effect was established by this update. The report generator now links to the support record instead of falsely saying the question was never sent.

## Copernicus: the technical question is already recorded as submitted

The existing public [technical record](cerra_land_provider_question.md) already records submission of the source-precision question. A technical resolution has not been added to the repository. The reproducible request and public diagnostics remain available. Private follow-up correspondence and new ticket details are excluded from this public update. No new support message or CDS request is submitted by this workflow.

## What remains before an all-resort snow analysis

1. Use the completed 27-area visual screening and named access references to select defensible climate points/elevations. Summit, village and feeder-access coordinates are not interchangeable. Proximity does not certify ski-base elevation.
2. Obtain and assess the provider's precision explanation and review the model terrain/site mismatch. Lower error than ERA5 alone is insufficient.
3. If the source and extraction are suitable, test additional early/recent winters and held-out behaviour before deciding whether decade changes or threshold risk classes are defensible.
4. Confirm proposed method choices with the team. Until validated snow risk exists, retain the Swiss measured findings, separate price models and explicitly labelled altitude comparisons. The climate-risk price question stays open.
5. Integrate the checked outputs into the final report, slides/video and course submission. Check the official course deadline; a repository plan is not submission confirmation.

## Reproducible outputs

Verification of this update: **145 tests passed, plus 12 subtests**. The 10 original-checkpoint and four new-notebook code cells were evaluated sequentially in IPython with HTTP disabled. A separate Jupyter kernel could not bind sockets in this executor; this does not claim a Codespaces frontend/transport test. The standalone map has bundled assets and syntactically checked JavaScript; browser screenshot verification was unavailable locally. Static figures were inspected. These are the verification results for the 1 December update, not tests automatically rerun by this report command.

- `resort_scope_reference_audit.csv`: all 293 point/reference results with original flags preserved.
- `resort_visual_review.csv`: 27 unique historical cases, with completed assistant screening, point roles and source references.
- `price_sensitivity_models.csv`, `price_sensitivity_coefficients.csv`: all six checks, with full-sample coefficients and HC3 intervals.
- `price_sensitivity_fold_audit.csv`, `price_sensitivity_heldout_predictions.csv`: fold-level training audit and held-out predictions.
- `price_sensitivity_country_anova.csv`: raw-EUR country comparisons for each complete-feature scenario; the 269-price-row ANOVA is separately retained in `price_sensitivity_status.json`.
- `project_progress_status.json`: completed work and unresolved gates, without unsupported completion claims.
- `project_checks_environment.txt`: versions used to reproduce this update.

The feature table and matching snow roster include the three sourced coordinate corrections and their dependent distance/hotel updates. The database can be rebuilt from the current inputs; group-approval status is preserved. Historical source/validation inputs remain unchanged. The new analyses use existing data plus one attributed public boundary layer. Source: Eurac Research & Permanent Secretariat of the Alpine Convention (2025), [Alpine Convention perimeter](https://doi.org/10.48784/VK93-8P54), CC BY 4.0. Technical reference: [scikit-learn on training-only preprocessing](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage).


**2 December verification:** 150 tests and 12 subtests passed; 71 code cells in six notebooks evaluated offline. See `data/config/location_review_verification_20261202.json`.
