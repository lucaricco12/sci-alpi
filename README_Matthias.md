# Matthias: current project handover — Group 4

Updated 11 December 2026. The current checked scope is measured Swiss snow change and separate resort-price, affordability and exploratory closure analyses. The original four-country snow-risk/price question is only partly answered. Read [the final report](docs/final_project_report.md) and [the remaining team decisions](docs/next_group_meeting_20261211.md).

## What is complete

- 293 retained resort records, 269 selected Alpine areas, 268 complete-feature price cases. Roster/feature coordinates agree; the 27 flagged locations were screened and three corrected.
- 400 station-winters at 20 selected Swiss stations: days with ground depth at least 30 cm fell from 78.34 to 62.96, a 15.38-day decline. The sample is Swiss-only and is not a homogenised, random Alpine sample.
- Original and V2 CERRA-Land winter 2025 handovers are received. V2 has finer depths but MAE 48.85 days versus original 48.05. No extra download is needed for the current final scope.
- Country-price comparisons, six size/prestige features, regression and sensitivity checks are retained. No validated snow-risk variable enters the price models.
- SQLite is checked. Notebook 05.2 was also executed against a real temporary PostgreSQL 17 server: all nine tables and nine result sets passed their CSV/SQLite checks. See [the SQL execution review](docs/postgresql_execution_20261211.md).

## Reproduce from saved project data

```bash
python -m pip install -r requirements.txt
python src/cerra_v2_winter_review.py
python src/build_final_materials.py
```

The builder rechecks the current input hashes, version comparisons, prediction errors and saved PostgreSQL evidence, then creates `submission/materials_group_4.zip`. Repacking uses a Git checkout so only tracked files enter the ZIP. From an extracted handover use `python src/build_final_materials.py --report-only` to verify/rebuild the report without Git. It does not contact Copernicus or require a running database server. The received daily handovers are under `data/processed/cerra_land_v2_winter_2025/`.

For the saved-data notebooks use `03.3_matthias_checkpoints` and `09_project_checks`. Historical pilots and the 24-area model demonstration remain examples, not validated resort climate findings. The [setup guide](docs/cerra_land_setup.md) is only for deliberate source recollection in a privately configured Codespace.

## What is genuinely still open

The group confirms the working scope, exchange rate, border assignments and Alpine inclusion rules. The supplied course excerpt now confirms **15 minutes (five per student), MP4 + ZIP + PDF, AI reflection in slides/video and a mandatory screenshot/code appendix**. Add [the prepared appendix](docs/assessment_appendix_group_4.pdf) to the actual final PDF and use [the AI-reflection draft](docs/ai_reflection_for_slides.md) in the main slides. Deadline, numeric upload cap and any webcam rule were not supplied. Real recordings, final slide-file review and submission remain later actions. No extra snow download, new account setup or unreviewed resort risk calculation is required for the limited scope.
