# Matthias: snow validation and next steps

> **Completed V2 follow-up — 10 December 2026:** the full 2720-value winter handover is checked. V2 has finer depths but MAE **48.85 days**, versus original **48.05**; no accuracy improvement in this selected winter. See [the current review](cerra_v2_winter_review_20261210.md) and updated video guide. No further bulk download is needed for the final scope. Earlier pending-winter/setup notes below are historical. The complete daily-data importer/updated course ZIP could not be published after the execution environment failed to restart; the current review and derived station-count summaries are available.


## Timeout follow-up — 10 December

Interruptions after about 80 and 100 minutes were reported; the exact errors remain unconfirmed. Start with `python src/cerra_v2_check.py --job-status 2025`, which reads exact saved job states once without submitting, downloading or polling the queue. The preferred `--resume-winter 2025` now returns when a server job is pending, saves the reference and collects ready results on later runs. See [the short-step recovery guide](cerra_v2_recovery_20261210.md). The earlier screenshot showed two cached month files; current progress and the interruption cause still require the account-side output. Scientific conclusions are unchanged.

## Final project / video — 9 December

The presentation is complete. Use [the final handover checklist](final_submission_checklist.md) and [recording guide](final_video_recording.md) for the remaining video/materials work. The saved findings have been consolidated in [the final evidence report](final_project_report.md); a material ZIP can be rebuilt with `python src/build_final_materials.py`.

Copernicus publicly released Version 2 on 4 December. The [received one-day V2 check](cerra_v2_probe_review_20261209.md) now reproduces: 19 nonzero depths have finer values; 0/20 stations change their 30 cm class on that day. The one-field precision prerequisite is passed in this sample; complete-winter accuracy, grid elevation and long-run suitability remain unresolved. The next limited check is `python src/cerra_v2_check.py --download-winter 2025` in the same Codespace. The final video need not wait for it: present measured Swiss findings and separate price models, with the unanswered snow-risk question stated honestly. The old 48.05-day winter MAE remains the original-data result.

## Latest follow-up — 2 December

The initial **27-location visual screening is complete**. Three named source-access corrections are applied, including Monte Bondone's hotel count changing from 6 to 12. The feature table, snow roster, SQLite database, maps and price outputs have been refreshed. [Read the complete review](location_review_20261202.md).

The next snow task is to choose climate reference sites/elevations using these recorded point roles, then test suitable corrected CERRA data once its release is confirmed. No new snow download or support message was submitted. Exact ski-base elevation, full-resort snow risk and team method approval remain open.


**Current continuation, 1 December 2026:** start with [the new progress report](project_progress_20261201.md) and `notebooks/09_project_checks.ipynb`. The technical question is already recorded as submitted; private correspondence is excluded from this update. Six price sensitivities, training-only preprocessing within CV, and the all-point official-perimeter audit are complete. The sections below preserve the earlier validation record; further CERRA winter requests remain conditional on precision and site checks. The 27 unique flagged locations have a prepared review map and checklist, without automatic manual approval.

## Completed on 22 November 2026

The next notebook is `notebooks/03.2_snow_analysis.ipynb`. Run All reads committed results, recalculates the comparison and recreates the figures without downloading data. The optional download switch refreshes model seasons with a cache.

For the short explanation and the measurements-only before/after chart, start with `docs/matthias_simple_explanation.md`. A follow-up location-selection test and its sources are in `docs/snow_method_check.md`. That 40-case sensitivity check is separate from the full 400-case benchmark reported below.

### SQ2: compare like with like

We queried ERA5-Land at each of the 20 MeteoSwiss station coordinates, requesting the station elevation. Both sources use the same 400 station–winter keys, the same dates (1 December–15 April), and the same observation time (06:00 UTC). The threshold is 0.30 m in the model and 30 cm in the measurements. All model hourly seasons were checked for exact timestamps, finite non-negative depth and complete coverage before counting. Returned grid coordinates and response hashes are retained.

The primary validation indicator uses the **06:00 reading**, matching MeteoSwiss `hto000d0`. The resort pilot uses the **daily maximum**; these are different indicators. The station-model table includes both so the effect can be inspected rather than hidden.

| Diagnostic | Result |
| --- | ---: |
| Matched station winters | 400 |
| Mean model minus observed count | +54.21 days/winter |
| Mean absolute error | 56.44 days/winter |
| Root mean squared error | 73.13 days/winter |
| Pooled count correlation (descriptive) | 0.280 |
| Mean observed loss, past minus recent | +15.38 days/winter |
| Mean modelled loss, past minus recent | +0.58 days/winter |
| Correlation of the 20 station-specific changes | -0.186 |
| Nominal Pearson p-value for changes | 0.4316 |
| Stations agreeing on the direction of change | 7/20 |
| Extra model days from daily maximum instead of 06:00 | 0.29 days/winter |
| Model seasons counted as snow-covered every day | 63.2% |
| Measured seasons counted as snow-covered every day | 8.2% |

In this panel, the model counts an average of +54.2 days more than the measurements. The measured past-to-recent loss is 15.4 days per winter, compared with 0.6 in the model. Using the daily maximum instead of the morning reading changes the model count by only 0.29 days on average. Thus the timing difference alone does not account for the measured/model discrepancy in this run. A complete season has 136 or 137 days.

Bias is model minus observation. A positive loss means fewer days in the recent decade. RMSE is in snow days per winter. Correlation describes association and does not establish agreement. A large positive bias cannot be dismissed because correlation is positive. Compare the bias, error, changes and scatterplots together before applying the 100-day rule to model estimates.

The 400 winters repeat 20 stations. We do not treat them as 400 independent stations for significance testing. The change correlation uses one value per station (n=20); its p-value is nominal and assumes independent stations, an approximation given spatial dependence. It is exploratory evidence. These observations are an unhomogenised manual-station subset above 1,000 m; site histories and representativeness must be checked before climate attribution or extrapolation to all four countries and lower-altitude resorts. MeteoSwiss recommends homogeneous series for long-term climate analyses.

### Expanded resort inputs need review before bulk downloading

The source feature file contains 293 rows but 293 distinct source URLs: 0 excess duplicate entries, across 0 URL groups. 5 groups occur under multiple countries. Current row counts are {'AT': 75, 'IT': 74, 'CH': 73, 'FR': 71}; they are not exactly 75 per country after the upstream country corrections.

The current automatic audit preserves all 293 repaired input rows. 20 rows lie outside the broad screening rectangle 43–49° N, 4–17° E. Passing the rectangle does not prove Alpine membership or validate a base-area coordinate. Inspect `snow_resort_input_review_current.csv`; the original 300-row identity-review snapshot remains separate.

The feature and legacy geocoding-cache coordinates differ for 94 uniquely matched row(s); 8 cache matches are unavailable or ambiguous. The cache is joined by a normalised legacy name plus country because it contains no source IDs; it never overwrites the corrected positions. Differences can reflect deliberate repairs. Lift counts are missing in 1 rows. Source prices are missing in 2 rows although their converted-price column has filled values. Missing values are not evidence of zero lifts or observed prices.

### Follow-up implementation and remaining work

The follow-up source review, deduplicated candidate roster, alternative-model screening and Copernicus request plan are now implemented. See [the expansion status](snow_expansion_status.md) for the current counts and limits. The remaining steps below are conditional on a suitable snow indicator and reviewed sites.

1. Review the matched validation and decide whether raw ERA5-Land counts are suitable for the research question. Open-Meteo explicitly warns about overestimated ERA5-Land snow depth and limited spatial resolution. Do not subtract the aggregate validation bias from every resort as a universal correction. A calibrated method would need independent or held-out evaluation.
2. The implemented climate roster uses the source URL as its unique key, places cross-border systems in a separate category and excludes 18 reviewed non-Alpine areas. Finish checking the remaining locations and their elevation basis. Deduplicate ski areas for overall climate summaries. Cross-border areas need a separate category or exclusion from country-specific comparisons unless explicitly modelled as distinct gateways. Preserve their separate price-market records for later pricing analysis if needed.
3. After inputs and indicator are agreed, download the 20 study winters for each approved location. A 300-row file is not yet a 300-area climate sample. Keep rate limits, cache responses, check completeness and publish `snow_winters.csv` only when every approved resort has all 20 winters. The existing `03_snow_pilot.ipynb` supports an approved `data/raw/resorts_full_input.csv`, but that input has not been created from unreviewed coordinates.
4. Create the full-sample period-change chart, country/elevation comparison and map. For SQ1 use one period difference per unique resort, inspect country/elevation coverage, and use ANOVA/regression only after checking sample quality and assumptions. The 10-location pilot is descriptive and cannot establish country-wide conclusions.
5. Hand over the validated snow table, source decisions, figures and limitations for Luca's price/affordability/closure joins and the final slides.

### Outputs

- `station_model_winters.csv`: 400 validated model seasons, with 06:00 and daily-maximum counts, returned grid points, request URLs and response SHA-256 hashes.
- `snow_station_validation.csv`: one-to-one joined measured/model station winters and count errors.
- `snow_validation_metrics.csv`: bias, MAE, RMSE, descriptive r, saturation and daily-maximum sensitivity by period.
- `snow_station_changes.csv`: the two period means and their differences for each station.
- `snow_validation_trend_metrics.csv`: n=20 station-change diagnostics, including the nominal p-value.
- `snow_resort_input_review_current.csv`: review flags for the repaired feature-file rows; the original identity-review snapshot is preserved.
- `docs/figures/`: count-agreement figure, station-change figure, station/grid map and explicitly labelled original-pilot chart.

### Reproduce

From the repository root, install `requirements.txt`, open `notebooks/03.2_snow_analysis.ipynb`, select the Python environment and Run All. The added notebook defaults to the saved tables. To refresh all missing raw station-model seasons: `python src/snow_validation.py --download`. API calls start at most once every 0.6 seconds across three workers, and a 429 response stops the batch; successful caches remain reusable. Existing published model tables are preserved if any season fails. API HTTP failures are not converted into zero snow days.

### Sources

- Open-Meteo Historical Weather API, hourly `snow_depth`, `models=era5_land`, UTC, land cell selection: https://open-meteo.com/en/docs/historical-weather-api (accessed 22 November 2026). ECMWF/Copernicus ERA5-Land via Open-Meteo, CC BY 4.0. The grid coordinates can differ from the requested station location; the map shows this explicitly.
- MeteoSwiss manual precipitation/snow network: https://opendatadocs.meteoswiss.ch/a-data-groundbased/a5-manual-precipitation-stations. Parameter metadata specifies `hto000d0` as morning snow depth at 06:00 UTC, in centimetres: https://data.geo.admin.ch/ch.meteoschweiz.ogd-nime/ogd-nime_meta_parameters.csv. The existing 400-row observation panel was retained and rechecked for complete seasons.
- Natural Earth country boundaries, public domain: https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_admin_0_countries.geojson. A seven-country subset is committed for offline map reproduction. Terms: https://www.naturalearthdata.com/about/terms-of-use/.
