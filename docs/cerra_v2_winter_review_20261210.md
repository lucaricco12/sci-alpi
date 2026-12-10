# V2 winter check completed: finer depths, no improvement in snow-day error

10 December 2026. Matthias supplied the complete `v2_winter_2025.zip` after collecting all five monthly results. The archive contains **2,720 station-day depths: 20 Swiss stations × 136 days**, from 1 December 2024 through 15 April 2025, at 06 UTC. All requests explicitly select Version 2. No additional authenticated request was submitted by the assistant.

## Result against measured station counts

The indicator is the number of days with **at least 30 cm of snow on the ground**. Errors below compare the model's seasonal count with the measured station count; they are in days, not centimetres. Each of the same 20 stations has equal weight.

| Extraction | Bias, days | Mean absolute error, days | RMSE, days |
| --- | ---: | ---: | ---: |
| CERRA-Land original / V1 | +20.65 | 48.05 | 62.79 |
| CERRA-Land V2 | +21.65 | 48.85 | 63.29 |
| ERA5-Land, same winter | +65.50 | 66.20 | 78.11 |

V2's mean absolute error is **0.80 days higher**, rather than lower. Two stations improve, five worsen and thirteen tie. This is a descriptive result in this selected Swiss winter, not a statistical claim that V2 is generally worse. V2 remains better than the retained ERA5-Land extraction on this comparison, but errors around 49 days are large for a 136-day window. Lower signed bias does not remove station errors, because overcounts and undercounts cancel.

## What the finer values changed

- All 2,570 nonzero V2 depths are off the old 12.5 cm steps. The other 150 depths are zero.
- Every retained original depth equals V2 rounded to the nearest 12.5 cm in this complete received sample. This is consistent with coarse rounding; it is not an independent reconstruction of the provider's production pipeline.
- **20 of 2,720 station-days** change sides of the 30 cm cutoff; all become qualifying days. The net change is one day per station on average, increasing signed bias by one day.
- The largest depth difference is 6.24 cm. Differences between versions are not errors against measured daily depth: the reference panel here contains seasonal station counts.
- Examples: Bivio rises from 74 to 79 model days versus 70 measured; Disentis from 118 to 124 versus 11 measured. Those discrepancies remain despite finer numeric values. Grid/site height and terrain representation are still unresolved; their contribution has not been isolated or proven as the cause.

## Checks and provenance

The importer verifies all eight payload hashes, exact member names, all five explicit V2 selections, all 136 unique header times, station/time/grid consistency with the original extraction and fixed station coordinates. It recalculates station counts from daily depths, joins the retained measured and ERA5-Land references by station ID, reproduces the received 20-row comparison and every reported metric, and derives version differences independently. Source member bytes and the original manifest are retained unchanged.

The handover has extracted CSVs and **reported** GRIB inspection/hash receipts, not the binary GRIB files. The review therefore does not certify a fresh independent GRIB decode or a digitally authenticated provider response. Grid elevation remains unverified. The geographic sample and single recent winter do not validate historical changes or other countries/resorts.

Source ZIP SHA-256: `0d9cbac16b3cba6c353690036cb043c08ec17ded1ac93243ed7b153920bf459b`.

## Consequence for the final project

The limited V2 check is **finished**; a validated resort snow-risk variable has **not** resulted. Keep the measured 15.38-day decline at the selected Swiss stations and the separate price/affordability/closure analyses. Country snow differences and a climate-risk price premium remain untested. The original V1 results remain intact alongside the new version's result. No further bulk download is needed to finish and record this defensible project scope.

The completed presentation remains the group's deck; this update does not edit it. For the video, use this simple explanation:

> “We checked the new Copernicus version for the same winter. The snow values are more detailed, but the model still misses the measured count by about 49 days per station on average. So the update did not solve the accuracy problem in our sample. We use the real Swiss measurements for our snow findings and do not claim a snow-risk result for every resort.”

## Reproduce offline

```bash
python src/cerra_v2_winter_review.py
python src/build_final_materials.py
```

The evidence is in `data/processed/cerra_land_v2_winter_2025/`: original payloads, `review.json`, `model_metrics.csv` and `version_station_comparison.csv`. The previously published `cerra_land_v2_2025_station_counts.csv` and `cerra_land_v2_2025_metrics.csv` summaries are also checked against these received daily values on every saved review; import rebuilds them from the same counts. To import the received archive in a fresh copy: `python src/cerra_v2_winter_review.py /path/to/v2_winter_2025.zip`. Validation finishes before import writes project files. No key, job ledger or private correspondence is included.

**Retry completion:** the full received-member integration and offline reviewer have been recovered after the interrupted publication. This current review replaces the temporary summary-only handover. The final-materials builder rechecks the received data and public summary tables before packaging. No scientific result changes.
