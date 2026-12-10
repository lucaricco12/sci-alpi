# Version 2 probe: finer values confirmed in the received sample

Matthias supplied `v2_probe_2025-02-15.zip` on 9 December 2026. This is one CERRA-Land field valid **15 February 2025 at 06 UTC**, extracted at the same 20 nearest grid cells as the retained original screening. The explicit request selects `"version": "2"`, forecast start 03 UTC plus three hours, physical snow depth in metres.

## What the received values show

| Check | Result |
| --- | ---: |
| Station points | 20 |
| Changed depths compared with the original extraction | 19 |
| Nonzero V2 depths | 19 |
| Nonzero V2 depths off the old 12.5 cm steps | 19 / 19 |
| Stations at or above 30 cm, original and V2 | 14 in each |
| Changed 30 cm classifications on this day | 0 / 20 |
| Mean absolute difference between versions | 2.50 cm |
| Largest absolute difference between versions | 5.83 cm |
| Original depths equal V2 rounded to nearest 12.5 cm | 20 / 20 |

For example, Scuol changes from 12.5 cm to 7.14 cm; Davos from 25 cm to 23.03 cm; Adelboden from 150 cm to 152.65 cm. All three stay on the same side of the 30 cm threshold. These are **model depths**, not new station measurements. The 2.50 cm figure measures a difference between versions; it is not model error against measured snow.

The original coarse-step pattern is therefore absent from the 19 nonzero V2 values in this sample. Matching the rounded new values is consistent with coarse rounding of the original field. It does not establish that rounding is the only production difference, that every V2 field is fine, or that station accuracy improved.

## What was independently checked

- All three member SHA-256 hashes match the received manifest; no extra or duplicate members are accepted.
- The version, variable, forecast lead, requested date/time and inspection metadata agree with the saved official form/constraints.
- The 20 station IDs, timestamp, grid coordinates and grid ID match the project baseline. The old-depth columns in the handover match the retained original daily table.
- Every depth difference, lattice flag, threshold flag and summary count reproduces from the received CSV and project baseline.
- The inspection receipt reports parameter 3066, metres, instantaneous surface depth, a Lambert grid and 24-bit packing.

The small handover contains a CSV, summary and inspection receipt, **not the binary GRIB**. Its reported GRIB hash cannot be checked against the binary here; this is independent tabular verification, not a fresh local GRIB decode or a digitally authenticated provider response.

Source ZIP SHA-256: `0cb7e9523320e65cf8ea6caa1d1b0110ece8af590a9b2dd3623d5aa3389788b9`. Reported GRIB SHA-256: `b1de6a4f51a2b8bdee9bd0a8740149fade94874ecec13a728726700a3d19477c`.

## What remains unchanged

The **original winter-2025 CERRA MAE is still 48.05 days**. No V2 winter bias, MAE, RMSE or long-run trend has been calculated from one day. No measured snow finding, price coefficient, country assignment, resort-risk class or closure definition changes.

The next proportionate check is the complete **same winter ending 2025**, using V2 at 06 UTC and the same 20 stations. This asks whether the new depths actually improve the indicator, not just its numeric precision. It is not approval for the full 20-winter or 269-resort pipeline.

**10 December recovery note:** an interruption after about 80 minutes was reported. Before restarting, use the [read-only V2 cache/queue diagnostics](cerra_v2_recovery_20261210.md). The updated transfer can attach to saved or exact matching existing jobs. No complete V2 winter result has been supplied yet.

In the existing Codespace, where the successful probe and private key are already saved, run **once**:

```bash
python src/cerra_v2_check.py --resume-winter 2025
```

The command checks the exact V2 probe receipt and reuses matching V2 files/jobs. It now makes one pass: if a server job is pending, it returns with **V2 winter NOT FINISHED**. Check `--job-status 2025` and repeat the same resume command later to collect ready results; a returned prompt alone is not completion. Once all five months are available, it saves `data/raw/cerra_land_v2/v2_winter_2025.zip`. The original screening is preserved. The one-day probe supports this limited next screening, not a winter-accuracy or grid-elevation claim.

## Reproduce the received-file review offline

```bash
python src/cerra_v2_review.py
python src/build_final_materials.py
```

The source member bytes and original manifest are retained under `data/processed/cerra_land_v2_probe_20250215/`; `review.json` records the independent results and limits. To import the original ZIP into a fresh checkout: `python src/cerra_v2_review.py /path/to/v2_probe_2025-02-15.zip`.

For the video: **“The new version gives finer depths in our one-day check. We still need to check the complete winter before claiming that the snow model is more accurate.”**
