"""Guard sourced corrections, dependent hotel counts and historical review cohorts."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from resort_location_followup import CORRECTIONS, REVIEW, apply_positions, hotel_updates, load_review
from resort_scope_audit import load_boundary, review_register


def test_reviewed_overlay_preserves_other_resorts_and_nonspatial_values():
    features = pd.read_csv(ROOT / "data/processed/resorts_features.csv")
    review = load_review(ROOT)
    # Simulate the historical inputs as well as an already-corrected rerun.
    old = features.copy(deep=True)
    for row in review.loc[review.resort_id.isin(CORRECTIONS)].itertuples(index=False):
        old.loc[old.resort_id.eq(row.resort_id), ["latitude", "longitude"]] = [row.original_latitude, row.original_longitude]
    result = apply_positions(old, review)
    unaffected = ~old.resort_id.isin(CORRECTIONS)
    pd.testing.assert_frame_equal(old.loc[unaffected], result.loc[unaffected])
    for column in ["country", "price_day_eur", "elevation_base_m", "in_alpine_analysis_set"]:
        pd.testing.assert_series_equal(old[column], result[column])
    pd.testing.assert_frame_equal(result, apply_positions(result, review))


def test_intervening_coordinate_edit_is_rejected():
    features = pd.read_csv(ROOT / "data/processed/resorts_features.csv")
    features.loc[features.resort_id.eq("monte-bondone"), "latitude"] += .1
    with pytest.raises(ValueError, match="changed since"):
        apply_positions(features, load_review(ROOT))


def test_hotel_recount_requires_the_reviewed_centre():
    review = load_review(ROOT)
    records = hotel_updates(ROOT, review)
    assert {x["resort_id"] for x in records} == CORRECTIONS
    changed = review.copy()
    changed.loc[changed.resort_id.eq("monte-bondone"), "reviewed_access_latitude"] += .1
    with pytest.raises(ValueError, match="different coordinate"):
        hotel_updates(ROOT, changed)


def test_completed_screening_preserves_the_original_27_case_cohort():
    features = pd.read_csv(ROOT / "data/processed/resorts_features.csv")
    access = pd.read_csv(ROOT / "data/processed/resort_coordinate_verification.csv")
    result = review_register(features, access, load_boundary(ROOT), load_review(ROOT))
    flagged = result.loc[result.is_8_distance_review | result.is_20_manual_position_review]
    assert len(flagged) == 27
    assert flagged.manual_map_review_status.eq("visual_screening_completed").all()
    assert result.is_8_distance_review.sum() == 8
    assert result.is_20_manual_position_review.sum() == 20
    assert not result.reference_disagrees_with_current_inclusion.any()
    assert not load_review(ROOT).ski_base_elevation_certified.any()


def test_roster_coordinates_match_the_corrected_feature_table():
    features = pd.read_csv(ROOT / "data/processed/resorts_features.csv").set_index("resort_id").sort_index()
    roster = pd.read_csv(ROOT / "data/processed/resorts_snow_roster.csv").set_index("resort_id").sort_index()
    assert list(features.index) == list(roster.index)
    assert np.allclose(features[["latitude", "longitude"]], roster[["latitude", "longitude"]], atol=1e-10)
