# CERRA-Land: first complete winter screening

**Update:** Matthias's ZIP has now been imported and the detailed calculations independently reproduced. Read [the verified station review](cerra_land_2025_station_review.md). The screenshot-only account below is retained as the earlier evidence record; the new review also flags coarse depth values.

29 November 2026. **Preliminary account-side result, not a validated full-resort snow product.**

Matthias's terminal screenshot reports that the December 2024–15 April 2025 run finished, all five monthly files were inspected, and the 20-station comparison was saved. The CERRA-Land daily table and station comparison have not yet been transferred to this repository checkout, so the CERRA figures below are transcribed from that output rather than independently recomputed here.

| Model | Stations | Bias (days) | MAE (days) | RMSE (days) |
| --- | ---: | ---: | ---: | ---: |
| CERRA-Land | 20 | +20.65 | 48.05 | 62.79 |
| ERA5-Land | 20 | +65.50 | 66.20 | 78.11 |

The outcome is the seasonal count of days with at least 30 cm of natural snow, evaluated at 06 UTC against the selected Swiss station observations. Bias means model count minus observed count; MAE is average absolute count error; RMSE gives more weight to larger errors. These are errors in **snow days**, not centimetres of depth.

Based on the rounded output, CERRA-Land's MAE is about **27.4% lower** and its RMSE about **19.6% lower** than the same-winter ERA5-Land baseline. CERRA-Land still misses the station counts by 48 days on average in absolute terms. Its lower signed bias does not remove large errors: positive and negative station errors partly cancel. We do not know which stations or elevation bands drive the differences until the detailed table is imported.

The ERA5-Land line was independently checked against the committed 2025 station rows: bias 65.5, MAE 66.2, RMSE 78.113379 days. This supports the baseline transcription, not the unretrieved CERRA extraction.

## What this establishes and what remains open

- The screenshot reports a successfully completed one-winter extraction and file checks. The earlier account/licence/queue obstacles did not prevent this run from finishing.
- CERRA-Land is the better of these two models on the reported aggregate **2025, 20-station Swiss screening**. This does not establish the same performance in earlier winters, other countries or at ski-base elevations.
- No CERRA-Land resort risk class, 20-winter change or climate-risk coefficient has been published by this update. One winter cannot validate a difference between two decades.
- Next, transfer the small handover, independently recompute its station counts/errors, inspect grid distance and elevation-related errors, then decide with the group whether an earlier-winter test is warranted. Keep the existing full-grid files; no repeat 2025 download is needed for that review.

## One-file handover from the Codespace

```bash
git pull --ff-only https://github.com/lucaricco12/sci-alpi.git main
python src/export_cerra_screening.py
```

The exporter only reads local files. It checks complete station/day coverage, recomputes the comparison against the committed observations and ERA5-Land baseline, verifies the five raw-file hashes and retained GRIB-header inspections, and creates:

`data/raw/cerra_land/cerra_land_winter_2025_handover.zip`

In the Codespace Explorer, expand `data` → `raw` → `cerra_land`, right-click that ZIP and download it. Attach the ZIP in chat for the station-level review. It contains the two result CSVs, five whitelisted receipts, five whitelisted inspection records and a manifest with hashes and recomputed summary metrics. It does **not** contain the large raw GRIB files or credential/config files. No API request is submitted, including when data are missing or inconsistent.

The ZIP retains source hashes and headers but omits the raw GRIB binaries; therefore a receiver can check table arithmetic and retained metadata, but cannot independently re-decode the original fields from the ZIP alone. The raw grids remain in the Codespace.

## Evidence record

The aggregate report is saved separately as `data/processed/cerra_land_2025_reported_screening.csv`. The source is Matthias's terminal screenshot supplied on 29 November 2026, SHA-256 `e3d7f118daac9f6f6e2bc96443ff7d6f1a13f62acd04876756fca7c82333b5bc`. The image itself is not republished. Screenshot-only numbers must remain distinguishable from an independently reprocessed station dataset.
