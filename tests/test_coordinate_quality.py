"""The single coordinate-quality label must be exclusive, exhaustive and reproducible."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import coordinate_quality_label as cql  # noqa: E402


def frame(rows):
    return pd.DataFrame(rows, columns=["resort_id", "resort_name", "country", "in_alpine_analysis_set",
                                       "coordinate_method", "coordinate_check"])


def test_precedence_and_exhaustiveness():
    f = frame([
        ("a", "A", "CH", True, "original_geocode_not_rechecked", "verified_access_point"),
        ("b", "B", "CH", True, "source_first_listed_lift_access", "verified_access_point"),
        ("c", "C", "IT", True, "manual_correction_approximate", "verified_access_point"),
        ("d", "D", "AT", True, "source_named_access_review_20261202", "named_access_reference_verified"),
        ("e", "E", "FR", True, "original_geocode_not_rechecked", "access_point_within_7km_review"),
        # review beats manual correction: an open map check must stay visible
        ("f", "F", "FR", True, "manual_correction_approximate", "access_point_within_7km_review"),
    ])
    assert cql.classify(f).tolist() == ["geocoded_verified", "from_source", "corrected_by_hand",
                                        "named_source_access", "still_to_verify", "still_to_verify"]


def test_unknown_combination_is_rejected_not_guessed():
    f = frame([("x", "X", "CH", True, "original_geocode_not_rechecked", "single_geocode_only")])
    with pytest.raises(ValueError):
        cql.classify(f)


def test_saved_features_get_exactly_one_label_each():
    labels, summary = cql.build(ROOT)
    assert len(labels) == 293 and labels.resort_id.is_unique
    assert set(labels.coordinate_quality_label) <= set(cql.ORDER)
    assert summary.n_all_293.sum() == 293
    assert summary.n_alpine_analysis_set_269.sum() == 269
    assert int(labels.in_alpine_analysis_set.sum()) == 269
    # 24 excluded areas never leak into the analysis-set column
    assert summary.n_all_293.sum() - summary.n_alpine_analysis_set_269.sum() == 24


def test_saved_files_match_a_fresh_build():
    labels, summary = cql.build(ROOT)
    saved = pd.read_csv(ROOT / cql.OUT_LABELS)
    pd.testing.assert_frame_equal(saved, labels.reset_index(drop=True), check_dtype=False)
    saved_summary = pd.read_csv(ROOT / cql.OUT_SUMMARY)
    pd.testing.assert_frame_equal(saved_summary, summary.reset_index(drop=True), check_dtype=False)
