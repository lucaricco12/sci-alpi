# CERRA-Land 2025: verified station-table review

29 November 2026. The handover's 12 payload hashes and two reference-file hashes agree; all **20 stations × 136 days = 2720 records** are present. Recomputing the 30 cm, 06 UTC counts reproduces the uploaded comparison and summary metrics. The ZIP retains headers/source hashes, not raw GRIB fields, so raw decoding has not been independently repeated here.

| model | n_stations | bias_days | mae_days | rmse_days |
| --- | --- | --- | --- | --- |
| cerra_land | 20 | 20.650 | 48.050 | 62.786 |
| era5_land | 20 | 65.500 | 66.200 | 78.113 |

Bias is model minus observation in snow days. CERRA-Land's mean absolute error is about 27.4% lower than ERA5-Land for this particular winter. Across stations, the comparison is **10 better, 2 worse and 8 tied**. A smaller mean signed bias can partly reflect cancellation, not agreement at every station.

![Verified station comparison](figures/cerra_land_2025_station_review.svg)

## Main mismatches

Largest absolute mismatches: Adelboden: 136 modelled versus 11 measured (+125); Guttannen: 136 modelled versus 23 measured (+113); Disentis: 118 modelled versus 11 measured (+107); Davos: 2 modelled versus 91 measured (-89); Urnerboden: 136 modelled versus 58 measured (+78); Château-d'Oex: 86 modelled versus 8 measured (+78). The selected cells are about 0.7–3.4 km away, but their elevations are unverified. We cannot establish how much of each error is due to orography, station siting, model processes or precision from this handover alone.

The elevation split is descriptive for these selected stations, not an Alpine-wide effect. At the nine higher stations, CERRA-Land's MAE is slightly smaller but RMSE is larger than ERA5-Land's; improvement is not uniform across metrics or sites.

| winter | model | elevation_band | n_stations | bias_days | mae_days | rmse_days |
| --- | --- | --- | --- | --- | --- | --- |
| 2025 | cerra_land | at_least_1500m | 9 | -15.556 | 34.222 | 47.336 |
| 2025 | cerra_land | below_1500m | 11 | 50.273 | 59.364 | 73.035 |
| 2025 | era5_land | at_least_1500m | 9 | 37.000 | 37.222 | 44.261 |
| 2025 | era5_land | below_1500m | 11 | 88.818 | 89.909 | 97.423 |

## Precision concern: not resolved by a 24-bit header

All 2,720 supplied depths occupy **18 values on a 0.125 m (12.5 cm) lattice**, from 0.0 to 2.125 m. In these data the 0.30 m rule is equivalent to requiring at least 0.375 m, because no intermediate values occur. Using 0.25 m instead adds 249 station-days in total, or 12.45 days per station on average. This is a **different-threshold sensitivity**, not a corrected 30 cm indicator or evidence that the additional days truly had at least 30 cm.

The retained 136 headers report bits-per-value values [24]. ECMWF's official guide documents a 12-versus-24-bit conversion problem for 1 May 2021–31 July 2025 and planned replacement files. The observed lattice is compatible with coarse precision, but this does **not prove** that documented issue is its cause, or prove that these files were or were not regenerated.

**Account-side check received:** the visible February–April first-field results report 24-bit `grid_simple` packing, a nominal step of about 0.0000305 m, and zero difference between full-array decoding, point decoding and saved values at the selected station points. Thus no point-reading/CSV discrepancy was found in those inspected fields. The coarse station values already occur in the decoded downloaded fields; the much finer encoding capacity does not establish original source precision. Earlier quantisation followed by finer repacking is a hypothesis, not a verified cause. The screenshot shows only three of the five monthly lines; this is not a recheck of every field or independent raw decoding in this workspace. Details are retained in `cerra_land_2025_reported_packing_audit.csv`. The existing [technical support question](cerra_land_provider_question.md) records the reproducible issue and submitted status. This reconstruction does not check a live support ticket or publish private follow-up correspondence.

`python src/audit_cerra_packing.py` remains a reproducible local-only check of the first field of each monthly cache. It submits no request. It need not be repeated just because this report was updated. Keep the raw grids; do not delete or replace them based on the lattice flag.

Official source checked 29 November 2026: [CERRA-Land user guide, Known issues](https://confluence.ecmwf.int/spaces/CKB/pages/278548151/CERRA-Land+surface+reanalysis+Data+User+Guide).

## Decision for this project

Keep these files and this review as a completed **one-winter model-quality result**. Hold full-resort downloads, risk classification and decade-change claims until precision and grid-elevation/site representation are reviewed. Do not subtract the average bias from every resort or select a threshold merely because it fits these observations better. An earlier winter and held-out evaluation may later be needed; this one winter does not validate long-term changes or other countries.

The existing measured 20-winter Swiss findings remain separate and available for the checkpoint. This review supplies a concrete answer to the model-validation question; it does not supply validated snow risk for Luca's price or closure models.

## All stations

| Station | Height m | Observed days | CERRA days | ERA5 days | CERRA error | Comparison |
| --- | --- | --- | --- | --- | --- | --- |
| Adelboden | 1321 | 11 | 136 | 136 | 125 | tie |
| Arosa | 1878 | 109 | 104 | 134 | -5 | cerra_better |
| Bivio | 1856 | 70 | 74 | 131 | 4 | cerra_better |
| Bosco/Gurin | 1486 | 87 | 136 | 136 | 49 | tie |
| Château-d'Oex | 1028 | 8 | 86 | 113 | 78 | cerra_better |
| Chaumont | 1136 | 6 | 0 | 0 | -6 | tie |
| Davos | 1594 | 91 | 2 | 135 | -89 | cerra_worse |
| Disentis | 1197 | 11 | 118 | 136 | 107 | cerra_better |
| Gadmen | 1190 | 83 | 136 | 136 | 53 | tie |
| Grimsel Hospiz | 1980 | 136 | 136 | 136 | 0 | tie |
| Guttannen | 1055 | 23 | 136 | 136 | 113 | tie |
| Poschiavo / Robbia | 1078 | 0 | 0 | 117 | 0 | cerra_better |
| Samedan | 1709 | 57 | 0 | 130 | -57 | cerra_better |
| S. Bernardino | 1639 | 96 | 115 | 129 | 19 | cerra_better |
| Scuol | 1304 | 7 | 0 | 133 | -7 | cerra_better |
| Segl-Maria | 1804 | 76 | 80 | 117 | 4 | cerra_better |
| Sta. Maria, Val Müstair | 1386 | 37 | 0 | 129 | -37 | cerra_better |
| Urnerboden | 1395 | 58 | 136 | 136 | 78 | tie |
| Weissfluhjoch | 2691 | 136 | 63 | 135 | -73 | cerra_worse |
| Zermatt | 1638 | 79 | 136 | 136 | 57 | tie |

## Reproduction

`python src/cerra_screening_analysis.py` rebuilds this review from the committed daily/comparison inputs without network access. `--handover PATH` verifies and imports a new copy of the specific 2025 archive first. Source and quality metadata are in `cerra_land_2025_handover_manifest.json`, `cerra_land_2025_source_audit.csv`, `cerra_land_2025_header_audit.csv` and `cerra_land_2025_quality_audit.json`. Source archive SHA-256: `11b98f9ab6691f03eb3d3ca1c46ed79600480d68af1bbfbc06c3760722be0c20`. No credentials, raw GRIB binaries or resort risk classes are imported.
