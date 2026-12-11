"""A readable checkpoint handover generated from the computed outputs."""
from pathlib import Path
import json

import pandas as pd


def markdown_table(frame, digits=3):
    def cell(value):
        if isinstance(value, float):
            return f"{value:.{digits}f}"
        return str(value).replace("|", "/")
    lines = ["| " + " | ".join(map(str, frame.columns)) + " |",
             "| " + " | ".join(["---"] * len(frame.columns)) + " |"]
    lines.extend("| " + " | ".join(cell(value) for value in row) + " |" for row in frame.itertuples(index=False, name=None))
    return "\n".join(lines)


def write_report(root, results, map_result, join_audit):
    root = Path(root)
    data = root / "data/processed"
    metrics = results["regression_metrics"].copy()
    slope = results["coefficients"].query('model_id == "sq1_measured_swiss_elevation" and term == "elevation_per_100m"').iloc[0]
    measured = results["measured_data"]
    sample = results["sample_summary"]
    count = len(sample)
    grid_count = len(results["model_data"])
    closures = map_result["closure_locations"]
    located = closures.geocode_status.eq("matched_municipality_approximate").sum()
    crosswalk = pd.read_csv(data / "pilot_resort_id_crosswalk.csv")
    station_tests = results["tests"]
    measured_metric = metrics.loc[metrics.model_id.eq("sq1_measured_swiss_elevation")].iloc[0]
    additive_metric = metrics.loc[metrics.model_id.eq("sq1_model_country_elevation")].iloc[0]
    interaction_metric = metrics.loc[metrics.model_id.eq("sq1_model_country_elevation_interaction")].iloc[0]
    metrics_display = metrics[["model_id", "n_reference_sites", "r_squared", "adjusted_r_squared", "rmse_5fold_days", "rmse_5fold_training_mean_days"]].copy()
    metrics_display["model_id"] = metrics_display.model_id.map({"sq1_measured_swiss_elevation": "Measured Swiss: elevation",
        "sq1_model_country_elevation": "Model sample: elevation + country",
        "sq1_model_country_elevation_interaction": "Model sample: elevation × country"})
    tests_display = station_tests[["comparison", "method", "n_station_units", "statistic", "p_value_nominal"]]
    periods = measured[["observed_days_past", "observed_days_recent", "observed_lost_days", "model_lost_days"]].mean()
    source_metrics = pd.read_csv(data / "snow_validation_metrics.csv").set_index("period").loc["all"]
    cerra_update = "CERRA-Land's detailed station tables have not been imported here; no accuracy or resort-risk conclusion is established."
    if (data / "cerra_land_2025_quality_audit.json").is_file():
        quality = json.loads((data / "cerra_land_2025_quality_audit.json").read_text())
        land = pd.read_csv(data / "cerra_land_2025_metrics.csv").set_index("model")
        precision_note = " A 12.5 cm depth lattice is flagged despite 24-bit retained headers; its cause still needs checking." if quality["precision"]["coarse_lattice_flag"] else ""
        cerra_update = (f"The completed 2025 CERRA-Land handover now reproduces from all {quality['station_days']:,} daily records at 20 Swiss stations. "
                        f"MAE is {land.loc['cerra_land','mae_days']:.2f} days versus {land.loc['era5_land','mae_days']:.2f} for the same-winter ERA5-Land baseline. "
                        f"That is a one-winter quality result, not validation of 20-winter trends or resort risk.{precision_note} "
                        "See [the verified station review](cerra_land_2025_station_review.md). The ZIP retains headers/hashes, not raw GRIB fields, so raw decoding has not been independently repeated here.")
    if (data / "cerra_land_v2_winter_2025/review.json").exists():
        from cerra_v2_winter_review import saved_review
        v2 = saved_review(root)
        cerra_update += (f" The explicit V2 full winter is also complete: MAE {v2['models'][1]['mae_days']:.2f} days, finer depths but no accuracy improvement in this selected winter. No repeat download is needed for the current final scope; see [the complete review](cerra_v2_winter_review_20261210.md).")
    text = f'''# Matthias's November 25 and December 2 checkpoint work

**Current follow-up, 11 December:** this is the retained checkpoint analysis, including a deliberately unvalidated 24-area model demonstration. Group 4's current scope and remaining decisions are in [the final report](final_project_report.md) and [meeting sheet](next_group_meeting_20261211.md). Original and V2 winter handovers are complete; video work is deferred.

## What is ready

- Snow exploration: descriptive statistics, distributions, elevation groups, correlations, period comparisons and interpretation.
- An interactive map of selected analysis ski areas and the extracted Italian closure records, plus a static overview.
- SQ1: an elevation regression using measured Swiss records, and separate four-country model regressions with country/elevation interactions, coefficient tables, diagnostics and five-fold validation errors.
- SQ2: matched model–station errors, Pearson/Spearman comparisons of station changes, a paired change-error test and station-resampled uncertainty.
- The old pilot IDs mapped to current source IDs, integration into qualified SQLite tables, and reproducible notebooks/code.

**Scope:** the measured climate result covers 20 selected Swiss stations. The country comparison is a **{count}-area unvalidated ERA5-Land demonstration**, six named areas per country, not the original full Alpine sample. The code/analytical deliverables are implemented; reliable all-resort country conclusions and risk classes are not established. The original four-country question is unchanged.

## The measured result in simple words

These Swiss stations averaged **{periods.observed_days_past:.1f} snow days in the older period and {periods.observed_days_recent:.1f} recently: {periods.observed_lost_days:.1f} fewer days per winter**.

Within this selected sample, an extra 100 m of elevation is associated with **{abs(slope.estimate):.2f} {'fewer' if slope.estimate < 0 else 'more'} days of loss**. The coefficient is {slope.estimate:.3f} days per 100 m, with nominal 95% CI [{slope.ci95_low:.3f}, {slope.ci95_high:.3f}] and p = {slope.p_value_nominal:.4f}. This is an association, not proof that altitude caused the difference. Site histories, spatial dependence and the station selection limit inference.

![Measured exploratory analysis](figures/checkpoint_measured_eda.png)

## SQ1: regressions and predictive checks

The outcome is the older ten-winter mean minus the recent ten-winter mean. Positive values mean fewer recent snow days. Elevation is centred at 1,500 m and measured in units of 100 m. The observed model has one row per station, not 400 independent rows. Its country term cannot be estimated because all its stations are Swiss.

The model demonstration has {count} reviewed access-point locations and {len(pd.read_csv(data / 'model_resort_winters_checkpoint.csv'))} complete resort winters. It contains {grid_count} distinct returned weather-model points for the regressions. Shared model points, if any, are represented once. The sample was selected by named areas and elevation coverage before downloading snow outcomes. It is a convenience sample, not a representative country sample. Cross-border source systems are excluded.

For the country models, Switzerland is the reference. A country intercept contrast refers to 1,500 m; an interaction is the difference in slope per 100 m from Switzerland. Country-specific lines are drawn only inside each country's sampled elevation range. Classical tests are exploratory; geographic dependence and the small sample limit their interpretation.

{markdown_table(metrics_display)}

Five-fold predictions are produced by fitting on the other folds. Country folds are stratified; the measured Swiss folds are shuffled station folds. The baseline predicts the training-fold mean. A model that does not improve on this baseline has weak predictive value, even if in-sample R² is positive. In this run, interactions raise in-sample R² from {additive_metric.r_squared:.3f} to {interaction_metric.r_squared:.3f}, while five-fold RMSE changes from {additive_metric.rmse_5fold_days:.2f} to {interaction_metric.rmse_5fold_days:.2f} days. The more complex fit is therefore not automatically the better predictor. The measured elevation model has five-fold RMSE {measured_metric.rmse_5fold_days:.2f} days versus {measured_metric.rmse_5fold_training_mean_days:.2f} for the training-mean baseline.

Only one measured station lies at or above 2,000 m. We show it descriptively but do not calculate a three-band measured ANOVA with a one-station group. The pre-specified below/at-least-1,500 m comparison has 11 and 9 stations and is reported separately. Detailed coefficients, nominal intervals/p-values, ANOVA and the interaction test are in `data/processed/snow_checkpoint_*.csv`.

![Four-country model demonstration](figures/checkpoint_country_model_eda.png)

![Regression diagnostics](figures/checkpoint_regression_diagnostics.png)

## SQ2: do the model estimates agree with the measurements?

The original complete 400-case comparison overcounts snow by **{source_metrics.bias_days:.1f} days per winter on average**. The mean measured loss is {periods.observed_lost_days:.1f} days, versus {periods.model_lost_days:.1f} modelled days. A model can produce complete data while missing the measured changes.

{markdown_table(tests_display, digits=5)}

These tests use one value per station (n=20), not 400 independent locations. Pearson and Spearman describe association; neither establishes agreement. A non-significant correlation is not proof of no relationship, and a paired mean-error test does not validate individual predictions. The observed/model change patterns remain poorly matched. The station bootstrap resamples whole station summaries, retains the repeated-winter structure, and still does not eliminate spatial dependence or make these records homogenised climate series.

![Comparison of modelled and measured changes](figures/checkpoint_station_change_tests.png)

**Consequences:** use the Swiss measured result as a stated subset. Treat country-model outputs as a demonstration and sensitivity check. Do not promote their 100-day categories to validated natural-snow risk, a calibrated price determinant, or evidence that snow conditions caused lift closures.

## Map and coverage

Open [the standalone interactive map](ski_resorts_closures_map.html) after downloading it, or run the new notebook to view it. Leaflet/jQuery are bundled and the default outlines do not require a tile service.

- {len(map_result['resorts'])} selected analysis areas are shown using the same inclusion flag as the price analysis. The {count} model-study locations retain their independent source-reviewed extraction points, so plotted model results remain paired with the locations actually queried. Coordinate review does not certify snow depth at the minimum ski elevation. Other retained entries remain excluded from this layer; the source roster itself is preserved.
- **{int(located)}/{len(closures)} extracted closure records** have approximate municipality/locality positions. The remaining {len(closures)-int(located)} ambiguous records are retained in `closure_locations_unresolved.csv` and are not plotted. Search aliases and their reasons are explicit; source municipality wording is preserved.
- Purple/brown points represent abandoned/temporarily closed facilities. Several facilities may share a municipality point. Positions identify municipalities/localities, not individual lift GPS coordinates.
- The closure table is the group's **184-record extracted sample**, not a complete census of Italian closures. It includes places outside the Alps, shown in the interactive map.
- The model-change layer and optional Swiss-measurement layer have distinct source/time definitions. Model resort counts use a daily maximum; measured station counts and the model–station comparison use 06:00 UTC.

![Static location overview](figures/checkpoint_locations_map.png)

## IDs and database handover to Luca

All {len(crosswalk)} original pilot entries now have a documented current canonical ID, covering {crosswalk.canonical_resort_id.nunique()} source areas. Zermatt and Cervinia remain two gateways of one connected cross-border system. Preserve their gateway information; do not count them as independent ski areas.

{markdown_table(join_audit)}

New tables in `db/sci_alpi.db` have the `checkpoint_` prefix, plus `pilot_resort_id_crosswalk`. Before checkpoint integration, an explicit audited step synchronises only `resort_roster.latitude` and `.longitude` with the repaired CSV; all other team values and tables are preserved. The 24 model summaries join one-to-one to `resort_roster`. `checkpoint_data_quality` records the limits. No validated `risk_class` was generated and no original snow table was silently replaced.

The coordinate refresh was verified in the local analysis workspace, but this update does not republish the complete database binary. Run the checkpoint runner or Run All in `03.3` to refresh your local SQLite copy; the update code and coordinate-only audit are in the repository.

The notebook displays SQLite JOIN/GROUP BY results. The qualified checkpoint tables and latest roster positions still need loading into a running PostgreSQL instance through Luca's workflow; that live instance has not been refreshed here. Resort repairs and verified hotel/slope/lift inputs are documented in `integration_log.md`. The exchange-rate decision remains open.

## Reproduction and remaining scientific limits

Open `notebooks/03.3_matthias_checkpoints.ipynb` and choose Run All. Saved results are included. The default run has no API download. `python src/run_snow_checkpoints.py` rebuilds tables, figures, map, report and qualified SQLite tables from the committed inputs.

Download commands are explicit and cached: `python src/checkpoint_sample.py --prepare --download` and `python src/closure_locations.py --download`. Use the original documented API limits; a failed batch preserves published outputs. Model responses are checked for exact hourly seasons, finite non-negative snow in metres and correct UTC dates/settings; missing values never become zero-snow days.

A metadata screen of the ECA&D snow archive found no Italian station above 1,000 m that spanned both target endpoints in the reviewed catalogue. We did not silently shorten 2016–2025 to fit the alternative archive. This endpoint screen is not itself a daily-completeness validation. Audit: `alternative_station_coverage_audit.csv`.

CERRA and CERRA-Land are separate products. The earlier Open-Meteo CERRA test lacked winter 2025. {cerra_update} The original full-resort scientific conclusions remain open.

## Sources

- Team task plan (25 November EDA/map; 2 December SQ1/SQ2): https://drive.google.com/file/d/1KOdo6FT4GiZrn5h4tROa-_DfBwYe2cCg/view
- Luca's updated shared task summary, read 25 November: https://docs.google.com/document/d/19o67hhBiRbzieY01oCaL3jXeIBkxtnrU1EbvMDoKJGo/edit
- Skiresort access-page URLs and hashes: `checkpoint_resorts_24.csv`; original resort roster and source records are preserved.
- Open-Meteo Historical API, ECMWF/Copernicus ERA5-Land: https://open-meteo.com/en/docs/historical-weather-api ; individual query URLs/hashes are in the model panel.
- MeteoSwiss measurement metadata: https://opendatadocs.meteoswiss.ch/a-data-groundbased/a5-manual-precipitation-stations ; `hto000d0` is morning depth in cm.
- Legambiente Nevediversa 2026: original group extraction and page references in `legambiente_closures.csv`; geocoding via https://nominatim.openstreetmap.org and © OpenStreetMap contributors, ODbL.
- Natural Earth country outlines, public domain; Leaflet, BSD-2-Clause; jQuery/Folium, MIT. Bundled map assets retain their licence texts.
- ECA&D station/source catalogue: https://www.ecad.eu/dailydata/predefinedseries.php ; Klein Tank et al. (2002), International Journal of Climatology 22, 1441–1453. Used here for the availability audit, not for invented observations.
'''
    (root / "docs/matthias_checkpoint_report.md").write_text(text)
    brief = f'''# Matthias: what I can show the group now

**Current follow-up, 11 December:** Group 4. The original and V2 winter checks are complete, with V2 MAE 48.85 versus original 48.05 days. Finer values did not improve count accuracy. Real local PostgreSQL execution is now documented. Video work is deferred; see [the current final report](final_project_report.md) and [meeting sheet](next_group_meeting_20261211.md). The checkpoint history below is retained for reproducibility.

**Saved workflow refreshed, 29 November:** both runners complete on the repaired resort table. The checkpoint notebook now has 10 code cells, including the imported CERRA review, evaluated with HTTP disabled. The host blocks Jupyter kernel sockets, so this verification used IPython cell-by-cell in one process. The earlier nine-cell station notebook remains available separately.

**My part:** snow charts/map, the elevation-and-country regression, and checking whether the weather model agrees with real snow measurements.

- The Swiss measurements show **{periods.observed_lost_days:.1f} fewer snow days per winter** in the selected 20-station sample. Lower stations lost more; the regression associates +100 m with about {abs(slope.estimate):.1f} fewer days of loss.
- The model check is a real finding: it counts about **{source_metrics.bias_days:.0f} extra snow days** and does not reproduce the measured change well. We should not call its raw counts reliable resort risk.
- The country regression is implemented on **{count} source-checked model reference areas**, six per country. It demonstrates the method and its limits; it is not a validated conclusion about all four countries.
- The interactive map combines {len(map_result['resorts'])} selected analysis ski areas, the model reference sample and {int(located)} approximately located closure records. {len(closures)-int(located)} ambiguous closure entries remain listed and unplotted.
- I fixed the pilot-ID crosswalk: {len(crosswalk)} entries now join to {crosswalk.canonical_resort_id.nunique()} current source areas. The map uses the corrected positions. The checkpoint runner/Run All applies the explicit latitude/longitude-only refresh to local SQLite, preserving other team values; the whole database binary is not republished. New results are in clearly labelled checkpoint tables.

**Open:** `notebooks/03.3_matthias_checkpoints.ipynb` → Run All. Tables and figures appear below the cells. The separate [map file](ski_resorts_closures_map.html) opens after downloading it.

**What still needs a team decision:** how to obtain/validate snow estimates suitable for the full resort study. The original scientific country comparison and risk-based price/closure conclusions remain open. [Full report](matthias_checkpoint_report.md).

**Copernicus:** {cerra_update}
'''
    (root / "docs/matthias_group_update.md").write_text(brief)
    return text
