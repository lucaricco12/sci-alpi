"""Apply three sourced location corrections and retain the 27-point visual review.

Saved inputs only. A listed access point is not a certified ski-base elevation.
The reviewer is the AI assistant; this records neither human nor team approval.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from fetch_hotels_overpass import count_within_km
from snow_validation import distance_km, project_root

REVIEW = "data/config/resort_location_review_20261202.csv"
EVIDENCE = "data/processed/resort_location_review_access_evidence.csv"
HOTELS = "data/config/location_review_hotels_snapshot_20261202.json"
CORRECTIONS = {"galtuer-silvapark", "lagorai-passo-brocon-castello-tesino", "monte-bondone"}


def load_review(root):
    root = Path(root)
    review = pd.read_csv(root / REVIEW)
    evidence = pd.read_csv(root / EVIDENCE)
    # Some source entries name the destination in text without a titled lift link.
    review["reviewed_access_name"] = review.reviewed_access_name.fillna("")
    evidence["access_point_name"] = evidence.access_point_name.fillna("")
    if len(review) != 27 or not review.resort_id.is_unique:
        raise ValueError("The complete, unique 27-area review is required.")
    if set(review.loc[review.action.eq("replace_with_named_source_access"), "resort_id"]) != CORRECTIONS:
        raise ValueError("Unexpected coordinate correction set.")
    if review.ski_base_elevation_certified.any() or review.snow_risk_validated.any():
        raise ValueError("Map screening cannot certify snow or ski-base elevation.")
    for row in review.itertuples(index=False):
        match = evidence.loc[evidence.resort_id.eq(row.resort_id)
            & np.isclose(evidence.access_latitude, row.reviewed_access_latitude, rtol=0, atol=1e-8)
            & np.isclose(evidence.access_longitude, row.reviewed_access_longitude, rtol=0, atol=1e-8)
            & evidence.source_url.eq(row.source_url)
            & evidence.access_point_name.eq(row.reviewed_access_name)
            & evidence.destination_description.eq(row.reviewed_access_description)
            & evidence.response_sha256.eq(row.response_sha256)]
        if match.empty:
            raise ValueError(f"Named access reference is absent from retained evidence: {row.resort_id}")
    return review


def apply_positions(features, review):
    """Idempotent overlay; reject an intervening position edit instead of replacing it."""
    if not features.resort_id.is_unique or not set(review.resort_id) <= set(features.resort_id):
        raise ValueError("A unique, complete resort-ID join is required.")
    result = features.copy(deep=True)
    for row in review.loc[review.action.eq("replace_with_named_source_access")].itertuples(index=False):
        mask = result.resort_id.eq(row.resort_id)
        point = result.loc[mask, ["latitude", "longitude"]].to_numpy(float)[0]
        original = [row.original_latitude, row.original_longitude]
        replacement = [row.reviewed_access_latitude, row.reviewed_access_longitude]
        if not (np.allclose(point, original, rtol=0, atol=1e-8)
                or np.allclose(point, replacement, rtol=0, atol=1e-8)):
            raise ValueError(f"Position changed since visual review: {row.resort_id}")
        result.loc[mask, ["latitude", "longitude"]] = replacement
        result.loc[mask, "coordinate_method"] = "source_named_access_review_20261202"
        result.loc[mask, "coordinate_check"] = "named_access_reference_verified"
        if "geocode_difference_km" in result:
            result.loc[mask, "geocode_difference_km"] = np.nan
    return result


def hotel_updates(root, review):
    snapshot = json.loads((Path(root) / HOTELS).read_text())
    records = snapshot["corrections"]
    if len(records) != 3 or {x["resort_id"] for x in records} != CORRECTIONS:
        raise ValueError("Exactly three matching hotel snapshots are required.")
    out = []
    for record in records:
        row = review.set_index("resort_id").loc[record["resort_id"]]
        actual = [record["access_latitude"], record["access_longitude"]]
        expected = [row.reviewed_access_latitude, row.reviewed_access_longitude]
        if not np.allclose(actual, expected, rtol=0, atol=1e-8):
            raise ValueError("Hotel count belongs to a different coordinate.")
        points = np.asarray(record["hotel_points_lat_lon"], dtype=float).reshape(-1, 2)
        if not np.isfinite(points).all():
            raise ValueError("Non-finite hotel point.")
        positions = np.array([[record["old_latitude"], record["old_longitude"]], actual])
        counts = count_within_km(positions, points)
        if counts != [record["old_centre_new_snapshot_count"], record["new_centre_new_snapshot_count"]]:
            raise ValueError("Saved hotel counts do not reproduce from the point snapshot.")
        out.append({**record, "new_count": counts[1]})
    return out


def refresh_tables(root):
    root = Path(root)
    review = load_review(root)
    out = root / "data/processed"
    features = pd.read_csv(out / "resorts_features.csv")
    changed = apply_positions(features, review)
    hotels = pd.read_csv(out / "hotels_overpass.csv")
    snapshots = hotel_updates(root, review)
    audit = []
    cities = {"zurich": (47.3769, 8.5417), "geneva": (46.2044, 6.1432), "milan": (45.4642, 9.1900),
              "turin": (45.0703, 7.6869), "munich": (48.1351, 11.5820), "lyon": (45.7640, 4.8357)}
    for record in snapshots:
        rid = record["resort_id"]
        mask = changed.resort_id.eq(rid)
        row = changed.loc[mask].iloc[0]
        for city, (lat, lon) in cities.items():
            changed.loc[mask, f"dist_{city}_km"] = round(float(distance_km(row.latitude, row.longitude, lat, lon)), 1)
        changed.loc[mask, "dist_nearest_city_km"] = changed.loc[mask, [f"dist_{c}_km" for c in cities]].min(axis=1)
        changed.loc[mask, "hotels_4_5_star_10km"] = record["new_count"]
        hm = hotels.resort_id.eq(rid)
        if hm.sum() != 1:
            raise ValueError("Hotel snapshot requires one matching resort row.")
        hotels.loc[hm, "hotels_4_5_star_10km"] = record["new_count"]
        hotels.loc[hm, "hotels_total_in_query"] = record["hotel_elements"]
        hotels.loc[hm, "query_utc"] = record["retrieved_utc"]
        hotels.loc[hm, "response_sha256"] = record["response_sha256"]
        hotels.loc[hm, "source"] = "OpenStreetMap via Overpass; 4-5 stars; 10 km from reviewed access; provider date " + record["provider_timestamp"]
        audit.append({k: v for k, v in record.items() if k not in {"hotel_points_lat_lon", "query"}})
    # The isolation statistic depends on other resorts too, so update it for all rows.
    lat, lon = changed.latitude.to_numpy(float), changed.longitude.to_numpy(float)
    d = distance_km(lat[:, None], lon[:, None], lat[None, :], lon[None, :])
    np.fill_diagonal(d, np.inf)
    changed["nearest_other_resort_km"] = d.min(axis=1).round(1)
    roster = pd.read_csv(out / "resorts_snow_roster.csv")
    if not roster.resort_id.is_unique or set(roster.resort_id) != set(changed.resort_id):
        raise ValueError("Roster and feature IDs must match exactly.")
    for rid in CORRECTIONS:
        row = changed.loc[changed.resort_id.eq(rid)].iloc[0]
        for column in ["latitude", "longitude", "coordinate_method", "coordinate_check"]:
            if column in roster:
                roster.loc[roster.resort_id.eq(rid), column] = row[column]
    # Validate every input before publishing any of the mutually dependent tables.
    allowed = {"latitude", "longitude", "coordinate_method", "coordinate_check", "geocode_difference_km",
               "nearest_other_resort_km", "hotels_4_5_star_10km"} | {x for x in features if x.startswith("dist_")}
    pd.testing.assert_frame_equal(features.drop(columns=list(allowed)), changed.drop(columns=list(allowed)))
    changed.to_csv(out / "resorts_features.csv", index=False)
    hotels.to_csv(out / "hotels_overpass.csv", index=False)
    roster.to_csv(out / "resorts_snow_roster.csv", index=False)
    pd.DataFrame(audit).to_csv(out / "resort_location_correction_audit.csv", index=False)
    return review, pd.DataFrame(audit)


def write_report(root):
    root = Path(root)
    review = load_review(root)
    audit = pd.read_csv(root / "data/processed/resort_location_correction_audit.csv")
    prices = pd.read_csv(root / "data/processed/price_sensitivity_models.csv")
    before = pd.read_csv(root / "data/processed/price_sensitivity_models_before_location_review.csv")
    def table(frame):
        def value(x):return str(x).replace("|", "/").replace("\n", " ")
        return "\n".join(["| " + " | ".join(frame.columns) + " |", "| " + " | ".join("---" for _ in frame.columns) + " |"]
            + ["| " + " | ".join(map(value, row)) + " |" for row in frame.itertuples(index=False, name=None)])
    changes = []
    for row in audit.itertuples(index=False):
        point = review.set_index("resort_id").loc[row.resort_id]
        changes.append({"Area": row.resort_id, "Named access": point.reviewed_access_name,
            "Original point": f"{row.old_latitude:.6f}, {row.old_longitude:.6f}",
            "Corrected point": f"{row.access_latitude:.6f}, {row.access_longitude:.6f}",
            "Hotel entries before/after": f"{row.old_published_count} / {row.new_count}"})
    model_rows = []
    for model in ["M2", "M3"]:
        a = before.loc[before.scenario.eq("current_sample") & before.model.eq(model)].iloc[0]
        b = prices.loc[prices.scenario.eq("current_sample") & prices.model.eq(model)].iloc[0]
        model_rows.append({"Model": model, "Group association before": f"{a.highest_group_effect_pct:+.2f}%",
            "After": f"{b.highest_group_effect_pct:+.2f}%", "CV RMSE before EUR": f"{a.rmse_eur_5fold_training_only_pipeline:.2f}",
            "After EUR": f"{b.rmse_eur_5fold_training_only_pipeline:.2f}"})
    notes = pd.DataFrame({"Area": review.resort_id, "Original point role": review.original_point_role,
        "Map finding": review.map_observation, "Action": review.action,
        "Access source": review.source_url, "Map viewed": review.map_review_url})
    text = """# Location review: 27 cases screened, three corrections applied

2 December 2026. The assistant visually inspected all 27 original stored points on OpenStreetMap, then re-read every listed Skiresort arrival page. The 8 distance flags overlap the 20 approximate corrections at Lagorai/Passo Brocon. This is an assistant visual screening with written observations, not human/team sign-off or elevation certification.

## Three corrections and their dependent inputs

Galtür was represented by a point in the Jamtal valley away from the Silvapark lift network. Lagorai/Passo Brocon used the Castello Tesino settlement. Monte Bondone used the Pala Granda/Tre Cime area south of the ski-lift network. These are now replaced by explicitly named source access references: Birkhahnbahn (Wirl), Malga Marande–Monte Agaro, and Palon (Vason).

""" + table(pd.DataFrame(changes)) + """

Only these three latitude/longitude pairs change in the feature table and matching snow roster. Six feeder-city distances and the nearest-other-area statistic are recomputed where affected. Country assignment, prices, source-listed ski elevations and the 269-area selection are preserved. The repair notebook applies the retained review after its historical geocode rules, so a rerun retains the corrections.

Hotel entries were re-counted within 10 km at both old and new centres using the same retained snapshot for each area. The published old-centre counts reproduce in these snapshots. Galtür remains 4 and Brocon remains 0; Monte Bondone changes from 6 to 12. These are tagged OSM node/way hotel entries, not an exhaustive survey or proof of unique luxury properties. Untagged hotels are missing and duplicate real-world properties can be mapped as more than one OSM object.

The primary Overpass snapshots for Galtür and Monte Bondone report provider dates on 2 December. The fallback mirror for Brocon reports **15 July 2026**, despite retrieval on 2 December. That lag is retained explicitly, not presented as current hotel-market coverage. Counts and receipts can be reproduced offline from `data/config/location_review_hotels_snapshot_20261202.json`.

## Effect on price results

""" + table(pd.DataFrame(model_rows)) + """

The six sensitivity checks were rebuilt. Their map-exclusion scenario keeps the original review cohort, including corrected cases, so before/after comparisons use the same exclusions. The earlier summary is retained separately. The price association is descriptive; no snow variable or causal climate-risk premium is established.

## What the visual check does and does not settle

The distance flags were not all village geocodes. Glungezer, Kitzsteinhorn, Schilthorn and Titlis are summit markers; Pitztal is a glacier/upper-slope marker. Belpiano and Rosskopf also use mountain/slope positions. Other corrected positions are approximate village or access-vicinity markers.

Pila illustrates a separate issue: the nearby listed point belongs to the feeder-gondola corridor, not necessarily the base of the ski terrain. The Saas-Fee source reference is a car-park entry. Sainte-Foy's stored point identifies the main village area, distinct from the Bonconseil ski station. A short distance to a source entry does not prove an exact lower ski-base position or compatible altitude.

These other positions are retained with explicit role notes. They can identify the area or market vicinity; they must not silently be treated as interchangeable climate measurement sites. A CERRA grid point and its model elevation still need matching to an explicitly chosen site, with any resort-base elevation difference reported. No source-listed elevation was assigned to a coordinate merely because its resort ID matched.

## Row-by-row visual findings

""" + table(notes) + """

## Copernicus release check

The public [C3S announcement list](https://forum.ecmwf.int/c/announcements/c3s-announcements/7) was checked on 2 December. No confirmation of the CERRA-Land snow-depth replacement was found there. The recent atmospheric CERRA time-series announcement is a different product/update and does not establish this correction. No CDS request, support message, private case ID or correspondence is added by this update. Source precision and grid/site representation remain open; keep the 20-station observed result and completed one-winter model-quality check separate.

## Reproduction and remaining work

`python src/resort_location_followup.py` applies the three source-based corrections from saved inputs. Notebook 02.4 retains them on a full rebuild. Rebuild SQLite with notebook 05; notebooks 06 and 07 then read the current data. Notebook 09 refreshes the geographic audit, map, six price checks and this report without network access.

The initial 27-point visual screening is complete. Remaining work is to choose suitable climate reference sites/elevations, resolve CERRA source quality, validate additional winters if suitable corrected data becomes available, and obtain the team's confirmation of method choices. The existing measured snow and one-winter validation inputs remain unchanged.

Map observations: © OpenStreetMap contributors, [ODbL attribution](https://www.openstreetmap.org/copyright). Named access evidence: each linked Skiresort source page, with retrieval time and response hash in `resort_location_review_access_evidence.csv`. Prepared with ChatGPT/Codex.
"""
    (root / "docs/location_review_20261202.md").write_text(text)
    state = {"reviewed_on": "2026-12-02", "visual_screenings": 27, "source_pages_checked": 27,
             "coordinate_corrections": sorted(CORRECTIONS), "ski_base_elevation_certified": False,
             "snow_risk_ready": False, "team_approval_inferred": False,
             "brocon_hotel_provider_date": "2026-07-15", "core_sample_changed": False}
    (root / "data/processed/resort_location_review_status.json").write_text(json.dumps(state, indent=2) + "\n")


if __name__ == "__main__":
    review, audit = refresh_tables(project_root(Path(__file__).resolve().parent))
    print(f"{len(review)} visual screenings recorded; {len(audit)} source access corrections applied.")
    print("Run notebook 09 to refresh maps and price sensitivity outputs. No snow elevation was certified.")
