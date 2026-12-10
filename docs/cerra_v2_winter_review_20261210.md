# Complete V2 winter checked: finer depths, no improvement in snow-day error

10 December 2026. Matthias supplied `v2_winter_2025.zip` after collecting all five monthly results. The received archive contains **2720 station-days: 20 Swiss stations × 136 days**, from 1 December 2024 through 15 April 2025 at 06 UTC. All monthly selections explicitly request Version 2. The assistant submitted no authenticated CDS request and accessed no private account.

## Result

The indicator counts days with **at least 30 cm of snow on the ground**. These errors compare each model's seasonal count with the measured station count, in days rather than centimetres. The same 20 stations are weighted equally.

| Extraction | Bias, days | Mean absolute error, days | RMSE, days |
| --- | ---: | ---: | ---: |
| CERRA-Land original / V1 | +20.65 | 48.05 | 62.79 |
| CERRA-Land V2 | +21.65 | 48.85 | 63.29 |
| ERA5-Land, same winter | +65.50 | 66.20 | 78.11 |

V2's mean absolute error increases by **0.80 days**. Two station errors improve, five worsen and thirteen tie. This is a descriptive result for this selected Swiss winter, not statistical proof that V2 is generally worse. V2 still has lower error than the retained ERA5-Land extraction, but around 49 days is large within a 136-day window. Signed bias can conceal overcounts and undercounts that cancel.

## Precision versus accuracy

All 2570 nonzero V2 daily depths are finer than the old 12.5 cm steps; 150 depths are zero. Every original depth equals V2 rounded to the nearest 12.5 cm in this received sample. That is consistent with coarse rounding of the original values, but does not reconstruct the provider's production pipeline or establish the cause of all errors.

Twenty of 2720 station-days change sides of the 30 cm cutoff; all become qualifying days. This adds one model day per station on average and increases signed bias by one day. The largest version depth difference is 6.24 cm. A difference between versions is not an error against measured daily depth: the reference panel used here contains seasonal measured counts.

For example, Bivio rises from 74 to 79 model days versus 70 measured; Disentis from 118 to 124 versus 11 measured. Those large discrepancies remain despite finer numeric values. Grid-cell height, terrain and site representation remain unverified; their contribution has not been isolated or proven as the cause.

## Verification and provenance

Before the workspace interruption, the full received ZIP was read directly. All eight member hashes matched its manifest; all five exact V2 requests, 136 unique field timestamps/header receipts, 2720 unique station/date keys and unchanged grid locations were checked. Station-day counts were recomputed from daily depths, joined to the retained measured and same-winter ERA5 references, and reproduced the received station comparison and all reported metrics.

Source ZIP SHA-256: `0d9cbac16b3cba6c353690036cb043c08ec17ded1ac93243ed7b153920bf459b`.

The ZIP contains CSVs and **reported** GRIB inspection/hash receipts, not binary GRIB for a fresh independent decode. Hash agreement establishes internal consistency, not a digitally authenticated provider response. The original GRIB caches remain in Matthias's Codespace. No grid-elevation certification or early/recent model-trend validation follows.

The station counts and recomputed aggregate errors are retained publicly in `data/processed/cerra_land_v2_2025_station_counts.csv` and `cerra_land_v2_2025_metrics.csv`. These are derived summary tables, not replacements for the received daily CSV bytes. For each row, error = model days minus measured days; bias is mean(error), MAE is mean(abs(error)) and RMSE is sqrt(mean(error squared)). The 20 published rows independently reproduce the version metrics above. The original measured, price and V1 tables are preserved.

The prepared full daily importer/processed-member integration and rebuilt handover ZIP could not be published after the execution environment failed to restart. This commit preserves the checked findings, summary counts and current video text; it does not claim that full daily integration or the updated course ZIP is available. The received source ZIP remains the source handover.

## Final project and video

The limited V2 winter check is **finished**, but a validated resort snow-risk variable has **not** resulted. Retain the measured 15.38-day decline at the selected Swiss stations and separate price, affordability and exploratory closure analyses. Country snow differences and a climate-risk price premium remain untested. No further bulk download is needed for this defensible final scope. This update does not edit or certify the completed presentation or infer the other students' approval.

A plain-English video explanation:

> “We checked the new Copernicus version for the same winter. The snow values are more detailed, but the model still misses the measured count by about 49 days per station on average. So the update did not solve the accuracy problem in our sample. We use the real Swiss measurements for our snow findings and do not claim a snow-risk result for every resort.”

To rerun from the completed exact V2 GRIB caches in the existing Codespace, use `python src/cerra_v2_check.py --check-winter 2025`. It evaluates existing files without submitting a request. Recording the three student contributions and the actual course upload remain separate tasks.
