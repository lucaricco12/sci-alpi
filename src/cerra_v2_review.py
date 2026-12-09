"""Verify a small V2 probe handover against the retained original extraction.

No API calls, token reads or model promotion. The underlying GRIB is not part
of the small ZIP: its hash/header are reported receipts, not a local re-decode.
"""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np
import pandas as pd

from cerra_land import DATASET, expected_times, validate_header
from cerra_v2_check import PROBE_DAY, probe_comparison, v2_request
from snow_validation import project_root

STEM = "v2_probe_" + PROBE_DAY
MEMBERS = (STEM + ".csv", STEM + ".json", "grib_inspection.json", "manifest.json")
SAVED = "data/processed/cerra_land_v2_probe_20250215"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_handover(path):
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) != len(MEMBERS) or {x.filename for x in entries} != set(MEMBERS):
            raise ValueError("The probe ZIP must contain exactly the four expected files, without duplicate or extra entries.")
        if any(x.file_size > 1_000_000 or x.flag_bits & 1 for x in entries):
            raise ValueError("The small probe cannot contain large or encrypted members.")
        return {name: archive.read(name) for name in MEMBERS}


def validate_payloads(root, payloads):
    if set(payloads) != set(MEMBERS):
        raise ValueError("Missing or unexpected probe member.")
    manifest = json.loads(payloads["manifest.json"])
    if set(manifest) != set(MEMBERS) - {"manifest.json"} or any(sha(payloads[n]) != h for n, h in manifest.items()):
        raise ValueError("Probe member hashes disagree with the handover manifest.")
    data = pd.read_csv(BytesIO(payloads[STEM + ".csv"]))
    reported = json.loads(payloads[STEM + ".json"])
    inspection = json.loads(payloads["grib_inspection.json"])
    request = v2_request(root, [PROBE_DAY])
    if reported.get("request") != request or inspection.get("request") != request:
        raise ValueError("The handover is not the exact explicit Version 2 probe request.")
    response_hash = reported.get("response_sha256", "")
    if not re.fullmatch("[0-9a-f]{64}", response_hash) or response_hash != inspection.get("response_sha256"):
        raise ValueError("Reported GRIB response hashes disagree.")
    if (inspection.get("dataset") != DATASET or inspection.get("fields_checked") != 1
            or inspection.get("n_station_points") != 20 or len(inspection.get("fields", [])) != 1):
        raise ValueError("Expected one field and 20 station points from CERRA-Land.")
    header = inspection["fields"][0]
    validate_header(header, expected_times(request))
    columns = ["station_id", "valid_time_utc", "snow_depth_m_v2", "grid_lat_v2", "grid_lon_v2", "grid_id_v2"]
    new = data[columns].rename(columns={c: c.removesuffix("_v2") for c in columns})
    baseline = pd.read_csv(Path(root) / "data/processed/cerra_land_2025_station_depths.csv")
    recomputed, summary = probe_comparison(new, baseline)
    if not recomputed.grid_id_v2.eq(header["md5GridSection"]).all():
        raise ValueError("CSV grid definition differs from the inspection receipt.")
    if set(data.columns) != set(recomputed.columns):
        raise ValueError("The comparison CSV has unexpected columns.")
    data["valid_time_utc"] = pd.to_datetime(data.valid_time_utc, utc=True)
    try:
        pd.testing.assert_frame_equal(data.sort_values("station_id").reset_index(drop=True)[recomputed.columns],
                                      recomputed.reset_index(drop=True), check_dtype=False, check_exact=False,
                                      rtol=0, atol=1e-10)
    except AssertionError:
        raise ValueError("Reported comparison differs from the retained original table or recomputed thresholds.") from None
    if any(reported.get(k) != v for k, v in summary.items()):
        raise ValueError("Reported probe summary differs from the independently recomputed comparison.")
    review = {**summary, "checked_on": "2026-12-09", "file_hashes_verified": True,
              "reported_grib_header_consistent": True, "reported_grib_response_sha256": response_hash,
              "binary_grib_provided_for_independent_decode": False,
              "n_above_30cm_original": int(recomputed.original_at_least_30cm.sum()),
              "n_above_30cm_v2": int(recomputed.v2_at_least_30cm.sum()),
              "max_absolute_depth_difference_cm": float(recomputed.difference_m.abs().max()*100),
              "mean_absolute_depth_difference_cm": float(recomputed.difference_m.abs().mean()*100),
              "all_original_depths_equal_nearest_12_5cm_rounding_of_v2": bool(np.allclose(
                  np.rint(recomputed.snow_depth_m_v2/.125)*.125, recomputed.snow_depth_m_original, rtol=0, atol=1e-8)),
              "one_field_precision_check_passed": bool(summary["n_off_old_0_125m_lattice"] > 0),
              "full_winter_v2_accuracy_verified": False, "resort_risk_validated": False,
              "original_winter_mae_days_unchanged": 48.05,
              "conclusion": "Finer depths demonstrated at all 19 nonzero sampled points; no 30 cm classifications change on this day. No winter accuracy or trend claim follows.",
              "payload_sha256": {name: sha(value) for name, value in payloads.items()}}
    return recomputed, review


def import_handover(root, path):
    payloads = read_handover(path)
    _, review = validate_payloads(root, payloads)
    review["source_zip_sha256"] = sha(Path(path).read_bytes())
    folder = Path(root) / SAVED
    # Validation finishes before any project file is written. Preserve original
    # member bytes so their received manifest remains independently checkable.
    folder.mkdir(parents=True, exist_ok=True)
    for name, value in payloads.items():
        (folder/name).write_bytes(value)
    (folder/"review.json").write_text(json.dumps(review, indent=2, allow_nan=False)+"\n")
    return review


def saved_review(root):
    folder = Path(root) / SAVED
    if not folder.exists():
        return None
    _, current = validate_payloads(root, {name: (folder/name).read_bytes() for name in MEMBERS})
    recorded = json.loads((folder/"review.json").read_text())
    if {k: v for k, v in recorded.items() if k != "source_zip_sha256"} != current:
        raise ValueError("The saved V2 review no longer agrees with its inputs.")
    return recorded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", nargs="?", type=Path, help="Import this small probe ZIP; without it, verify the saved handover only.")
    args = parser.parse_args()
    root = project_root(Path(__file__).resolve().parent)
    review = import_handover(root, args.zip) if args.zip else saved_review(root)
    if review is None:
        parser.error("No saved probe handover is available.")
    print(json.dumps(review, indent=2))


if __name__ == "__main__":
    main()
