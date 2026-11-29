"""Bundle a completed station screening for review, without CDS/network access."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pandas as pd

from cerra_land import DATASET, compare_winter, download_request, expected_times, monthly_requests, validate_header
from snow_validation import WINTERS, project_root

DEPTH_COLUMNS = {"station_id", "valid_time_utc", "snow_depth_m", "grid_lat", "grid_lon",
                 "grid_distance_km", "grid_id", "grid_elevation_verified", "model"}
HEADER_KEYS = {"paramId", "units", "typeOfLevel", "stepType", "validityDate", "validityTime",
               "dataDate", "dataTime", "endStep", "bitsPerValue", "gridType", "md5GridSection", "valid_time_utc"}


def digest(value):
    return hashlib.sha256(value).hexdigest()


def export_screening(root, winter=2025):
    root = Path(root)
    folder = root / "data/raw/cerra_land"
    names = [f"winter_{winter}_station_depths.csv", f"winter_{winter}_station_comparison.csv"]
    payloads = {name: (folder / name).read_bytes() for name in names}
    daily = pd.read_csv(BytesIO(payloads[names[0]]))
    saved = pd.read_csv(BytesIO(payloads[names[1]]))
    if set(daily.columns) != DEPTH_COLUMNS or daily.isna().any().any():
        raise ValueError("Unexpected depth-table columns; export only the screening's defined station data.")
    if (not np.isfinite(daily[["grid_lat", "grid_lon", "grid_distance_km"]].to_numpy(dtype=float)).all()
            or not daily.grid_lat.between(-90, 90).all() or not daily.grid_lon.between(-180, 180).all()
            or not daily.grid_distance_km.ge(0).all()
            or not daily.grid_elevation_verified.astype(str).str.lower().isin(["false", "0"]).all()):
        raise ValueError("Invalid grid metadata or an unsupported elevation-verification claim.")
    computed = compare_winter(root, daily, winter)
    if set(saved.columns) != set(computed.columns):
        raise ValueError("Saved station-comparison columns differ from the defined screening.")
    try:
        pd.testing.assert_frame_equal(saved[computed.columns].sort_values("station_id").reset_index(drop=True),
            computed.sort_values("station_id").reset_index(drop=True), check_dtype=False, rtol=0, atol=1e-8)
    except AssertionError:
        raise ValueError("Saved comparison differs from the daily depths, observations or same-winter ERA5-Land baseline.") from None
    for item in monthly_requests(winter):
        request = item["request"]
        # This path can only read a matching cached file, never import a CDS
        # client or fall back to submission when a cache is missing.
        target = download_request(root, request, cached_only=True)
        receipt = json.loads(target.with_suffix(".json").read_text())
        inspection = json.loads(target.with_suffix(".inspection.json").read_text())
        allowed = expected_times(request)
        if (not isinstance(inspection, dict) or inspection.get("dataset") != DATASET
                or inspection.get("request") != request
                or inspection.get("response_sha256") != receipt["response_sha256"]
                or inspection.get("fields_checked") != len(allowed)
                or inspection.get("n_station_points") != daily.station_id.nunique()
                or not str(inspection.get("status", "")).startswith("file_structure_checked")):
            raise ValueError("Missing or mismatched monthly GRIB inspection.")
        fields = inspection.get("fields")
        if not isinstance(fields, list) or len(fields) != len(allowed):
            raise ValueError("Monthly inspection must retain every checked GRIB header.")
        checked = [validate_header(header, allowed) for header in fields]
        if len(set(checked)) != len(allowed) or set(checked) != set(allowed):
            raise ValueError("Monthly inspection contains duplicate or missing valid times.")
        # Whitelist metadata: no arbitrary folder contents, credentials, GRIB
        # binaries or unrelated files are included in this small handover.
        safe_receipt = {key: receipt[key] for key in ("dataset", "request", "response_sha256")}
        if "retrieved_utc" in receipt:
            safe_receipt["retrieved_utc"] = receipt["retrieved_utc"]
        safe_inspection = {key: inspection[key] for key in
                           ("dataset", "request", "response_sha256", "fields_checked", "n_station_points", "status")}
        safe_inspection["fields"] = [{key: header[key] for key in HEADER_KEYS if key in header} for header in fields]
        payloads[f"receipts/{target.stem}.json"] = (json.dumps(safe_receipt, sort_keys=True, indent=2) + "\n").encode()
        payloads[f"inspections/{target.stem}.inspection.json"] = (json.dumps(safe_inspection, sort_keys=True, indent=2) + "\n").encode()
    metrics = []
    for model in ("cerra_land", "era5_land"):
        error = computed[f"{model}_error_days"]
        metrics.append({"model": model, "n_stations": len(error), "bias_days": float(error.mean()),
                        "mae_days": float(error.abs().mean()), "rmse_days": float(np.sqrt(np.mean(error**2)))})
    manifest = {"schema_version": 1, "dataset": DATASET, "winter_ending": int(winter),
                "status": "one_winter_station_screening; not validation of trends or resort risk",
                "n_station_days": len(daily), "metrics_recomputed_from_daily_table": metrics,
                "files_sha256": {name: digest(value) for name, value in payloads.items()},
                "reference_files_sha256": {name: digest((root / "data/processed" / name).read_bytes()) for name in
                    ("meteoswiss_station_winters.csv", "snow_station_validation.csv")},
                "limitation": "Headers and raw-file hashes are retained; the ZIP omits raw GRIB binaries and cannot independently re-decode them."}
    payloads["manifest.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    target = folder / f"cerra_land_winter_{winter}_handover.zip"
    temporary = target.with_suffix(".zip.part")
    with ZipFile(temporary, "w", ZIP_DEFLATED) as archive:
        for name, value in payloads.items():
            archive.writestr(name, value)
    temporary.replace(target)
    return target, metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--winter", type=int, choices=WINTERS, default=2025)
    args = parser.parse_args()
    try:
        target, metrics = export_screening(project_root(Path(__file__).resolve().parent), args.winter)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f"Handover not created: {error}\nNo request was submitted.\n")
    print(pd.DataFrame(metrics).round(3).to_string(index=False))
    print(f"Ready: {target.relative_to(project_root(Path(__file__).resolve().parent))}")
    print("Download this ZIP from the Codespace Explorer and attach it in chat. No new CDS request was made.")


if __name__ == "__main__":
    main()
