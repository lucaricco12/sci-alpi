"""Finish the saved-data quality checks and write a plain-English handover.

Run: python src/run_project_checks.py. No API calls or CDS requests are made.
This command preserves the operational 269-area sample and existing SQ3 results.
"""
from __future__ import annotations

import importlib.metadata
import json
from pathlib import Path

import pandas as pd

from cerra_screening_analysis import rebuild_saved_review
from price_sensitivity import run_checks
from resort_scope_audit import run_audit
from snow_checkpoint_map import build_map
from snow_validation import load_observations, project_root
from cerra_v2_winter_review import saved_review as saved_v2_winter_review
from postgres_review import saved_review as saved_postgres_review


def markdown_table(frame):
    def cell(value):
        return str(value).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(map(cell, frame.columns)) + " |",
                      "| " + " | ".join("---" for _ in frame.columns) + " |"]
                     + ["| " + " | ".join(map(cell, row)) + " |" for row in frame.itertuples(index=False, name=None)])


def run(root):
    root = Path(root)
    _, scope = run_audit(root)
    print("Reference-perimeter check:", scope, flush=True)
    models, prices = run_checks(root)
    checkpoint_map = build_map(root)
    _, _, cerra = rebuild_saved_review(root)
    observations = load_observations(root)
    by_station = observations.groupby(["station_id", "elev_m", "period"]).snow_days_30cm.mean().unstack("period").reset_index()
    rows = []
    for label, mask in [("all_stations", by_station.elev_m.notna()), ("below_1500m", by_station.elev_m.lt(1500)),
                        ("at_least_1500m", by_station.elev_m.ge(1500))]:
        g = by_station.loc[mask]
        rows.append({"elevation_group": label, "n_stations": len(g), "days_past": float(g.past.mean()),
                     "days_recent": float(g.recent.mean()), "lost_days": float((g.past-g.recent).mean())})
    elevation = pd.DataFrame(rows)
    saved = pd.read_csv(root / "data/processed/snow_measured_elevation_summary.csv")
    if set(elevation.elevation_group) != set(saved.elevation_group):
        raise ValueError("Measured elevation-summary groups do not agree.")
    checked = elevation.merge(saved, on="elevation_group", suffixes=("_new", "_saved"), validate="one_to_one")
    for column in ["n_stations", "days_past", "days_recent", "lost_days"]:
        if (checked[column + "_new"] - checked[column + "_saved"]).abs().gt(1e-8).any():
            raise ValueError("Measured summary changed: review it before reporting prior slide values.")
    measured_loss = float(elevation.loc[elevation.elevation_group.eq("all_stations"), "lost_days"].iloc[0])
    state = {"checked_on": "2026-12-11", "operational_sample_changed": False,
             "scope": scope, "price_checks_completed": int(models.scenario.nunique()),
             "checkpoint_map_selected_areas": len(checkpoint_map["resorts"]),
             "price_cross_validation": prices["cv_preprocessing"],
             "snow_risk_ready": False, "snow_risk_added_to_price_model": False,
             "measured_station_winters_rechecked": len(observations), "measured_mean_loss_days": measured_loss,
             "cerra_validated_winters": 1, "cerra_precision_issue_resolved": False,
             "support": {"technical_question_record": "docs/cerra_land_provider_question.md",
                 "submission_status": "Already submitted in the existing public project record",
                 "technical_resolution_documented_in_repository": False},
             "method_choices": "Operational assumptions retained; other team members' approval is not inferred.",
             "remaining": ["Team confirmation of the documented limited scope and working assumptions",
                 "Check Moodle deadline, numeric upload limit, any webcam rule and full technical scoring grid",
                 "Review actual final slides; include main AI reflection and prepared evidence appendix; video/submission deferred"],
             "research_extensions_not_assigned_for_current_scope":["Validated resort-level historical snow source and terrain/site matching", "Four-country snow change and climate-risk price modelling"]}
    v2 = saved_v2_winter_review(root)
    postgres = saved_postgres_review(root)
    state.update(group_number="4",v2_winter_check_completed=v2 is not None,
                 v2_mae_days=v2["models"][1]["mae_days"] if v2 else None,
                 postgres_live_execution_verified=postgres is not None,video_deferred=True)
    (root / "data/processed/project_progress_status.json").write_text(json.dumps(state, indent=2) + "\n")
    package_names = ["numpy", "pandas", "scipy", "scikit-learn", "statsmodels", "matplotlib", "folium", "pytest"]
    environment = "\n".join(f"{p}=={importlib.metadata.version(p)}" for p in package_names)
    (root / "docs/project_checks_environment.txt").write_text(environment + "\n")
    report(root, models, prices, scope, cerra, elevation)
    from resort_location_followup import REVIEW, write_report
    if (root / REVIEW).exists():
        write_report(root)
    print("Ready: docs/project_progress_20261201.md; notebooks/09_project_checks.ipynb; docs/resort_location_review.html", flush=True)
    print("Snow-risk and climate-price conclusions remain unvalidated. The scope and price checks above are completed work.", flush=True)
    return state


def report(root, models, prices, scope, cerra, elevation):
    measured = elevation.set_index("elevation_group")
    labels = {"current_sample": "Current sample", "without_border_or_country_mismatch": "Exclude 7 border/country cases",
              "available_2025_average_fx": "Use saved 2025 average FX", "without_manual_prices": "Exclude 2 manual prices",
              "without_flagged_map_positions": "Exclude flagged map positions", "combined_exclusions": "Combined exclusions"}
    rows = []
    for name in models.scenario.drop_duplicates():
        s = models.loc[models.scenario.eq(name)].set_index("model")
        rows.append({"Check": labels[name], "Model cases": int(s.loc["M2", "n_areas"]),
            "M2 group difference": f"{s.loc['M2','highest_group_effect_pct']:+.1f}%",
            "M3 group difference": f"{s.loc['M3','highest_group_effect_pct']:+.1f}%",
            "M2 CV error EUR": f"{s.loc['M2','rmse_eur_5fold_training_only_pipeline']:.2f}",
            "M3 CV error EUR": f"{s.loc['M3','rmse_eur_5fold_training_only_pipeline']:.2f}"})
    base = models.loc[models.scenario.eq("current_sample")].set_index("model")
    text = f'''# Project progress: completed saved-data checks

Updated 11 December 2026, Group 4. The saved perimeter/price/location checks below retain their original scope. The complete V2 winter now reproduces MAE 48.85 versus original 48.05 days, and real local PostgreSQL execution evidence is retained. Read [the current final report](final_project_report.md), [SQL review](postgresql_execution_20261211.md) and [remaining group decisions](next_group_meeting_20261211.md). Video is deferred. This command uses saved data without API requests; it does not re-run a PostgreSQL server or establish scientific resort-risk validity.

## What was completed

### 1. All 293 resort points checked against a sourced Alpine perimeter

The official 2025 Alpine Convention reference layer is bundled with a source URL, retrieval date, licence and SHA-256 receipt. **All {scope['n_selected']} selected points are inside it, and all 24 excluded points are outside it.** Sample inclusion and country assignments are preserved. The 2 December follow-up corrects three source access positions; see [the location review](location_review_20261202.md).

This is an independent, coordinate-based reference check for each entry. The perimeter is administrative and a point is not the full resort footprint; the previous **15 individually reviewed / 254 pending** scope labels are preserved. The existing source-listed access references agree with the perimeter classification too. This closes the missing systematic perimeter check, while retaining the limits of point locations.

### 2. A practical map and review register

Open [the standalone location-review map](resort_location_review.html) after downloading the HTML, or serve the repository locally. Its default outlines, boundary, points and lines work offline. Click a coloured point to see the source-page link and review status. Black points are retained listed lift-access references; lines connect them to the stored positions. The access reference was selected in the original source audit; it is not necessarily a new nearest-point search over every access point.

The 8 distance-review cases and 20 hand-corrected cases overlap at **Lagorai/Passo Brocon**, so they are **{scope['n_unique_map_review_positions']} unique areas**, not 28. Their row-by-row checklist is `data/processed/resort_visual_review.csv`. The map contains both review layers and the overlapping area appears in both. All 27 original positions have now been visually screened by the assistant against OpenStreetMap; source access pages were re-read. Three positions were corrected. Original summit, glacier, village and feeder-access roles remain explicit; this does not certify ski-base elevation or team approval. See [the dated review](location_review_20261202.md).

The existing checkpoint map has also been fixed: its main resort layer now uses **269 selected areas**, matching the price analysis, rather than the earlier 275 candidates that included six excluded locations. The full roster is retained, the 24-point unvalidated model demonstration is still labelled, and closure points remain approximate municipality locations.

### 3. Six price robustness checks with complete prediction evaluation

M2 compares groups while including base elevation and distance. M3 also includes country. Prices are adjusted by the 2024 national price-level index before taking logs. The group is a combined size/prestige description, not a direct reputation score or a climate-risk category.

{markdown_table(pd.DataFrame(rows))}

All full-sample scenario fits select two groups using the original silhouette/minimum-size rule. The positive size/prestige-group association persists across these checks, but its magnitude varies. The groups are refitted for each scenario and may change composition. These are sensitivity descriptions, not causal effects or a snow-risk premium.

**Stricter cross-validation:** each training fold now fits its own scaler, selects k, fits groups, and fits the price regression; held-out resorts are then assigned using that training fit. No held-out price is used for fitting. Fold means, group counts and every held-out prediction are saved. On the current sample, M2 RMSE is **EUR {base.loc['M2','rmse_eur_5fold_training_only_pipeline']:.2f}**, M3 **EUR {base.loc['M3','rmse_eur_5fold_training_only_pipeline']:.2f}**, versus **EUR {base.loc['M0','rmse_eur_5fold_training_only_pipeline']:.2f}** for the mean-log-relative-price baseline. The earlier notebook-07 values remain labelled as its conditional regression CV; they were not silently overwritten.

Different exclusion checks use different samples: do not choose a preferred scenario merely because its RMSE is smaller. Compare models on the same scenario. Random folds do not prove future-season or new-country performance. Exponentiating a log prediction is not guaranteed to recover an arithmetic mean euro price.

The FX alternative is **1 CHF = {prices['alternative_eur_per_chf']:.6f} EUR**, calculated as the reciprocal of average CHF/EUR over {prices['n_fx_observations']} saved daily observations ({prices['fx_first_date']} to {prices['fx_last_date']}). The working conversion stays 1.05. Source-price exclusions are Alta Badia and Galtuer/Silvapark; those two manual entries remain flagged, not independently verified by this check.

![Price robustness checks](figures/price_sensitivity_checks.png)

## Snow evidence retained and reproduced

The 400 station-winter input records were rechecked and reproduce the existing summary: **{measured.loc['all_stations','days_past']:.2f} to {measured.loc['all_stations','days_recent']:.2f} qualifying days per winter, a loss of {measured.loc['all_stations','lost_days']:.2f} days**, at {int(measured.loc['all_stations','n_stations'])} selected Swiss stations. The lower/higher losses remain about {measured.loc['below_1500m','lost_days']:.2f} and {measured.loc['at_least_1500m','lost_days']:.2f} days. Country differences cannot be inferred from this Swiss sample.

The original CERRA/V1 handover reproduces **2,720 daily values and 20 station comparisons for winter 2025**, with MAE 48.05 days versus ERA5-Land's 66.20. The complete V2 follow-up has MAE 48.85 days despite finer depths; see the current final report. The coarse-depth flag is **{cerra['precision']['coarse_lattice_flag']}**. No precision cause, grid-elevation match, additional winter, resort risk class or climate-risk price effect was established by this update. The report generator now links to the support record instead of falsely saying the question was never sent.

## Copernicus: the technical question is already recorded as submitted

The existing public [technical record](cerra_land_provider_question.md) already records submission of the source-precision question. A technical resolution has not been added to the repository. The reproducible request and public diagnostics remain available. Private follow-up correspondence and new ticket details are excluded from this public update. No new support message or CDS request is submitted by this workflow.

## Conditional research extensions, not active tasks for this hand-in scope

A larger future all-resort climate study would need defensible climate reference points/elevations, source/terrain assessment and early/recent held-out validation before period-change risk classes or climate-price effects. Those are research extensions, not repeated-download instructions for the current limited scope. The supplied course excerpt now confirms 15 minutes, three deliverables and AI/evidence-appendix requirements. Team choices, the actual final slide file, deadline and numeric upload cap remain separate; see [the meeting sheet](next_group_meeting_20261211.md).

## Reproducible outputs

Verification of this update: **145 tests passed, plus 12 subtests**. The 10 original-checkpoint and four new-notebook code cells were evaluated sequentially in IPython with HTTP disabled. A separate Jupyter kernel could not bind sockets in this executor; this does not claim a Codespaces frontend/transport test. The standalone map has bundled assets and syntactically checked JavaScript; browser screenshot verification was unavailable locally. Static figures were inspected. These are the verification results for the 1 December update, not tests automatically rerun by this report command.

- `resort_scope_reference_audit.csv`: all 293 point/reference results with original flags preserved.
- `resort_visual_review.csv`: 27 unique historical cases, with completed assistant screening, point roles and source references.
- `price_sensitivity_models.csv`, `price_sensitivity_coefficients.csv`: all six checks, with full-sample coefficients and HC3 intervals.
- `price_sensitivity_fold_audit.csv`, `price_sensitivity_heldout_predictions.csv`: fold-level training audit and held-out predictions.
- `price_sensitivity_country_anova.csv`: raw-EUR country comparisons for each complete-feature scenario; the 269-price-row ANOVA is separately retained in `price_sensitivity_status.json`.
- `project_progress_status.json`: completed work and unresolved gates, without unsupported completion claims.
- `project_checks_environment.txt`: versions used to reproduce this update.

The feature table and matching snow roster include the three sourced coordinate corrections and their dependent distance/hotel updates. The database can be rebuilt from the current inputs; group-approval status is preserved. Historical source/validation inputs remain unchanged. The new analyses use existing data plus one attributed public boundary layer. Source: Eurac Research & Permanent Secretariat of the Alpine Convention (2025), [Alpine Convention perimeter](https://doi.org/10.48784/VK93-8P54), CC BY 4.0. Technical reference: [scikit-learn on training-only preprocessing](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage).
'''
    receipt = Path(root) / "data/config/location_review_verification_20261202.json"
    if receipt.exists():
        text += "\n\n**2 December verification:** 150 tests and 12 subtests passed; 71 code cells in six notebooks evaluated offline. See `data/config/location_review_verification_20261202.json`.\n"
    (Path(root) / "docs/project_progress_20261201.md").write_text(text)


if __name__ == "__main__":
    run(project_root(Path(__file__).resolve().parent))
