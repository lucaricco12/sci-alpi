# Matthias: coordinate update and outstanding group choices

28 November 2026

## Completed coordinate repair

`data/processed/resorts_snow_roster.csv` now takes its latitude, longitude and coordinate-method/check fields from the repaired `resorts_features.csv`, joined **one-to-one by `resort_id`**. All 293 IDs match; 23 positions changed (20 earlier repairs and Hoch-Ybrig, Sonnenkopf and Pizol). Names are not join keys.

`snow_roster_coordinate_sync_audit.csv` records the previous roster position, repaired position and displacement for those 23 areas. The roster retains the original geocodes separately. New provenance columns identify the exact feature-file SHA-256 and the latest coordinate-verification page, retrieval time and page hash. Historical access-page columns remain the evidence of the earlier review, rather than being relabelled as the source of a different point.

`python src/resort_review.py` rebuilds the roster and reapplies the repaired positions, so rerunning that builder cannot silently restore the old geocodes. Duplicate/missing IDs, mismatched URLs and invalid coordinates stop the update. Running it twice produces the same roster. The source feature table is not rewritten.

This is a location repair, not a certification of ski-base elevation or of the snow model. Country assignments, historical country memberships, elevations and scope decisions were retained. In particular the roster still has 275 candidates; the repaired feature analysis set excludes six additional review-flagged areas (269). Those two sets must not be confused when a full-resort snow extraction is approved.

## Which calculations are affected?

| Input/output | Effect and next action |
| --- | --- |
| Current CERRA-Land winter download (`--download-winter 2025`) | It extracts 20 **weather stations**, using `meteo_station_panel` inputs rather than the resort roster. Do not restart it because of this repair. |
| Saved Swiss measured/ERA5-Land station results | Station positions did not change; no snow recalculation is required for this roster fix. |
| Existing 24-area ERA5-Land demonstration | Its independent, source-reviewed points in `checkpoint_resorts_24.csv` and request URLs are unchanged. Retain that input/outcome pairing; replacing those points would require a new extraction. It remains an unvalidated demonstration. |
| Future all-resort snow extraction | Use the corrected roster and an explicitly agreed scope. Extract at the repaired points; discard/recompute any point extraction keyed to the former coordinates. Full-grid CERRA fields themselves can be reused. |
| Existing map and SQLite/PostgreSQL snapshots | Update 29 November: the map is refreshed. SQLite's 23-position refresh was verified locally; the database binary is not republished. Run `python src/run_snow_checkpoints.py` or Run All in `03.3` to apply it locally. The update touches latitude/longitude only, with a coordinate audit, preserving other team values. A live PostgreSQL instance has not been refreshed here. |

No new snow totals, model validation result or resort risk classes are claimed by this repair. The ongoing account-side download result is not available in this repository checkout.

## Recommendations for the group's four decisions (not applied here)

1. **Snow source:** finish the CERRA-Land station comparison before choosing it for all resorts. CERRA-Land provides a spatially consistent 5.5 km grid, but better resolution alone does not establish accuracy at a ski area. Use station observations as a benchmark where suitable. The Matiu et al. (2021) study covers 1971–2019, with uneven availability by network; its original data collection alone cannot supply 2020–2025. Some full-dataset access requires provider consent. If choosing those stations as the principal source, first establish actual shared daily-data access, period coverage, distance/elevation matching and a revised recent comparison period; a nearest station is not automatically the resort's snow depth.
2. **EUR/CHF:** choose one documented reference date or averaging period, one rate and one direction, then centralise it for all notebooks. Record whether the stored rate means CHF per EUR or EUR per CHF. Do not choose a new number independently in Matthias's snow code. The repaired price notebook currently documents an inherited factor of 1.05 for converting CHF prices to EUR; that is not yet a group-approved rate.
3. **Border systems:** retain both country memberships and count each connected area once for climate totals. Treat cross-border areas separately in country comparisons until a consistent gateway/country rule is agreed. The review flags Fellhorn/Kanzelwand and Kanin/Sella Nevea/Bovec because the source's country label differs from the current table; no unilateral reassignment was made here.
4. **Six areas outside the Alps:** recommend excluding Hochficht, Abetone, Lélex-Crozet, Saint-Lary-Soulan, Font-Romeu and Cimone from the main Alpine analysis, retaining their rows and exclusion reasons in the archive. The feature table already exposes these six review flags and excludes them in its analysis-set column; agree the same scope for the snow roster before full-resort extraction.

Sources checked on 28 November 2026:

- Matiu et al. (2021), study period, station coverage and code/data availability: https://tc.copernicus.org/articles/15/1343/2021/
- Official CERRA-Land description, grid resolution and temporal coverage: https://cds.climate.copernicus.eu/datasets/reanalysis-cerra-land?tab=overview
- Team repairs and coordinate verification: `notebooks/02.4_resort_data_repair.ipynb`, `data/processed/resort_coordinate_verification.csv`, `docs/integration_log.md`.
