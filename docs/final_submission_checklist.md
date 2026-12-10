# Final handover checklist — updated 10 December 2026

The concept presentation is already complete. This checklist concerns the final project, the group's own video and the course hand-in. It does not mark an upload or another team member's approval as completed.

## Ready in the repository

| Item | Evidence / place to open | Scope |
| --- | --- | --- |
| Research question and defensible final conclusions | `docs/final_project_report.md` | Swiss measured snow + separate resort-price/affordability/altitude analyses |
| Exact final numbers, units and input hashes | `data/processed/final_project_evidence.json` | Rebuilt from current saved inputs; no provider calls |
| Model goodness of fit | `data/processed/final_model_metrics.csv` | R², adjusted R², EUR cross-validated RMSE; log-relative-price outcome |
| Country prices and affordability | `final_country_prices.csv`, `final_affordability_hours.csv` in `data/processed/` | 269 prices; origin-specific earnings years clearly stated |
| Scraping and Web APIs | Notebooks 01–04; `src/skiresort_parser.py`; `src/fetch_hotels_overpass.py` | Methods and retained source receipts; source collection is distinct from offline checks |
| Integration of multiple sources | `docs/integration_log.md`; notebook 02.4; stable resort IDs and crosswalk | 293 retained / 269 selected; no duplicated border-area totals |
| SQLite SQL queries from Python | `db/sci_alpi.db`, notebook 05 | Integrity and current CSV/coordinate agreement checked by handover builder |
| Non-graphical and graphical EDA | Notebooks 05.3 and 06; `docs/figures/` | Country summaries, distribution, relationships and maps |
| Regression/classification and interpretation | Notebooks 07 and 09; `price_sensitivity_*.csv` | Four models, six sensitivity scenarios, held-out predictions; no snow covariate |
| Hypothesis tests | Notebooks 05.3, 08 and 03.3 | Country-price ANOVA, selected-station tests and exploratory closures |
| K-means | Notebooks 07 and 09 | Six features; candidate k=2–6; select 2, minimum 15 per group; 50 starts |
| Geographical integration | `docs/resort_location_review.html`, `docs/snow_checkpoint_map.html` | Offline maps, 27-position screening and three sourced corrections |
| Public GitHub | https://github.com/lucaricco12/sci-alpi | Include the URL in the final hand-in |
| AI reflection and log | `docs/ai_log.md`, report and video guide | Use the course's disclosure rules; explain what was checked |
| Materials ZIP builder | `src/build_final_materials.py` | Tracked source, notebooks, processed data, SQLite, docs and SHA-256 manifest |
| Video assembly | `src/assemble_project_video.py` | Requires the three students' real recordings; does not create their contributions |
| New Copernicus version | `docs/cerra_v2_winter_review_20261210.md`; `cerra_land_v2_2025_*.csv` in `data/processed/` | Completed winter: finer depths, MAE 48.85 vs original 48.05; resort risk remains unvalidated |

Paths above are relative to the repository. The map/figure names can be opened without rerunning collection. Historical 24-area model demos remain explicitly unvalidated and are not final climate findings.

## Produce the ZIP

```bash
python -m pip install -r requirements.txt
python src/build_final_materials.py
```

This creates `submission/materials_sci_alpi.zip` and verifies every archived file hash. If Moodle expects a numbered filename, use the **actual** group number, for example `python src/build_final_materials.py --group-id 12` only if you really are group 12. No group number is inferred here.

The ZIP contains processed inputs for reproducing the reported analysis, not every original server response or raw GRIB. Source recollection requires the documented services; CERRA retrieval additionally requires the user's private account. Untracked downloads, credentials, private correspondence and recordings are excluded. The historical provider-question draft is unnecessary in the course handover and is omitted.

## The group's remaining actions

1. **Record all three contributions.** The team plan specifies 15 minutes total, roughly five minutes each. Use the completed deck and `docs/final_video_recording.md`. Check current figures/claims against the final evidence; do not record unsupported climate-price conclusions.
2. **Assemble and watch the complete MP4.** Use the command in the video guide. Check that speech is audible, charts can be read, everyone speaks, the order works and the actual course timing limit is met.
3. **Verify the course hand-in details.** The team's target is 10 December. The actual Moodle deadline, group number, file-size limit and submission status have not been verified by this repository workflow.
4. **Luca uploads the required files**, according to the team's division of work: final presentation PDF, video MP4 and materials ZIP. Confirm the final files appear in Moodle and are submitted, rather than merely saved as a draft.

## Claims to keep out of the final video

- We have not established snow loss for all 269 resorts or country differences in snow loss.
- We have not tested whether climate risk changes pass prices; a missing valid covariate is not a zero premium.
- CERRA's lower average bias does not make its original 48-day absolute error acceptable.
- The completed V2 winter check has finer depths but MAE 48.85 days, versus original 48.05. It does not establish accurate resort snow, matched grid elevation or historical trend validity.
- Country-price variance, regression percentage differences and prediction errors measure different things and are not added together.
- The closure test uses altitude proxies and different units; it does not prove climate caused closures.

## Optional bonus evidence, not assumed

Notebook 05.2 contains PostgreSQL loading, JOINs and aggregation. A live PostgreSQL execution has not been certified in this executor; do not claim that the SQLite check proves it. If your Codespace already has a functioning PostgreSQL installation, run 05.2 there, retain the successful outputs and use those for that bonus criterion. Do not let optional infrastructure or another large CERRA download delay the core video and materials.
