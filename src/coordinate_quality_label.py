"""Derive ONE mutually exclusive coordinate-quality label per resort.

`coordinate_method` and `coordinate_check` describe two different things
(how a point was obtained / how it was checked). Readers of the final
presentation need one answer: "how far can I trust this position?".

The label is derived only from columns that already exist in
`data/processed/resorts_features.csv`. Nothing in that file is changed, so the
hashes recorded in the final handover stay valid. First matching rule wins:

1. still_to_verify      - source access point 5-7 km from the stored point
                          (village against lift base) and map check still open
2. named_source_access  - position corrected on 2 Dec 2026 to a named access
                          entry of the source page (map-screened, sourced)
3. corrected_by_hand    - approximate manual correction (map-screened)
4. from_source          - first lift/access point listed on the Skiresort page
5. geocoded_verified    - name-based geocode that agrees with the source
                          access point within 5 km (checked, but not taken from it)

Run: python src/coordinate_quality_label.py   (offline, saved data only)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from snow_validation import project_root

FEATURES = "data/processed/resorts_features.csv"
OUT_LABELS = "data/processed/resort_coordinate_quality.csv"
OUT_SUMMARY = "data/processed/resort_coordinate_quality_summary.csv"

ORDER = ("geocoded_verified", "from_source", "corrected_by_hand",
         "named_source_access", "still_to_verify")
PLAIN = {
    "geocoded_verified": "Geocoded by name; the source access point is within 5 km of it",
    "from_source": "Taken from the first lift/access point listed on the Skiresort page",
    "corrected_by_hand": "Corrected by hand (approximate); screened on a map",
    "named_source_access": "Corrected to a named access entry of the source page; screened on a map",
    "still_to_verify": "Source access point is 5-7 km away (village vs lift base); map check still open",
}
REQUIRED = {"resort_id", "resort_name", "country", "in_alpine_analysis_set",
            "coordinate_method", "coordinate_check"}


def classify(features: pd.DataFrame) -> pd.Series:
    """Return one label per row; raise if a row matches no rule."""
    missing = REQUIRED - set(features.columns)
    if missing:
        raise ValueError(f"Missing columns for the coordinate label: {sorted(missing)}")
    method, check = features.coordinate_method, features.coordinate_check
    conditions = [
        check.eq("access_point_within_7km_review"),
        method.eq("source_named_access_review_20261202"),
        method.eq("manual_correction_approximate"),
        method.eq("source_first_listed_lift_access"),
        method.eq("original_geocode_not_rechecked") & check.eq("verified_access_point"),
    ]
    labels = ("still_to_verify", "named_source_access", "corrected_by_hand",
              "from_source", "geocoded_verified")
    result = pd.Series(np.select(conditions, labels, default=""), index=features.index)
    if (result == "").any():
        bad = features.loc[result == "", ["resort_id", "coordinate_method", "coordinate_check"]]
        raise ValueError(f"Rows without a coordinate-quality label:\n{bad}")
    return result


def build(root: Path | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    root = Path(root) if root else project_root()
    features = pd.read_csv(root / FEATURES)
    if features.resort_id.duplicated().any():
        raise ValueError("resort_id must be unique.")
    labels = features.loc[:, ["resort_id", "resort_name", "country", "in_alpine_analysis_set",
                              "coordinate_method", "coordinate_check"]].copy()
    labels["coordinate_quality_label"] = classify(features)
    labels["coordinate_quality_plain"] = labels.coordinate_quality_label.map(PLAIN)
    selected = labels.in_alpine_analysis_set.astype(bool)
    summary = pd.DataFrame({
        "coordinate_quality_label": ORDER,
        "n_all_293": [int((labels.coordinate_quality_label == k).sum()) for k in ORDER],
        "n_alpine_analysis_set_269": [int(((labels.coordinate_quality_label == k) & selected).sum()) for k in ORDER],
    })
    summary["meaning"] = summary.coordinate_quality_label.map(PLAIN)
    if summary.n_all_293.sum() != len(labels) or summary.n_alpine_analysis_set_269.sum() != int(selected.sum()):
        raise AssertionError("Labels must be mutually exclusive and exhaustive.")
    return labels, summary


def main() -> None:
    root = project_root()
    labels, summary = build(root)
    labels.to_csv(root / OUT_LABELS, index=False)
    summary.to_csv(root / OUT_SUMMARY, index=False)
    print(summary.drop(columns="meaning").to_string(index=False))
    print(json.dumps({"rows": len(labels), "written": [OUT_LABELS, OUT_SUMMARY]}))


if __name__ == "__main__":
    main()
