"""Verify a CERRA handover and reproduce a qualified one-winter station review."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cerra_land import DATASET, cache_target, compare_winter, expected_times, monthly_requests, validate_header
from export_cerra_screening import DEPTH_COLUMNS, HEADER_KEYS, digest
from snow_checkpoint_report import markdown_table
from snow_validation import WINTERS, distance_km, project_root

PREFIX = "cerra_land_2025"


def precision_check(values):
    values = np.asarray(values, dtype=float)
    if not len(values) or not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Precision review needs finite, non-negative depths.")
    unique = np.unique(values)
    fraction = float(np.isclose(values / .125, np.round(values / .125), rtol=0, atol=1e-8).mean())
    return {"unique_depths": len(unique), "fraction_on_0_125m_lattice": fraction,
            "coarse_lattice_flag": bool(len(unique) >= 4 and fraction >= .999),
            "minimum_depth_m": float(unique[0]), "maximum_depth_m": float(unique[-1]),
            "smallest_qualifying_depth_m": float(unique[unique >= .30][0]) if (unique >= .30).any() else None,
            "interpretation": "Observed spacing is a diagnostic, not proof of the provider issue or its cause."}


def check_tables(root, daily, saved, winter):
    if set(daily) != DEPTH_COLUMNS or daily.isna().any().any():
        raise ValueError("Invalid daily schema or missing data.")
    if (not np.isfinite(daily[["grid_lat", "grid_lon", "grid_distance_km"]].to_numpy(dtype=float)).all()
            or not daily.grid_lat.between(-90, 90).all() or not daily.grid_lon.between(-180, 180).all()
            or not daily.grid_elevation_verified.astype(str).str.lower().isin(["false", "0"]).all()):
        raise ValueError("Invalid or unsupported grid metadata.")
    if daily.groupby("station_id").grid_distance_km.nunique().gt(1).any():
        raise ValueError("Grid distance must remain fixed for a station.")
    computed = compare_winter(root, daily, winter)
    if set(saved) != set(computed):
        raise ValueError("Comparison schema differs from the defined screening.")
    try:
        pd.testing.assert_frame_equal(saved[computed.columns].sort_values("station_id").reset_index(drop=True),
            computed.sort_values("station_id").reset_index(drop=True), check_dtype=False, rtol=0, atol=1e-8)
    except AssertionError:
        raise ValueError("Comparison does not reproduce from daily depths and the committed references.") from None
    actual_distance = distance_km(computed.lat, computed.lon, computed.grid_lat, computed.grid_lon)
    if not np.allclose(actual_distance, computed.grid_distance_km, rtol=0, atol=1e-6):
        raise ValueError("Reported grid distances do not match the station/grid coordinates.")
    return computed


def read_handover(root, path):
    """Read a bounded, allowlisted ZIP without extracting paths or executing content."""
    root, path = Path(root), Path(path)
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if (len(entries) != 13 or len({i.filename for i in entries}) != len(entries)
                or sum(i.file_size for i in entries) > 20_000_000):
            raise ValueError("Unexpected or oversized handover archive.")
        manifest = json.loads(archive.read("manifest.json"))
        if set(manifest) != {"schema_version", "dataset", "winter_ending", "status", "n_station_days",
                             "files_sha256", "reference_files_sha256", "metrics_recomputed_from_daily_table", "limitation"}:
            raise ValueError("Unexpected handover-manifest fields.")
        winter = manifest.get("winter_ending")
        if manifest.get("schema_version") != 1 or manifest.get("dataset") != DATASET or winter != 2025:
            raise ValueError("Expected the defined 2025 CERRA-Land handover schema.")
        expected = {"manifest.json", f"winter_{winter}_station_depths.csv", f"winter_{winter}_station_comparison.csv"}
        requests = monthly_requests(winter)
        for item in requests:
            key = cache_target(root, item["request"]).stem
            expected.update({f"receipts/{key}.json", f"inspections/{key}.inspection.json"})
        if {i.filename for i in entries} != expected or set(manifest.get("files_sha256", {})) != expected - {"manifest.json"}:
            raise ValueError("Archive paths do not match the handover allowlist.")
        payloads = {name: archive.read(name) for name in expected - {"manifest.json"}}
        if any(digest(value) != manifest["files_sha256"][name] for name, value in payloads.items()):
            raise ValueError("A handover payload hash does not match its manifest.")
    references = {name: digest((root / "data/processed" / name).read_bytes()) for name in
                  ("meteoswiss_station_winters.csv", "snow_station_validation.csv")}
    if references != manifest.get("reference_files_sha256"):
        raise ValueError("Committed reference files differ from the handover references.")
    daily = pd.read_csv(BytesIO(payloads[f"winter_{winter}_station_depths.csv"]))
    saved = pd.read_csv(BytesIO(payloads[f"winter_{winter}_station_comparison.csv"]))
    computed = check_tables(root, daily, saved, winter)
    if len(daily) != manifest.get("n_station_days"):
        raise ValueError("Manifest station-day count differs from the daily table.")
    headers, sources = [], []
    for item in requests:
        request, month = item["request"], item["calendar_month"]
        key = cache_target(root, request).stem
        receipt = json.loads(payloads[f"receipts/{key}.json"])
        inspection = json.loads(payloads[f"inspections/{key}.inspection.json"])
        allowed = expected_times(request)
        if any(x.get("dataset") != DATASET or x.get("request") != request for x in (receipt, inspection)):
            raise ValueError("Source dataset or request selection mismatch.")
        response_hash = receipt.get("response_sha256", "")
        if (len(response_hash) != 64 or any(c not in "0123456789abcdef" for c in response_hash)
                or inspection.get("response_sha256") != response_hash
                or inspection.get("fields_checked") != len(allowed)
                or inspection.get("n_station_points") != len(computed)
                or not str(inspection.get("status", "")).startswith("file_structure_checked")):
            raise ValueError("Source receipt and inspection do not agree.")
        fields = inspection.get("fields", [])
        if not isinstance(fields, list) or any(not isinstance(header, dict) or not set(header).issubset(HEADER_KEYS) for header in fields):
            raise ValueError("Unexpected GRIB-header metadata fields.")
        checked = [validate_header(header, allowed) for header in fields]
        if len(checked) != len(allowed) or set(checked) != set(allowed):
            raise ValueError("Source header times are incomplete or duplicated.")
        headers.extend({**header, "calendar_month": month, "raw_response_sha256": response_hash} for header in fields)
        sources.append({"calendar_month": month, "request_id": key, "raw_response_sha256": response_hash,
                        "fields_checked": len(fields), "retrieved_utc": receipt.get("retrieved_utc", "not supplied")})
    if {header.get("md5GridSection") for header in headers} != set(daily.grid_id):
        raise ValueError("Daily extraction grid differs from the retained header grid.")
    for model in ("cerra_land", "era5_land"):
        error = computed[f"{model}_error_days"]
        reported = [m for m in manifest.get("metrics_recomputed_from_daily_table", []) if m.get("model") == model]
        target = [float(error.mean()), float(error.abs().mean()), float(np.sqrt(np.mean(error**2)))]
        if len(reported) != 1 or reported[0].get("n_stations") != len(error) or not np.allclose(
                [reported[0].get(key, np.nan) for key in ("bias_days", "mae_days", "rmse_days")], target, rtol=0, atol=1e-8):
            raise ValueError("Manifest model metrics do not reproduce.")
    manifest["archive_sha256"] = digest(path.read_bytes())
    return daily, computed, pd.DataFrame(headers), pd.DataFrame(sources), manifest, payloads


def analyse(root, daily, comparison, manifest):
    root = Path(root); output = root / "data/processed"
    comparison = check_tables(root, daily, comparison, 2025)
    comparison["elevation_band"] = np.where(comparison.elev_m < 1500, "below_1500m", "at_least_1500m")
    for model in ("cerra_land", "era5_land"):
        comparison[f"{model}_absolute_error_days"] = comparison[f"{model}_error_days"].abs()
    comparison["mae_improvement_days"] = comparison.era5_land_absolute_error_days - comparison.cerra_land_absolute_error_days
    comparison["comparison_result"] = np.select([comparison.mae_improvement_days > 0, comparison.mae_improvement_days < 0],
                                                 ["cerra_better", "cerra_worse"], default="tie")
    rows, elevation = [], []
    for model in ("cerra_land", "era5_land"):
        error = comparison[f"{model}_error_days"]
        rows.append({"winter": 2025, "model": model, "n_stations": len(error), "bias_days": error.mean(),
                     "mae_days": error.abs().mean(), "rmse_days": np.sqrt(np.mean(error**2)),
                     "evidence_status": "daily_table_recomputed; one_winter_only; precision_and_elevation_unresolved"})
        for band, group in comparison.groupby("elevation_band"):
            e = group[f"{model}_error_days"]
            elevation.append({"winter": 2025, "model": model, "elevation_band": band, "n_stations": len(e),
                              "bias_days": e.mean(), "mae_days": e.abs().mean(), "rmse_days": np.sqrt(np.mean(e**2))})
    metrics = pd.DataFrame(rows)
    precision = precision_check(daily.snow_depth_m)
    sensitivity = pd.DataFrame([{"station_id": station, "threshold_m": threshold,
                                "model_days": int((group.snow_depth_m >= threshold).sum())}
                               for station, group in daily.groupby("station_id") for threshold in (.25, .30, .375)])
    audit = {"winter_ending": 2025, "n_stations": len(comparison), "station_days": len(daily),
             "archive_sha256": manifest["archive_sha256"], "handover_hashes_and_reference_files_verified": True,
             "daily_counts_and_error_metrics_recomputed": True, "raw_grib_redecoded_here": False,
             "grid_elevation_verified": False, "validated_for_resort_risk_or_trends": False,
             "comparison_results": comparison.comparison_result.value_counts().to_dict(),
             "precision": precision,
             "decision": "hold_bulk_resort_or_trend_use_pending_precision_and_siting_review"}
    headers = pd.read_csv(output / f"{PREFIX}_header_audit.csv")
    audit["retained_header_count"] = len(headers)
    audit["retained_bits_per_value"] = sorted(map(int, headers.bitsPerValue.unique()))
    packing_path = output / f"{PREFIX}_reported_packing_audit.csv"
    if packing_path.is_file():
        reported = pd.read_csv(packing_path)
        audit["account_side_packing_check"] = {
            "evidence_status": "reported_terminal_screenshot; not independently redecoded here",
            "visible_months": reported.calendar_month.tolist(),
            "scope": "first field of each visible month; selected station points only",
            "visible_max_full_vs_elements_m": float(reported.full_vs_elements_max_abs_m_reported.max()),
            "visible_max_full_vs_saved_m": float(reported.full_vs_saved_max_abs_m_reported.max())}
    comparison.to_csv(output / f"{PREFIX}_station_review.csv", index=False)
    metrics.to_csv(output / f"{PREFIX}_metrics.csv", index=False)
    pd.DataFrame(elevation).to_csv(output / f"{PREFIX}_elevation_summary.csv", index=False)
    sensitivity.to_csv(output / f"{PREFIX}_threshold_sensitivity.csv", index=False)
    (output / f"{PREFIX}_quality_audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")
    make_figure(root, comparison, precision)
    write_report(root, comparison, metrics, audit, sensitivity)
    return comparison, metrics, audit


def make_figure(root, comparison, precision):
    ordered = comparison.sort_values("cerra_land_error_days")
    fig, axes = plt.subplots(1, 2, figsize=(13, 8), gridspec_kw={"width_ratios": [1.2, 1]})
    y = np.arange(len(ordered))
    axes[0].barh(y-.18, ordered.era5_land_error_days, height=.35, label="ERA5-Land", color="#aebbc4")
    axes[0].barh(y+.18, ordered.cerra_land_error_days, height=.35, label="CERRA-Land", color="#17667d")
    axes[0].set_yticks(y, ordered.station_name, fontsize=9)
    axes[0].axvline(0, color="#263746", linewidth=.8)
    axes[0].set_xlabel("Model minus observed snow days")
    axes[0].set_title("Errors go in both directions")
    axes[1].plot([0,136],[0,136], color="#83939e", linestyle="--", label="Exact agreement")
    axes[1].scatter(comparison.snow_days_30cm, comparison.era5_land_days_06utc, color="#aebbc4", label="ERA5-Land", s=35)
    axes[1].scatter(comparison.snow_days_30cm, comparison.cerra_land_days_06utc, color="#17667d", label="CERRA-Land", s=35)
    for row in comparison.loc[comparison.station_id.isin(["ABO","DAV","WFJ"])].itertuples():
        axes[1].annotate(row.station_id,(row.snow_days_30cm,row.cerra_land_days_06utc),xytext=(4,5),textcoords="offset points",fontsize=9)
    axes[1].set(xlabel="Observed days with at least 30 cm",ylabel="Model days with at least 30 cm",xlim=(-5,145),ylim=(-5,145))
    axes[1].set_title("One winter, 20 selected Swiss stations")
    for axis in axes:
        axis.spines[["top","right"]].set_visible(False)
    fig.suptitle("CERRA-Land 2024/25: lower average error, large station mismatches", fontsize=14, fontweight="bold")
    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5,.94), ncol=3, fontsize=9)
    note = "Coarse 12.5 cm depth steps detected." if precision["coarse_lattice_flag"] else "No complete 12.5 cm lattice detected in this sample."
    fig.text(.5,.015,f"Counts: 1 Dec 2024–15 Apr 2025, 06 UTC, depth ≥ 30 cm. {note}\nTable arithmetic verified; raw GRIB not re-decoded here. Grid elevation and long-term reliability remain unvalidated.",ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.065,1,.88))
    fig.savefig(Path(root) / "docs/figures/cerra_land_2025_station_review.svg", bbox_inches="tight")
    plt.close(fig)


def write_report(root, comparison, metrics, audit, sensitivity):
    table = comparison[["station_name","elev_m","snow_days_30cm","cerra_land_days_06utc","era5_land_days_06utc","cerra_land_error_days","comparison_result"]].copy()
    table.columns = ["Station","Height m","Observed days","CERRA days","ERA5 days","CERRA error","Comparison"]
    precision = audit["precision"]
    by_model = metrics.set_index("model")
    improvement = 100 * (1 - by_model.loc["cerra_land", "mae_days"] / by_model.loc["era5_land", "mae_days"])
    shift = sensitivity.groupby("threshold_m").model_days.sum().loc[.25] - sensitivity.groupby("threshold_m").model_days.sum().loc[.30]
    worst = comparison.reindex(comparison.cerra_land_error_days.abs().sort_values(ascending=False).index).head(6)
    examples = "; ".join(f"{r.station_name}: {r.cerra_land_days_06utc} modelled versus {r.snow_days_30cm} measured ({r.cerra_land_error_days:+d})" for r in worst.itertuples())
    precision_text = (f"All {audit['station_days']:,} supplied depths occupy **{precision['unique_depths']} values on a 0.125 m (12.5 cm) lattice**, from {precision['minimum_depth_m']} to {precision['maximum_depth_m']} m. In these data the 0.30 m rule is equivalent to requiring at least {precision['smallest_qualifying_depth_m']} m, because no intermediate values occur."
                      if precision["coarse_lattice_flag"] else "The complete 0.125 m lattice diagnostic is not triggered in this sample; that alone does not establish original source precision.")
    elevation_table = pd.read_csv(Path(root) / "data/processed" / f"{PREFIX}_elevation_summary.csv")
    packing_note = "The actual cached files' packing parameters and full-array versus point decoding still need checking."
    if "account_side_packing_check" in audit:
        packing_note = ("**Account-side check received:** the visible February–April first-field results report 24-bit `grid_simple` packing, "
                        "a nominal step of about 0.0000305 m, and zero difference between full-array decoding, point decoding and saved values "
                        "at the selected station points. Thus no point-reading/CSV discrepancy was found in those inspected fields. "
                        "The coarse station values already occur in the decoded downloaded fields; the much finer encoding capacity does not establish original source precision. "
                        "Earlier quantisation followed by finer repacking is a hypothesis, not a verified cause. The screenshot shows only three of the five monthly lines; "
                        "this is not a recheck of every field or independent raw decoding in this workspace. Details are retained in `cerra_land_2025_reported_packing_audit.csv`. "
                        "The existing [technical support question](cerra_land_provider_question.md) records the reproducible issue and submitted status. "
                        "This reconstruction does not check a live support ticket or publish private follow-up correspondence.")
    text = f'''# CERRA-Land 2025: verified station-table review

29 November 2026. The handover's 12 payload hashes and two reference-file hashes agree; all **{len(comparison)} stations × 136 days = {audit['station_days']} records** are present. Recomputing the 30 cm, 06 UTC counts reproduces the uploaded comparison and summary metrics. The ZIP retains headers/source hashes, not raw GRIB fields, so raw decoding has not been independently repeated here.

{markdown_table(metrics[["model","n_stations","bias_days","mae_days","rmse_days"]])}

Bias is model minus observation in snow days. CERRA-Land's mean absolute error is about {improvement:.1f}% lower than ERA5-Land for this particular winter. Across stations, the comparison is **{audit['comparison_results'].get('cerra_better',0)} better, {audit['comparison_results'].get('cerra_worse',0)} worse and {audit['comparison_results'].get('tie',0)} tied**. A smaller mean signed bias can partly reflect cancellation, not agreement at every station.

![Verified station comparison](figures/cerra_land_2025_station_review.svg)

## Main mismatches

Largest absolute mismatches: {examples}. The selected cells are about {comparison.grid_distance_km.min():.1f}–{comparison.grid_distance_km.max():.1f} km away, but their elevations are unverified. We cannot establish how much of each error is due to orography, station siting, model processes or precision from this handover alone.

The elevation split is descriptive for these selected stations, not an Alpine-wide effect. At the nine higher stations, CERRA-Land's MAE is slightly smaller but RMSE is larger than ERA5-Land's; improvement is not uniform across metrics or sites.

{markdown_table(elevation_table)}

## Precision concern: not resolved by a 24-bit header

{precision_text} Using 0.25 m instead adds {shift} station-days in total, or {shift/len(comparison):.2f} days per station on average. This is a **different-threshold sensitivity**, not a corrected 30 cm indicator or evidence that the additional days truly had at least 30 cm.

The retained {audit['retained_header_count']} headers report bits-per-value values {audit['retained_bits_per_value']}. ECMWF's official guide documents a 12-versus-24-bit conversion problem for 1 May 2021–31 July 2025 and planned replacement files. The observed lattice is compatible with coarse precision, but this does **not prove** that documented issue is its cause, or prove that these files were or were not regenerated.

{packing_note}

`python src/audit_cerra_packing.py` remains a reproducible local-only check of the first field of each monthly cache. It submits no request. It need not be repeated just because this report was updated. Keep the raw grids; do not delete or replace them based on the lattice flag.

Official source checked 29 November 2026: [CERRA-Land user guide, Known issues](https://confluence.ecmwf.int/spaces/CKB/pages/278548151/CERRA-Land+surface+reanalysis+Data+User+Guide).

## Decision for this project

Keep these files and this review as a completed **one-winter model-quality result**. Hold full-resort downloads, risk classification and decade-change claims until precision and grid-elevation/site representation are reviewed. Do not subtract the average bias from every resort or select a threshold merely because it fits these observations better. An earlier winter and held-out evaluation may later be needed; this one winter does not validate long-term changes or other countries.

The existing measured 20-winter Swiss findings remain separate and available for the checkpoint. This review supplies a concrete answer to the model-validation question; it does not supply validated snow risk for Luca's price or closure models.

## All stations

{markdown_table(table, digits=0)}

## Reproduction

`python src/cerra_screening_analysis.py` rebuilds this review from the committed daily/comparison inputs without network access. `--handover PATH` verifies and imports a new copy of the specific 2025 archive first. Source and quality metadata are in `cerra_land_2025_handover_manifest.json`, `cerra_land_2025_source_audit.csv`, `cerra_land_2025_header_audit.csv` and `cerra_land_2025_quality_audit.json`. Source archive SHA-256: `{audit['archive_sha256']}`. No credentials, raw GRIB binaries or resort risk classes are imported.
'''
    (Path(root) / "docs/cerra_land_2025_station_review.md").write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--handover", type=Path)
    args = parser.parse_args(); root = project_root(Path(__file__).resolve().parent); output = root / "data/processed"
    if args.handover:
        daily, comparison, headers, sources, manifest, payloads = read_handover(root, args.handover)
        (output / f"{PREFIX}_station_depths.csv").write_bytes(payloads["winter_2025_station_depths.csv"])
        (output / f"{PREFIX}_station_comparison.csv").write_bytes(payloads["winter_2025_station_comparison.csv"])
        headers.to_csv(output / f"{PREFIX}_header_audit.csv", index=False)
        sources.to_csv(output / f"{PREFIX}_source_audit.csv", index=False)
        manifest["derived_files_sha256"] = {f"{PREFIX}_{suffix}.csv": digest((output / f"{PREFIX}_{suffix}.csv").read_bytes())
                                            for suffix in ("header_audit", "source_audit")}
        (output / f"{PREFIX}_handover_manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    else:
        daily, comparison, manifest = read_saved(root)
    comparison, metrics, audit = analyse(root, daily, comparison, manifest)
    print(metrics[["model","bias_days","mae_days","rmse_days"]].round(3).to_string(index=False))
    print("Precision:", audit["precision"])
    print("Ready: docs/cerra_land_2025_station_review.md. No download requested; no resort risk promoted.")


def read_saved(root):
    output = Path(root) / "data/processed"
    manifest = json.loads((output / f"{PREFIX}_handover_manifest.json").read_text())
    for name in ("meteoswiss_station_winters.csv", "snow_station_validation.csv"):
        if digest((output / name).read_bytes()) != manifest["reference_files_sha256"][name]:
            raise ValueError("A saved reference hash changed; inspect inputs before rebuilding.")
    for suffix in ("station_depths", "station_comparison"):
        if digest((output / f"{PREFIX}_{suffix}.csv").read_bytes()) != manifest["files_sha256"][f"winter_2025_{suffix}.csv"]:
            raise ValueError("A saved CERRA input hash changed; inspect inputs before rebuilding.")
    expected = {f"{PREFIX}_{suffix}.csv" for suffix in ("header_audit", "source_audit")}
    if set(manifest.get("derived_files_sha256", {})) != expected or any(
            digest((output / name).read_bytes()) != manifest["derived_files_sha256"][name] for name in expected):
        raise ValueError("Saved source/header metadata hashes differ; inspect inputs before rebuilding.")
    return pd.read_csv(output / f"{PREFIX}_station_depths.csv"), pd.read_csv(output / f"{PREFIX}_station_comparison.csv"), manifest


def rebuild_saved_review(root):
    return analyse(root, *read_saved(root))


if __name__ == "__main__":
    main()
