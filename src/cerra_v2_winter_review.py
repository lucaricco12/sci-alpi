"""Recheck the received V2 winter against saved stations and original CERRA.

No API access. Original member bytes and their hashes are retained separately.
The ZIP has extracted values/header receipts, not GRIB for a fresh decode.
"""
from __future__ import annotations

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np
import pandas as pd

from cerra_land import DATASET, compare_winter, expected_times, monthly_requests, validate_header
from cerra_v2_check import v2_request
from cerra_v2_review import sha
from snow_validation import project_root

STEM = "v2_winter_2025"
SAVED = "data/processed/cerra_land_v2_winter_2025"
SUMMARY_COUNTS = "data/processed/cerra_land_v2_2025_station_counts.csv"
SUMMARY_METRICS = "data/processed/cerra_land_v2_2025_metrics.csv"
MONTHS = ("2024-12", "2025-01", "2025-02", "2025-03", "2025-04")
MEMBERS = tuple(m + "_inspection.json" for m in MONTHS) + (
    STEM + "_station_depths.csv", STEM + "_station_comparison.csv",
    STEM + "_summary.json", "manifest.json")


def read_handover(path):
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) != len(MEMBERS) or {x.filename for x in entries} != set(MEMBERS):
            raise ValueError("Winter ZIP must contain exactly the nine expected files, without duplicate/extra entries.")
        if any(x.file_size > 2_000_000 or x.flag_bits & 1 for x in entries):
            raise ValueError("Winter handover cannot contain large or encrypted members.")
        return {name: archive.read(name) for name in MEMBERS}


def assert_frame(actual, expected, label):
    if set(actual.columns) != set(expected.columns):
        raise ValueError(label + " columns differ.")
    try:
        pd.testing.assert_frame_equal(actual[expected.columns].reset_index(drop=True),
                                      expected.reset_index(drop=True), check_dtype=False,
                                      check_exact=False, rtol=0, atol=1e-10)
    except AssertionError:
        raise ValueError(label + " differs from the recomputed values.") from None


def metric_row(name, comparison, column):
    errors = comparison[column].to_numpy(float)
    return {"model": name, "bias_days": float(errors.mean()),
            "mae_days": float(np.abs(errors).mean()),
            "rmse_days": float(np.sqrt(np.mean(errors**2))), "n_stations": len(errors)}


def validate_payloads(root, payloads):
    if set(payloads) != set(MEMBERS):
        raise ValueError("Missing or unexpected winter member.")
    manifest = json.loads(payloads["manifest.json"])
    if set(manifest) != set(MEMBERS) - {"manifest.json"} or any(sha(payloads[n]) != h for n, h in manifest.items()):
        raise ValueError("Winter member hashes disagree with the manifest.")
    reported = json.loads(payloads[STEM + "_summary.json"])
    requests = [v2_request(root, [t.date() for t in expected_times(x["request"])]) for x in monthly_requests(2025)]
    if (reported.get("version") != "2" or reported.get("winter") != 2025
            or reported.get("requests") != requests or reported.get("resort_risk_validated") is not False):
        raise ValueError("Winter summary is not the explicit V2 selection and limited scope.")
    fields, responses = [], {}
    for month, request in zip(MONTHS, requests):
        inspection = json.loads(payloads[month + "_inspection.json"])
        expected = expected_times(request)
        headers = inspection.get("fields", [])
        response = inspection.get("response_sha256", "")
        if (inspection.get("dataset") != DATASET or inspection.get("request") != request
                or inspection.get("fields_checked") != len(expected) or len(headers) != len(expected)
                or inspection.get("n_station_points") != 20 or not re.fullmatch("[0-9a-f]{64}", response)):
            raise ValueError("Monthly V2 inspection/request/hash is inconsistent.")
        times = [validate_header(h, expected) for h in headers]
        if len(set(times)) != len(expected) or set(times) != set(expected):
            raise ValueError("Monthly inspection has missing or duplicate fields.")
        if any(pd.Timestamp(h.get("valid_time_utc")) != t for h, t in zip(headers, times)):
            raise ValueError("Reported field timestamp disagrees with the GRIB header receipt.")
        fields.extend(headers)
        responses[month] = response
    daily = pd.read_csv(BytesIO(payloads[STEM + "_station_depths.csv"]))
    comparison = compare_winter(root, daily, 2025).sort_values("station_id").reset_index(drop=True)
    if len(daily) != 2720 or daily.grid_elevation_verified.ne(False).any():
        raise ValueError("Expected 2720 station days without a certified grid elevation.")
    grid_ids = {f["md5GridSection"] for f in fields}
    if set(daily.grid_id) != grid_ids or len(grid_ids) != 1:
        raise ValueError("Daily grid identity differs from monthly header receipts.")
    table = pd.read_csv(BytesIO(payloads[STEM + "_station_comparison.csv"]))
    assert_frame(table.sort_values("station_id"), comparison, "Reported station comparison")
    new_metrics = [metric_row(model, comparison, model + "_error_days") for model in ("cerra_land", "era5_land")]
    assert_frame(pd.DataFrame(reported.get("metrics", [])), pd.DataFrame(new_metrics), "Reported metrics")
    original = pd.read_csv(Path(root) / "data/processed/cerra_land_2025_station_depths.csv")
    original_comparison = compare_winter(root, original, 2025).sort_values("station_id").reset_index(drop=True)
    paired = daily.merge(original, on=["station_id", "valid_time_utc"], validate="one_to_one", suffixes=("_v2", "_v1"))
    if len(paired) != 2720 or not paired.grid_id_v2.eq(paired.grid_id_v1).all():
        raise ValueError("Original/V2 station-time-grid keys differ.")
    for column in ("grid_lat", "grid_lon", "grid_distance_km"):
        if not np.allclose(paired[column + "_v2"], paired[column + "_v1"], rtol=0, atol=1e-8):
            raise ValueError("Original/V2 grid locations or distances differ.")
    new = paired.snow_depth_m_v2.to_numpy(float)
    old = paired.snow_depth_m_v1.to_numpy(float)
    changed_class = (new >= .30) != (old >= .30)
    station_changes = comparison[["station_id", "station_name", "elev_m", "snow_days_30cm", "cerra_land_days_06utc", "cerra_land_error_days", "era5_land_days_06utc", "era5_land_error_days"]].rename(
        columns={"cerra_land_days_06utc": "v2_days", "cerra_land_error_days": "v2_error_days"})
    station_changes["v1_days"] = original_comparison.cerra_land_days_06utc.to_numpy()
    station_changes["v1_error_days"] = original_comparison.cerra_land_error_days.to_numpy()
    station_changes["v2_minus_v1_days"] = station_changes.v2_days - station_changes.v1_days
    station_changes["absolute_error_change_days"] = station_changes.v2_error_days.abs() - station_changes.v1_error_days.abs()
    models = pd.DataFrame([
        metric_row("cerra_land_v1", original_comparison, "cerra_land_error_days"),
        metric_row("cerra_land_v2", comparison, "cerra_land_error_days"),
        metric_row("era5_land", comparison, "era5_land_error_days")])
    changes = station_changes.absolute_error_change_days
    review = {"checked_on": "2026-12-10", "winter": 2025, "version": "2", "n_stations": 20,
              "n_days_per_station": 136, "n_station_days": len(daily), "n_months": 5,
              "file_hashes_verified": True, "reported_header_receipts_consistent": True,
              "binary_grib_provided_for_independent_decode": False,
              "same_station_time_grid_as_original": True, "station_counts_and_metrics_recomputed": True,
              "grid_elevation_verified": False, "resort_risk_validated": False,
              "historical_trend_validated": False, "v2_reduces_mae_in_this_winter": bool(models.mae_days.iloc[1] < models.mae_days.iloc[0]),
              "models": models.to_dict(orient="records"),
              "mae_change_v2_minus_v1_days": float(models.mae_days.iloc[1] - models.mae_days.iloc[0]),
              "n_changed_depths": int((~np.isclose(new, old, rtol=0, atol=1e-10)).sum()),
              "n_nonzero_v2": int((new > 0).sum()),
              "n_off_old_0_125m_lattice": int((~np.isclose(new/.125, np.rint(new/.125), rtol=0, atol=1e-8)).sum()),
              "all_original_depths_equal_nearest_12_5cm_rounding_of_v2": bool(np.allclose(np.rint(new/.125)*.125, old, rtol=0, atol=1e-8)),
              "max_absolute_depth_difference_cm": float(np.abs(new-old).max()*100),
              "n_changed_30cm_station_days": int(changed_class.sum()),
              "n_gained_30cm_station_days": int(((new >= .30) & (old < .30)).sum()),
              "n_lost_30cm_station_days": int(((new < .30) & (old >= .30)).sum()),
              "n_stations_better_v2": int((changes < 0).sum()), "n_stations_worse_v2": int((changes > 0).sum()),
              "n_stations_tied_v2": int((changes == 0).sum()),
              "reported_grib_response_sha256": responses,
              "payload_sha256": {name: sha(value) for name, value in payloads.items()},
              "reference_sha256": {name: sha((Path(root)/"data/processed"/name).read_bytes()) for name in (
                  "cerra_land_2025_station_depths.csv", "meteoswiss_station_winters.csv", "snow_station_validation.csv")},
              "conclusion": "Finer sampled depths do not improve 30 cm snow-day accuracy in this Swiss winter. Keep measured snow findings and separate price analysis; no all-resort snow-risk or climate-price claim."}
    return models, station_changes, review


def public_summary_tables(models, changes):
    counts = changes[["station_id", "snow_days_30cm", "v1_days", "v2_days", "v1_error_days",
                      "v2_error_days", "absolute_error_change_days"]].rename(columns={"snow_days_30cm": "measured_days"})
    metrics = models[["model", "n_stations", "bias_days", "mae_days", "rmse_days"]]
    return counts, metrics


def import_handover(root, path):
    payloads = read_handover(path)
    models, changes, review = validate_payloads(root, payloads)
    review["source_zip_sha256"] = sha(Path(path).read_bytes())
    folder = Path(root)/SAVED
    folder.mkdir(parents=True, exist_ok=True)
    for name, value in payloads.items():
        (folder/name).write_bytes(value)
    models.to_csv(folder/"model_metrics.csv", index=False)
    changes.to_csv(folder/"version_station_comparison.csv", index=False)
    counts, metrics = public_summary_tables(models, changes)
    counts.to_csv(Path(root)/SUMMARY_COUNTS, index=False)
    metrics.to_csv(Path(root)/SUMMARY_METRICS, index=False)
    (folder/"review.json").write_text(json.dumps(review, indent=2, allow_nan=False)+"\n")
    return review


def saved_review(root):
    folder = Path(root)/SAVED
    if not folder.exists():
        return None
    models, changes, current = validate_payloads(root, {name: (folder/name).read_bytes() for name in MEMBERS})
    recorded = json.loads((folder/"review.json").read_text())
    if {k:v for k,v in recorded.items() if k != "source_zip_sha256"} != current:
        raise ValueError("Saved winter review no longer agrees with its inputs.")
    assert_frame(pd.read_csv(folder/"model_metrics.csv"), models, "Saved model metrics")
    assert_frame(pd.read_csv(folder/"version_station_comparison.csv"), changes, "Saved version comparison")
    counts, metrics = public_summary_tables(models, changes)
    assert_frame(pd.read_csv(Path(root)/SUMMARY_COUNTS), counts, "Public station-count summary")
    assert_frame(pd.read_csv(Path(root)/SUMMARY_METRICS), metrics, "Public metric summary")
    return recorded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", nargs="?", type=Path, help="Import received winter ZIP; omit to recheck saved evidence.")
    args = parser.parse_args()
    root = project_root(Path(__file__).resolve().parent)
    review = import_handover(root, args.zip) if args.zip else saved_review(root)
    if review is None:
        parser.error("No saved winter handover is available.")
    print(json.dumps(review, indent=2))


if __name__ == "__main__":
    main()
