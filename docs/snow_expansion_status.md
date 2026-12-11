# Snow-data status — 11 December 2026

The original expansion plan is superseded by the completed measured-station and model-quality checks below. This is a status record, not an instruction to launch more downloads.

| Part | Current evidence | Interpretation |
| --- | --- | --- |
| Resort inputs | 293 retained, 269 selected; roster coordinates agree; 27 flagged positions reviewed | Ready for the documented resort analyses; no certification of snow-grid elevation |
| Measured snow | 20 Swiss stations, 400 complete station-winters; 15.38 fewer qualifying days | Selected Swiss sample only; no country effect or general Alpine climate attribution |
| ERA5-Land | Large overcounts and failure to reproduce observed change | Unsuitable as an uncritically applied resort-risk indicator in this project |
| Original CERRA-Land | Winter ending 2025 complete; bias +20.65, MAE 48.05 days | Smaller error than ERA5, still large |
| Explicit Version 2 | Same 2720 station-days checked; bias +21.65, MAE 48.85 days | Finer depths, no accuracy improvement in this winter |
| Full-resort climate trend | No validated common resort snow indicator | Not established; kept out of price regression and closure risk labels |

Source member bytes, requests, reported GRIB-header receipts and independent count checks are saved separately for each version. The small handovers contain extracted tables and reported GRIB hashes, not binary GRIB for a fresh independent decode. See [the full V2 review](cerra_v2_winter_review_20261210.md).

The final working scope keeps measured Swiss findings and separate price/affordability/altitude analyses. The original larger question remains partly unanswered. Group confirmation is listed in [the decision record](group_decisions.md); the final report does not claim it happened.

Recheck offline:

```bash
python src/cerra_v2_review.py
python src/cerra_v2_winter_review.py
python src/build_final_materials.py
```

The ordinary CERRA/Open-Meteo tests, ten-location pilot and 24-area model demonstration are historical method examples. They do not supply validated country findings or replace the retained CERRA-Land checks. Future early/recent model studies require suitable source and terrain validation; no new bulk job is needed for the current handover.
