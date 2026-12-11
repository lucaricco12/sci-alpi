# Matthias: what I can show the group now

> **11 December follow-up:** Group 4. Both original/V2 winter checks are complete; V2 MAE 48.85 vs original 48.05 days. Real local PostgreSQL execution is recorded. The checkpoint history below remains a method record, including the unvalidated 24-area demonstration. Current decisions and deferred work are in `next_group_meeting_20261211.md`; no repeat snow download is assigned.

**Saved workflow refreshed, 29 November:** both runners complete on the repaired resort table. The checkpoint notebook now has 10 code cells, including the imported CERRA review, evaluated with HTTP disabled. The host blocks Jupyter kernel sockets, so this verification used IPython cell-by-cell in one process. The earlier nine-cell station notebook remains available separately.

**My part:** snow charts/map, the elevation-and-country regression, and checking whether the weather model agrees with real snow measurements.

- The Swiss measurements show **15.4 fewer snow days per winter** in the selected 20-station sample. Lower stations lost more; the regression associates +100 m with about 1.6 fewer days of loss.
- The model check is a real finding: it counts about **54 extra snow days** and does not reproduce the measured change well. We should not call its raw counts reliable resort risk.
- The country regression is implemented on **24 source-checked model reference areas**, six per country. It demonstrates the method and its limits; it is not a validated conclusion about all four countries.
- The interactive map combines 269 selected analysis ski areas, the model reference sample and 181 approximately located closure records. 3 ambiguous closure entries remain listed and unplotted.
- I fixed the pilot-ID crosswalk: 10 entries now join to 9 current source areas. The map uses the corrected positions. The checkpoint runner/Run All applies the explicit latitude/longitude-only refresh to local SQLite, preserving other team values; the whole database binary is not republished. New results are in clearly labelled checkpoint tables.

**Open:** `notebooks/03.3_matthias_checkpoints.ipynb` → Run All. Tables and figures appear below the cells. The separate [map file](ski_resorts_closures_map.html) opens after downloading it.

**What still needs a team decision:** how to obtain/validate snow estimates suitable for the full resort study. The original scientific country comparison and risk-based price/closure conclusions remain open. [Full report](matthias_checkpoint_report.md).

**Copernicus:** The completed 2025 CERRA-Land handover now reproduces from all 2,720 daily records at 20 Swiss stations. MAE is 48.05 days versus 66.20 for the same-winter ERA5-Land baseline. That is a one-winter quality result, not validation of 20-winter trends or resort risk. A 12.5 cm depth lattice is flagged despite 24-bit retained headers; its cause still needs checking. See [the verified station review](cerra_land_2025_station_review.md). The ZIP retains headers/hashes, not raw GRIB fields, so raw decoding has not been independently repeated here.
