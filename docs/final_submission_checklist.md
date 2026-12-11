# Final handover checklist — Group 4, updated 11 December 2026

The concept presentation is already complete. This checklist concerns the final project and later hand-in; the user has deferred the video. It does not mark an upload or another team member's approval as completed.

## Ready in the repository

| Item | Evidence / place to open | Scope |
| --- | --- | --- |
| Research question and defensible final conclusions | `docs/final_project_report.md` | Swiss measured snow + separate resort-price/affordability/altitude analyses |
| Exact final numbers, units and input hashes | `data/processed/final_project_evidence.json` | Rebuilt from current saved inputs; no provider calls |
| Model goodness of fit | `data/processed/final_model_metrics.csv` | R², adjusted R², EUR cross-validated RMSE; log-relative-price outcome |
| Country prices and affordability | `final_country_prices.csv`, `final_affordability_hours.csv` in `data/processed/` | 269 prices; origin-specific earnings years clearly stated |
| Scraping and Web APIs | Notebooks 01–04; `src/skiresort_parser.py`; `src/fetch_hotels_overpass.py` | Methods and retained source receipts; source collection is distinct from offline checks |
| Integration of multiple sources | `docs/integration_log.md`; notebook 02.4; stable resort IDs and crosswalk | 293 retained / 269 selected; no duplicated border-area totals |
| SQL queries from Python | SQLite notebook 05; executed PostgreSQL notebook 05.2; `postgresql_verification_20261211.json` | SQLite plus real local PostgreSQL 17 checked; nine tables/queries, original CSV/SQLite agreement and source/code hashes retained |
| Non-graphical and graphical EDA | Notebooks 05.3 and 06; `docs/figures/` | Country summaries, distribution, relationships and maps |
| Regression/classification and interpretation | Notebooks 07 and 09; `price_sensitivity_*.csv` | Four models, six sensitivity scenarios, held-out predictions; no snow covariate |
| Hypothesis tests | Notebooks 05.3, 08 and 03.3 | Country-price ANOVA, selected-station tests and exploratory closures |
| K-means | Notebooks 07 and 09 | Six features; candidate k=2–6; select 2, minimum 15 per group; 50 starts |
| Geographical integration | `docs/resort_location_review.html`, `docs/snow_checkpoint_map.html` | Offline maps, 27-position screening and three sourced corrections |
| Public GitHub | https://github.com/lucaricco12/sci-alpi | Include the URL in the final hand-in |
| AI reflection and log | `docs/ai_log.md`, `docs/ai_reflection_for_slides.md` | Required in both PDF slides and spoken video: tools/tasks, advantages, disadvantages and failures |
| Required PDF evidence appendix | `docs/assessment_appendix_group_4.pdf`; `docs/assessment_appendix_guide.md` | Prepared screenshots/code/source references; append to the actual final PDF, no self-awarded points |
| Materials ZIP builder | `src/build_final_materials.py` | Tracked source, notebooks, processed data, SQLite, docs and SHA-256 manifest |
| Video assembly | `src/assemble_project_video.py` | Requires the three students' real recordings; does not create their contributions |
| New Copernicus version | `docs/cerra_v2_winter_review_20261210.md`; `src/cerra_v2_winter_review.py` | Complete 2,720-value winter verified; finer depths, MAE 48.85 vs original 48.05; resort risk remains unvalidated |

Paths above are relative to the repository. The map/figure names can be opened without rerunning collection. Historical 24-area model demos remain explicitly unvalidated and are not final climate findings.

## Produce the ZIP

```bash
python -m pip install -r requirements.txt
python src/build_final_materials.py
```

This creates `submission/materials_group_4.zip` and verifies every archived file hash. Group 4 is verified and used by default. `--group-id 4` makes that choice explicit. The supplied course excerpt requires group-number filenames; `materials_group_4.zip` follows that pattern (the brief's `group_01` is an example).

The ZIP contains processed inputs for reproducing the reported analysis, not every original server response or raw GRIB. Repacking the ZIP requires a Git checkout; an extracted handover can verify/rebuild its report with `python src/build_final_materials.py --report-only`. Source recollection requires the documented services; CERRA retrieval additionally requires the user's private account. Untracked downloads, credentials, private correspondence and recordings are excluded. The historical provider-question draft is unnecessary in the course handover and is omitted.

## What remains for the group

1. Confirm the current limited scope and the existing currency, border and Alpine-scope choices in [the meeting sheet](next_group_meeting_20261211.md).
2. Check the deadline, numeric Moodle upload size limit and any webcam rule. The supplied excerpt confirms 15 minutes and the three deliverables; historical internal/concept dates are not a newly verified deadline.
3. Review the actual final slide file against [the targeted checklist](final_slide_checklist.md): title/full names, introduction, materials/methods, results/discussion, conclusions, main AI reflection, then the evidence appendix. The older concept deck was read; no newer final team file is certified. Export the combined file as `presentation_group_4.pdf`, open it and inspect every page.
4. When the group is ready, record/assemble the actual contributions, watch the complete result and submit. These are deferred and no recording or upload is claimed.

## Claims to keep out of the final video

- We have not established snow loss for all 269 resorts or country differences in snow loss.
- We have not tested whether climate risk changes pass prices; a missing valid covariate is not a zero premium.
- CERRA's lower average bias does not make its original 48-day absolute error acceptable.
- The complete V2 winter check shows finer values but MAE 48.85 days, versus original 48.05. It does not validate historical trends, other resorts or matched grid elevation.
- Country-price variance, regression percentage differences and prediction errors measure different things and are not added together.
- The closure test uses altitude proxies and different units; it does not prove climate caused closures.

## PostgreSQL evidence and assessment limits

Notebook 05.2 has now been executed on real local PostgreSQL 17: 19 code cells, nine loaded tables and nine analytical query outputs. All loading, CSV/pandas and SQLite comparisons passed. The actual notebook outputs, result tables and hash receipt are retained; see [the execution review](postgresql_execution_20261211.md). The final builder checks that saved evidence without starting a server. This does not establish a deployed service or guarantee bonus points; the full technical-project scoring grid was not supplied.

## Confirmed course hand-in requirements

One student submits the Group 4 **MP4, materials ZIP and combined presentation PDF** on Moodle. The presentation is **15 minutes (three students x five minutes)**, based on the PDF and explained freely. Show code or a live demo only where it helps explain a method or result. AI reflection is required in the slides and video. The evidence appendix must show work relevant to assessment with screenshots and code snippets; the lecturer decides the marks. Check the actual file-size cap before uploading; the brief permits splitting an oversized video into numbered MP4 parts. No Moodle submission is performed by this repository workflow.
