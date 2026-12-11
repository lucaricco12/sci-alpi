# Current next steps — 11 December 2026

Group 4. The user has deferred the video. This page supersedes the old instructions to repeat probes, start a bulk winter series or wait for the first CERRA handover.

## Completed

The resort/roster repair, map follow-up, measured station study, original and V2 model-quality checks, price sensitivities and SQLite integration are complete. The V2 winter contains 2720 daily values and reproduces MAE **48.85 days**, versus original **48.05**. Finer depths did not improve count accuracy in this selected winter. PostgreSQL notebook 05.2 has now been executed on a real local PostgreSQL 17 server, with all source rows retained and all checks passed. It is not a deployed service or an award of course points.

Read [the final report](final_project_report.md), [course/evidence alignment](project_evidence_checklist.md) and [the next group meeting sheet](next_group_meeting_20261211.md). `python src/build_final_materials.py` rebuilds the checked Group 4 materials without API calls.

## The next group discussion

1. Confirm the final limited scope: measured Swiss snow findings, model-quality limitations, separate price/affordability and exploratory closure analyses.
2. Confirm the existing 1 CHF = 1.05 EUR conversion, one retained row per source-listed resort/border flag, and 269 Alpine areas. These working assumptions and completed sensitivities are documented; no teammate's approval is invented.
3. Check the official final brief/rubric, deadline and upload limits in Moodle. Group number 4 is verified; the final deadline is not established by the old 10 December internal target or the concept deck's 10 January plan.
4. When ready, review the actual final slide file, record each student's own contribution, assemble the video and submit the required files.

## Research extensions, separate from this hand-in

Snow risk for all resorts, country differences in snow loss and a climate-risk price premium remain unanswered. A suitable common source, terrain/site checks and historical/held-out validation would be needed to address those questions. That is a larger research extension, not a required repeat of the completed download. The existing altitude comparisons are proxies and are not validated snow-risk classes.

No further Copernicus action is assigned while finishing the documented current scope. Credentials, raw provider job records and private support correspondence stay outside the handover.
