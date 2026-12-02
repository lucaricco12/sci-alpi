"""Protect the spatial reference check and held-out price evaluation."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import KFold
from threadpoolctl import threadpool_limits

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from price_sensitivity import FEATURES, SEED, add_outcome, cross_validate, fit_groups, group_labels, make_scenarios, prepare_sample
from resort_scope_audit import BOUNDARY, MANIFEST, contains_points, load_boundary, polygons, review_register
from snow_checkpoint_map import selected_map_roster

ROOT = Path(__file__).resolve().parents[1]


def boundary_fixture():
    return {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": {
        "type": "Polygon", "coordinates": [[[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]],
                                             [[4, 4], [6, 4], [6, 6], [4, 6], [4, 4]]]}}]}


def sample_fixture(n=80):
    rng = np.random.default_rng(8)
    group = np.arange(n) % 2
    d = pd.DataFrame({"resort_id": [f"area-{i}" for i in range(n)], "country": np.where(np.arange(n)%3, "AT", "CH"),
        "elevation_top_m": 1700 + group*1100 + rng.normal(0, 60, n),
        "vertical_drop_m": 400 + group*800 + rng.normal(0, 30, n),
        "rating_stars": 3 + group*1.5 + rng.normal(0, .1, n),
        "slope_km": 20 + group*180 + rng.normal(0, 3, n),
        "lifts_count": 5 + group*30 + rng.normal(0, .5, n),
        "hotels_4_5_star_10km": 1 + group*14 + rng.normal(0, .2, n),
        "elevation_base_m": 1100 + rng.normal(0, 30, n),
        "dist_nearest_city_km": 100 + rng.normal(0, 5, n), "pli_2024": 120.,
        "price_day_eur": 40 + group*25 + rng.normal(0, 2, n), "price_source": "scraped",
        "currency": "CHF", "cross_border": False,
        "coordinate_check": "verified_access_point", "coordinate_method": "original_geocode_not_rechecked"})
    d["price_day_raw"] = d.price_day_eur / 1.05
    return add_outcome(d)


def test_polygon_join_respects_holes_and_exterior():
    assert contains_points(boundary_fixture(), [2, 5, 12], [2, 5, 2]).tolist() == [True, False, False]


def test_projected_coordinates_and_invalid_rings_fail_closed():
    b = boundary_fixture()
    b["features"][0]["geometry"]["coordinates"][0][0] = [4500000, 2500000]
    with pytest.raises(ValueError):polygons(b)
    with pytest.raises(ValueError):contains_points(boundary_fixture(), [float("nan")], [5])


def test_boundary_hash_is_verified_before_use(tmp_path):
    (tmp_path / BOUNDARY).parent.mkdir(parents=True)
    (tmp_path / MANIFEST).parent.mkdir(parents=True)
    body = json.dumps(boundary_fixture()).encode()
    (tmp_path / BOUNDARY).write_bytes(body)
    (tmp_path / MANIFEST).write_text(json.dumps({"sha256": hashlib.sha256(body).hexdigest()}))
    assert load_boundary(tmp_path)["type"] == "FeatureCollection"
    (tmp_path / BOUNDARY).write_bytes(body + b" ")
    with pytest.raises(ValueError, match="hash"):load_boundary(tmp_path)


def test_reference_audit_preserves_legacy_scope_and_detects_join_errors():
    f = pd.read_csv(ROOT / "data/processed/resorts_features.csv")
    a = pd.read_csv(ROOT / "data/processed/resort_coordinate_verification.csv")
    before = f.copy(deep=True)
    result = review_register(f, a, load_boundary(ROOT))
    pd.testing.assert_frame_equal(f, before)
    joined = result.set_index("resort_id").reindex(f.resort_id)
    assert joined.in_alpine_analysis_set.to_numpy().tolist() == f.in_alpine_analysis_set.tolist()
    assert joined.scope_decision.tolist() == f.scope_decision.tolist()
    assert result.manual_map_review_status.eq("pending").all()
    # One area is in both review lists: 8 + 20 entries are 27 unique areas.
    # Without a historical review overlay this API reports current metadata only.
    from resort_location_followup import load_review
    historical = review_register(f, a, load_boundary(ROOT), load_review(ROOT))
    assert (historical.is_8_distance_review | historical.is_20_manual_position_review).sum() == 27
    assert (historical.is_8_distance_review & historical.is_20_manual_position_review).sum() == 1
    with pytest.raises(ValueError, match="one-to-one"):review_register(f, pd.concat([a, a.iloc[:1]]), load_boundary(ROOT))


def test_clustering_never_uses_the_price_or_country():
    d = sample_fixture()
    with threadpool_limits(1):
        groups = fit_groups(d)
        changed = d.copy()
        changed["price_day_eur"] *= np.linspace(1, 100, len(d))
        changed["country"] = "FR"
        second = fit_groups(changed)
    assert group_labels(groups, d).tolist() == group_labels(second, changed).tolist()


def test_cross_validation_fits_scaler_on_training_rows_and_predicts_each_case_once():
    d = sample_fixture()
    with threadpool_limits(1):predictions, audit = cross_validate(d)
    assert len(predictions) == 4*len(d)
    assert not predictions.duplicated(["resort_id", "model"]).any()
    splits = list(KFold(5, shuffle=True, random_state=SEED).split(d))
    for i, (train, test) in enumerate(splits):
        actual = np.array(json.loads(audit.iloc[i].training_feature_means))
        assert np.allclose(actual, d.iloc[train][list(FEATURES)].mean().to_numpy())
        assert not np.allclose(actual, d[list(FEATURES)].mean().to_numpy())
        ids = set(predictions.loc[predictions.fold.eq(i+1), "resort_id"])
        assert ids == set(d.iloc[test].resort_id)


def test_heldout_prices_cannot_change_that_folds_predictions():
    d = sample_fixture()
    _, test = next(KFold(5, shuffle=True, random_state=SEED).split(d))
    changed = d.copy()
    changed.loc[test, "price_day_eur"] *= 3
    changed = add_outcome(changed)
    with threadpool_limits(1):
        first, _ = cross_validate(d)
        second, _ = cross_validate(changed)
    key = ["resort_id", "model"]
    a = first.loc[first.fold.eq(1)].sort_values(key)
    b = second.loc[second.fold.eq(1)].sort_values(key)
    assert np.allclose(a.predicted_log_relative, b.predicted_log_relative)
    assert not np.allclose(a.actual_eur, b.actual_eur)


def test_fx_check_uses_only_2025_and_does_not_mutate_the_working_prices():
    d = sample_fixture()
    before = d.price_day_eur.copy()
    verification = pd.DataFrame({"resort_id": d.resort_id, "country_match": True})
    fx = pd.DataFrame({"date": ["2025-01-02", "2025-12-31", "2026-01-02"], "eur_chf": [.9, 1., 100.]})
    scenarios, meta = make_scenarios(d, verification, fx)
    assert meta["alternative_eur_per_chf"] == pytest.approx(1/.95)
    assert meta["n_fx_observations"] == 2
    pd.testing.assert_series_equal(d.price_day_eur, before)
    assert np.allclose(scenarios["available_2025_average_fx"].price_day_eur, d.price_day_raw/.95)


def test_a_missing_slope_is_excluded_not_filled():
    f = pd.read_csv(ROOT / "data/processed/resorts_features.csv")
    stats = pd.read_csv(ROOT / "data/processed/country_stats.csv")
    df, missing = prepare_sample(f, stats)
    assert len(df) == 268
    assert len(missing) == 1 and missing[0].startswith("aiguille-du-midi")
    assert df[list(FEATURES)].notna().all().all()


def test_checkpoint_map_excludes_the_six_flagged_candidate_areas():
    f = pd.read_csv(ROOT / "data/processed/resorts_features.csv")
    r = pd.read_csv(ROOT / "data/processed/resorts_snow_roster.csv")
    result = selected_map_roster(r, f)
    assert len(result) == 269
    assert set(result.resort_id) == set(f.loc[f.in_alpine_analysis_set, "resort_id"])
    assert not set(result.resort_id) & set(f.loc[~f.in_alpine_analysis_set, "resort_id"])
