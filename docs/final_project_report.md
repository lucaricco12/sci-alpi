# Final evidence and interpretation — 11 December 2026

Climate Change, Snow Economics, and Ski Pass Pricing across the Alps. Group 4, verified from the course registration list. Team: Luca, Lorenzo and Matthias Gander. Repository: https://github.com/lucaricco12/sci-alpi

## Question and final scope

We asked how natural snow reliability changed, whether change differs by elevation and country, and whether pass prices reflect climate risk after accounting for resort characteristics. The checked project answers part of this question: measured change at selected Swiss stations, the limitations of modelled snow, resort-price differences, a wage-based affordability comparison and an exploratory Italian closure comparison. It does not establish a four-country climate effect or a climate-risk price premium. Those omissions are results of the data-quality checks, not evidence of zero effects.

## Data and methods

There are 293 retained resort records; 269 selected Alpine areas enter price descriptions. The complete-feature price sample is 268: Aiguille du Midi lacks verified slope/lift information. Sources include Skiresort listings, OSM locations and hotel tags, Eurostat, ECB/Frankfurter, MeteoSwiss and Legambiente. SQL joins use stable resort IDs; the SQLite snapshot has passed integrity and CSV/coordinate agreement checks. Source URLs and limitations are in `docs/data_dictionary.md`, the integration log and source receipts.

The measured snow indicator counts days with **ground depth at least 30 cm**, using 06 UTC readings from 1 December to 15 April. It is not fresh snowfall, a whole-year count or the classical 100-day rule over the complete ski season. A winter is labelled by its ending year. We compare the station's ten-winter means for 1986–1995 and 2016–2025, then average stations equally. There are 400 complete station-winters at 20 selected Swiss stations (1028–2691 m).

## Measured snow findings

| group | n_stations | past_days | recent_days | lost_days |
| --- | --- | --- | --- | --- |
| All 20 stations | 20 | 78.34 | 62.96 | 15.38 |
| Below 1500 m | 11 | 55.33 | 33.07 | 22.25 |
| At least 1500 m | 9 | 106.47 | 99.49 | 6.98 |

The average loss is 15.38 qualifying days per winter. Lower stations in this sample lost more days. The stations are selected, Swiss only and not a random Alpine sample. Elevation groups also differ in location and other characteristics; the table does not isolate a causal elevation effect. Country snow differences remain untested.

## Model quality: why no all-resort risk result is reported

The ERA5-Land check over the 400 station-winters overcounts by about 54 days on average and misses the observed decline (0.58 versus 15.38 days). This rules out using that extraction uncritically for the proposed resort-risk calculation.

A **separate one-winter check** for winter ending 2025 compares both models with the same 20 stations. Original CERRA-Land bias is +20.65 days, mean absolute error 48.05 and RMSE 62.79; ERA5-Land bias is +65.50, MAE 66.20 and RMSE 78.11. Lower bias can coexist with large station errors because positive and negative errors cancel. All 2720 extracted original CERRA daily depths lie on 12.5 cm steps, including files encoded at 24 bits. Encoding capacity alone cannot prove source precision. Grid-cell elevation and point representation remain unresolved.

Copernicus publicly released **Version 2 on 4 December** for May 2021–July 2025. Its form states that requests without `"version": "2"` still return Version 1. The new form, constraints and public notice are saved separately with hashes. `src/cerra_v2_check.py` keeps new requests and caches separate and publishes no risk classes. Even a successful one-day or one-winter check would not validate the twenty-winter trend.

The complete Version 2 winter handover was received and checked on 10 December: 2720 daily values, the same 20 Swiss stations, 136 days at 06 UTC. Hashes, explicit-version selections, header receipts, unchanged grid points, seasonal counts and reported metrics reproduce. The new V2 bias is +21.65 days, MAE 48.85 and RMSE 63.29. MAE rises by 0.80 days from the original 48.05; two stations improve, five worsen and thirteen tie. These are descriptive results for one selected winter, not proof that V2 is generally worse.

| model | bias_days | mae_days | rmse_days | n_stations |
| --- | --- | --- | --- | --- |
| cerra_land_v1 | 20.65 | 48.05 | 62.79 | 20 |
| cerra_land_v2 | 21.65 | 48.85 | 63.29 | 20 |
| era5_land | 65.5 | 66.2 | 78.11 | 20 |

All 2570 nonzero new depths are finer than the original 12.5 cm steps, and every original depth equals the new depth rounded to those steps. Twenty station-days change their 30 cm classification, all becoming qualifying days. Finer numbers have therefore not solved the accuracy problem in this comparison. The received ZIP contains CSVs and reported GRIB inspection/hash receipts, not binary GRIB for a fresh independent decode. Grid elevation, terrain representation and historical trend validity remain unverified. No further bulk download is needed for the final measured-station and separate-price scope. See `docs/cerra_v2_winter_review_20261210.md`; the original results are retained alongside V2.

## Prices and grouping

| country | size | mean | median |
| --- | --- | --- | --- |
| AT | 74 | 72.44 | 73.0 |
| CH | 73 | 72.74 | 70.35 |
| FR | 53 | 51.03 | 46.0 |
| IT | 69 | 61.66 | 62.0 |

Prices are one season's listed adult day-pass prices, converted using 1 CHF = 1.05 EUR. National price levels use the 2024 Eurostat index. The raw-price country ANOVA uses all 269 selected prices: F = 36.20, p = 1.22e-19, eta squared = 0.291. About 29.1% of the **observed raw-price variance in this sample** lies between country means. This does not prove why countries differ or that wages cause the price gap. ANOVA on the 268 complete-feature cases is a different sample and gives a slightly different percentage.

K-means uses summit height, vertical drop, rating, slope length, lift count and tagged four/five-star hotels within 10 km. Each feature is standardised. We compare 2–6 groups, exclude groups smaller than 15 and select the eligible solution with the best silhouette score, using 50 starts. Two groups are selected. This is a combined size/prestige proxy, not an official reputation ranking. Neither price nor snow enters the clustering. Hotel tags are incomplete, may contain duplicate OSM objects, and do not measure all luxury accommodation.

The outcome is log(price in EUR / (national price-level index / 100)). M0 guesses the training mean of this log outcome; M1 uses country; M2 uses group, base elevation and distance to the nearest feeder city; M3 adds country to M2. The model has **no validated snow-risk variable**.

| model | n | r_squared_log_relative | adjusted_r_squared_log_relative | cv_rmse_eur |
| --- | --- | --- | --- | --- |
| M0 | 268 | -0.000 | -0.000 | 19.240 |
| M1 | 268 | 0.444 | 0.437 | 13.576 |
| M2 | 268 | 0.356 | 0.349 | 15.317 |
| M3 | 268 | 0.580 | 0.571 | 11.970 |

R-squared and adjusted R-squared refer to full-sample **log relative prices**, not raw euro prices. Cross-validated RMSE is in EUR: each resort is predicted once while held out. In the stricter check the scaler, group-count selection, clusters and regression are all fitted using the training fold only. M2's larger-group association is +27.55%; M3's is +26.17%. These percentages are conditional associations, not percentage points of explained variance and not a causal prestige premium. M3's prediction RMSE is EUR 11.97 versus EUR 19.24 for M0. These are root-mean-square errors, not average absolute errors.

Six documented sensitivity scenarios cover border/country cases, FX, manual prices, location flags and combined exclusions. The larger-group association remains positive; with country included it ranges roughly +24% to +29.5%. Different exclusion samples must not be ranked merely by their RMSE. Random folds do not establish next-season or new-country prediction performance; exponentiating a log prediction is not guaranteed to produce the arithmetic mean euro price.

## Affordability

| Origin / destination | CH | AT | FR | IT |
| --- | --- | --- | --- | --- |
| CH | 1.56 | 1.55 | 1.09 | 1.32 |
| AT | 3.02 | 3.01 | 2.12 | 2.56 |
| FR | 3.96 | 3.94 | 2.78 | 3.35 |
| IT | 4.61 | 4.59 | 3.23 | 3.91 |

Rows identify whose earnings count; columns identify where the pass is bought. Entries are hours of the origin country's earnings proxy needed for the mean destination pass. For example, the Italian proxy needs 4.61 hours for the mean Swiss pass, while the Swiss proxy needs 1.32 hours for the mean Italian pass. Annual Eurostat net earnings are divided by **1760 assumed hours**. Available earnings years differ: CH 2023, others 2025. This is a national index, not an individual's affordability or a total trip budget; travel, hotels and equipment are excluded.

## Italian closures

The main exploratory table compares **68/116 closed Alpine facilities** below a 1500 m midpoint proxy (58.6%) with **6/69 operating areas** (8.7%). The chi-squared p-value is about 2.0e-11; the odds ratio is 14.875 (approximate 95% interval 5.96–37.15). Odds are not probabilities: do not call this a fifteen-times closure probability. Closed facilities and operating ski areas are different units. Other altitude definitions can weaken or reverse the association. The result does not show that climate change caused the closures, and altitude is not a validated snow-risk class.

## Conclusion and remaining hand-in work

Measured snow-cover days declined at the selected Swiss stations, especially the lower group. Resort prices are associated with country and the combined size/prestige group. The cross-border affordability index differs markedly by earnings origin. The closure comparison is exploratory and sensitive to its definitions. The originally proposed snow-risk price question remains unanswered because a trustworthy common resort-level snow variable has not been established.

The supplied materials support the documented limited scope without another bulk snow download. The user has deferred video work. The course excerpt supplied on 11 December confirms 15 minutes (three students x five minutes), MP4 + materials ZIP + presentation PDF, AI reflection in slides and video, and a mandatory evidence appendix with screenshots/code snippets. The eight-page `docs/assessment_appendix_group_4.pdf` is prepared for attachment to the actual final deck; it does not certify that deck or award marks. Deadline, numeric upload cap, any webcam rule and the full technical-project scoring grid were not supplied. Historical internal/concept dates are not newly verified deadlines. Everyone must record their contribution when ready. Group confirmation of the working scope, currency, border and inclusion choices remains open; see `docs/next_group_meeting_20261211.md`.

Notebook 05.2 has now been executed against a real disposable PostgreSQL 17 server: 19 code cells, nine loaded tables and nine query result sets passed their CSV/SQLite checks. The execution used sequential in-process IPython, not an external Jupyter kernel. Source/code/result hashes and actual outputs are retained; the builder verifies them offline. The server was stopped afterwards. This is execution evidence, not a deployed service or proof that bonus points are awarded. See `docs/postgresql_execution_20261211.md`.

## AI reflection and reproducibility

Claude, Gemini Notebook, GitHub Copilot and ChatGPT/Codex assisted the documented design, collection, code, repairs, checks and explanations. Advantages included quicker routine code/debugging; disadvantages included plausible but incorrect sources/values. The wrong Eurostat table, invented quota-filling rows and a non-source-based hotel feature were corrected through source audits and rebuilt data. Tests alone had not caught all these failures. AI did not solve resort snow validity. The dated log and `docs/ai_reflection_for_slides.md` provide the required tools/tasks, benefits, drawbacks and failures for the main slides and spoken video. The group must understand and justify the work it presents.

`final_project_evidence.json` records values, input hashes and software versions. `src/build_final_materials.py` rebuilds this report and the handover ZIP without API calls. The ZIP excludes credentials, raw provider queues, private correspondence and video files. See `docs/final_submission_checklist.md` for the evidence index, `docs/final_video_recording.md` for the recording plan and `docs/cerra_v2_update_20261209.md` for the exact new request.
