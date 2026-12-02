"""Audit resort points against a sourced perimeter; preserve the team's sample.

Default execution uses bundled inputs only. --download-boundary retrieves one
public 2025 Alpine Convention reference layer, never snow data or credentials.
The perimeter is administrative, and a resort point is not the resort's extent.
No result here changes scope_decision or approves a pending manual review.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import matplotlib
matplotlib.use("Agg")
from matplotlib.path import Path as PolygonPath
import numpy as np
import pandas as pd

from snow_validation import distance_km, project_root

BOUNDARY = "data/processed/alpine_convention_perimeter_2025.geojson"
MANIFEST = "data/config/alpine_convention_perimeter_2025_source.json"
METADATA = "https://www.atlas.alpconv.org/catalogue/csw_to_extra_format/098dfdfc-4ab4-11f0-abce-0050568ea38e/Alpine%20Convention%20Perimeter.html"
CITATION = "Eurac Research & Permanent Secretariat of the Alpine Convention (2025). Alpine Convention perimeter, Version 2025. https://doi.org/10.48784/VK93-8P54"
LAYER = "geonode:Alpine_Convention_Perimeter_2025"
SOURCE_URL = "https://www.atlas.alpconv.org/geoserver/ows?" + urlencode({
    "service": "WFS", "version": "1.0.0", "request": "GetFeature",
    "typeName": LAYER, "outputFormat": "application/json", "srsName": "EPSG:4326",
})


def polygons(data):
    """Validate lon/lat polygon rings, including holes, before a spatial join."""
    if data.get("type") != "FeatureCollection" or not data.get("features"):
        raise ValueError("A non-empty polygon FeatureCollection is required.")
    result = []
    for feature in data["features"]:
        geometry = feature["geometry"]
        if geometry["type"] not in {"Polygon", "MultiPolygon"}:
            raise ValueError("Only polygon boundary geometry is supported.")
        parts = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for part in parts:
            rings = []
            for ring in part:
                values = np.asarray(ring, dtype=float)
                if (values.ndim != 2 or values.shape[1] != 2 or len(values) < 4
                        or not np.isfinite(values).all() or not np.allclose(values[0], values[-1])):
                    raise ValueError("Finite, closed two-dimensional rings are required.")
                if not ((-180 <= values[:, 0]).all() and (values[:, 0] <= 180).all()
                        and (-90 <= values[:, 1]).all() and (values[:, 1] <= 90).all()):
                    raise ValueError("Expected longitude/latitude in degrees, not projected metres.")
                rings.append(values)
            if not rings:
                raise ValueError("A polygon needs an exterior ring.")
            result.append(rings)
    return result


def contains_points(data, longitude, latitude):
    points = np.column_stack([longitude, latitude]).astype(float)
    if not np.isfinite(points).all() or (np.abs(points[:, 0]) > 180).any() or (np.abs(points[:, 1]) > 90).any():
        raise ValueError("Invalid resort longitude/latitude.")
    inside = np.zeros(len(points), dtype=bool)
    for rings in polygons(data):
        part = PolygonPath(rings[0]).contains_points(points)
        for hole in rings[1:]:
            part &= ~PolygonPath(hole).contains_points(points)
        inside |= part
    return inside


def boundary_distance_approx_km(data, longitude, latitude):
    """Local tangent-plane distance to segments; a review flag, not surveying."""
    rings = [r for part in polygons(data) for r in part]
    start = np.concatenate([r[:-1] for r in rings])
    end = np.concatenate([r[1:] for r in rings])
    answer = []
    for lon, lat in zip(longitude, latitude):
        scale = np.array([111.195 * np.cos(np.radians(lat)), 111.195])
        a, b = (start - [lon, lat]) * scale, (end - [lon, lat]) * scale
        segment = b - a
        fraction = np.clip(-(a * segment).sum(axis=1) / np.maximum((segment**2).sum(axis=1), 1e-30), 0, 1)
        answer.append(np.sqrt(((a + fraction[:, None] * segment)**2).sum(axis=1)).min())
    return np.asarray(answer)


def download_boundary(root):
    with urlopen(SOURCE_URL, timeout=60) as response:
        body = response.read()
    data = json.loads(body)
    rings = polygons(data)
    vertices = np.concatenate([ring for part in rings for ring in part])
    if not (4 < vertices[:, 0].min() < 6 and 15 < vertices[:, 0].max() < 17
            and 42 < vertices[:, 1].min() < 45 and 47 < vertices[:, 1].max() < 49):
        raise ValueError("Unexpected Alpine extent or coordinate order; boundary was not published.")
    # Retain the server response exactly so its receipt identifies the source bytes.
    target = Path(root) / BOUNDARY
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    receipt = {"source_url": SOURCE_URL, "metadata_url": METADATA, "layer": LAYER,
               "citation": CITATION, "licence": "CC BY 4.0", "licence_url": "https://creativecommons.org/licenses/by/4.0/",
               "retrieved_utc": datetime.now(timezone.utc).isoformat(),
               "sha256": hashlib.sha256(body).hexdigest(), "n_features": len(data["features"]),
               "coordinate_system": "EPSG:4326, longitude then latitude",
               "transformation": "Server reprojection requested from source EPSG:3035 to EPSG:4326; response bytes otherwise unchanged.",
               "limitation": "Administrative reference perimeter; not the legally binding Annex, a ski-area extent or an individual manual scope review."}
    (Path(root) / MANIFEST).write_text(json.dumps(receipt, indent=2) + "\n")
    return data


def load_boundary(root):
    target = Path(root) / BOUNDARY
    receipt = json.loads((Path(root) / MANIFEST).read_text())
    body = target.read_bytes()
    if hashlib.sha256(body).hexdigest() != receipt["sha256"]:
        raise ValueError("Boundary does not match its source hash.")
    data = json.loads(body)
    polygons(data)
    return data


def review_register(features, access, boundary, reviewed=None):
    if not features.resort_id.is_unique or not access.resort_id.is_unique or set(features.resort_id) != set(access.resort_id):
        raise ValueError("A one-to-one complete resort/access join is required.")
    f = features.merge(access[["resort_id", "nearest_access_latitude", "nearest_access_longitude",
                               "source_country", "country_match", "source_url", "retrieved_utc"]],
                       on="resort_id", validate="one_to_one")
    f["point_inside_reference_perimeter"] = contains_points(boundary, f.longitude, f.latitude)
    f["listed_access_inside_reference_perimeter"] = contains_points(boundary, f.nearest_access_longitude, f.nearest_access_latitude)
    f["perimeter_distance_approx_km"] = boundary_distance_approx_km(boundary, f.longitude, f.latitude).round(3)
    f["current_to_retained_access_km"] = distance_km(f.latitude, f.longitude, f.nearest_access_latitude, f.nearest_access_longitude).round(3)
    f["is_8_distance_review"] = f.coordinate_check.eq("access_point_within_7km_review")
    f["is_20_manual_position_review"] = f.coordinate_method.eq("manual_correction_approximate")
    f["manual_scope_review_pending"] = f.scope_decision.eq("not_individually_reviewed")
    f["is_border_or_country_mismatch"] = f.cross_border | ~f.country_match
    f["reference_disagrees_with_current_inclusion"] = f.in_alpine_analysis_set != f.point_inside_reference_perimeter
    f["boundary_or_point_review"] = (f.perimeter_distance_approx_km.le(.5)
        | (f.point_inside_reference_perimeter != f.listed_access_inside_reference_perimeter))
    f["scope_review_action"] = np.select([
        f.in_alpine_analysis_set & ~f.point_inside_reference_perimeter,
        ~f.in_alpine_analysis_set & f.point_inside_reference_perimeter,
        f.boundary_or_point_review,
        f.in_alpine_analysis_set & f.manual_scope_review_pending], [
        "review_selected_point_outside_reference", "review_excluded_point_inside_reference",
        "review_boundary_or_access_point", "reference_inside_manual_review_still_pending"], default="reference_consistent")
    f["manual_map_review_status"] = "pending"
    f["reviewed_point_role"] = "not_screened_in_this_followup"
    f["visual_review_note"] = ""
    if reviewed is not None:
        if not reviewed.resort_id.is_unique or not set(reviewed.resort_id) <= set(f.resort_id):
            raise ValueError("Visual review requires unique matching IDs.")
        # Preserve the original 8/20 review cohorts after applying three corrections.
        ref = reviewed.set_index("resort_id")
        selected = f.resort_id.isin(ref.index)
        for dest, source in [("is_8_distance_review", "was_distance_flag"),
                             ("is_20_manual_position_review", "was_manual_position"),
                             ("manual_map_review_status", "review_status"),
                             ("reviewed_point_role", "original_point_role"),
                             ("visual_review_note", "map_observation")]:
            f.loc[selected, dest] = f.loc[selected, "resort_id"].map(ref[source])
    columns = ["resort_id", "resort_name", "country", "country_memberships", "in_alpine_analysis_set",
        "scope_decision", "manual_scope_review_pending", "latitude", "longitude", "coordinate_method", "coordinate_check",
        "nearest_access_latitude", "nearest_access_longitude", "current_to_retained_access_km", "source_url", "retrieved_utc",
        "point_inside_reference_perimeter", "listed_access_inside_reference_perimeter", "perimeter_distance_approx_km",
        "is_8_distance_review", "is_20_manual_position_review", "is_border_or_country_mismatch",
        "reference_disagrees_with_current_inclusion", "boundary_or_point_review", "scope_review_action", "manual_map_review_status",
        "reviewed_point_role", "visual_review_note"]
    return f[columns].sort_values(["reference_disagrees_with_current_inclusion", "boundary_or_point_review", "resort_id"], ascending=[False, False, True]).reset_index(drop=True)


def build_review_map(root, register, boundary):
    import folium
    from snow_checkpoint_map import european_boundaries
    root = Path(root)
    m = folium.Map(location=[46, 10], zoom_start=6, tiles=None, prefer_canvas=True, control_scale=True)
    m.default_js = []; m.default_css = []
    folder = root / "docs/assets"
    m.get_root().header.add_child(folium.Element("<style>" + (folder / "leaflet-1.9.4.css").read_text() + "</style>"))
    for name in ["leaflet-1.9.4.js", "jquery-3.7.1.min.js"]:
        m.get_root().header.add_child(folium.Element("<script>" + (folder / name).read_text().replace("</script", "<\\/script") + "</script>"))
    folium.GeoJson(european_boundaries(root), name="Country outlines", control=False,
                   style_function=lambda _: {"color": "#9ca9b0", "weight": .7, "fillColor": "#eef2f4", "fillOpacity": .6}).add_to(m)
    folium.GeoJson(boundary, name="2025 Alpine Convention reference perimeter",
                   style_function=lambda _: {"color": "#007b78", "weight": 1.5, "fillColor": "#007b78", "fillOpacity": .07}).add_to(m)
    groups = {"distance": folium.FeatureGroup(name="Original 8 distance-review cases", show=True),
              "manual": folium.FeatureGroup(name="Original 20 approximate corrections: screening recorded", show=True),
              "scope": folium.FeatureGroup(name="Other scope/boundary discrepancies", show=True),
              "other": folium.FeatureGroup(name="All other retained resort entries", show=False)}
    for row in register.itertuples(index=False):
        categories = []
        if row.is_8_distance_review:categories.append("distance")
        if row.is_20_manual_position_review:categories.append("manual")
        if not categories:
            categories = ["scope" if row.reference_disagrees_with_current_inclusion or row.boundary_or_point_review else "other"]
        name = html.escape(str(row.resort_name))
        popup = (f"<b>{name}</b><br>Country: {html.escape(row.country)}<br>Selected: {row.in_alpine_analysis_set}"
                 f"<br>Stored point inside reference: {row.point_inside_reference_perimeter}"
                 f"<br>Existing scope: {html.escape(row.scope_decision)}<br>Action: {html.escape(row.scope_review_action)}"
                 f"<br>Distance to retained access reference: {row.current_to_retained_access_km:.2f} km"
                 f"<br><a href='{html.escape(row.source_url, quote=True)}' target='_blank' rel='noopener'>Listed lift-access evidence</a>"
                 f"<br>Visual screening: {html.escape(row.manual_map_review_status)}"
                 f"<br>Original point role: {html.escape(row.reviewed_point_role)}"
                 f"<br>Original point observation: {html.escape(row.visual_review_note)}<br>This is not a ski-base elevation check.")
        for category in categories:
            color = {"distance": "#d55e00", "manual": "#0072b2", "scope": "#b2182b", "other": "#778b96"}[category]
            folium.CircleMarker([row.latitude, row.longitude], radius=5, color=color, fill=True,
                                tooltip=name, popup=folium.Popup(popup, max_width=420)).add_to(groups[category])
            if category != "other":
                folium.CircleMarker([row.nearest_access_latitude, row.nearest_access_longitude], radius=3,
                                    color="#111111", fill=True, tooltip=name + " - retained source access reference").add_to(groups[category])
                folium.PolyLine([[row.latitude, row.longitude], [row.nearest_access_latitude, row.nearest_access_longitude]],
                                color=color, weight=1.5).add_to(groups[category])
    for g in groups.values():g.add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    flagged = register.loc[register.is_8_distance_review | register.is_20_manual_position_review]
    if not flagged.empty:
        m.fit_bounds([[float(flagged.latitude.min())-.15, float(flagged.longitude.min())-.15],
                      [float(flagged.latitude.max())+.15, float(flagged.longitude.max())+.15]])
    notice = ("<div style='position:fixed;bottom:22px;left:12px;z-index:1000;background:white;padding:12px;max-width:410px;font:13px Arial'>"
              "<b>Location review - no scope decisions changed</b><br>Coloured points: stored positions. Black points: retained listed access references. "
              "Lines compare the two. The 27-case assistant visual screening and three corrections are documented separately; no ski-base elevation is certified. "
              "The default map works offline; source-page links need internet.<br>"
              "Boundary: Eurac Research & Permanent Secretariat of the Alpine Convention (2025), CC BY 4.0. "
              "An administrative perimeter is a reference, not a resort footprint or elevation measurement.</div>")
    m.get_root().html.add_child(folium.Element(notice))
    m.get_root().header.add_child(folium.Element("<!-- Leaflet BSD-2-Clause\n" + (folder / "Leaflet-LICENSE.txt").read_text()
        + "\njQuery MIT\n" + (folder / "jQuery-LICENSE.txt").read_text() + " -->"))
    m.save(str(root / "docs/resort_location_review.html"))


def run_audit(root):
    root = Path(root)
    boundary = load_boundary(root)
    features = pd.read_csv(root / "data/processed/resorts_features.csv")
    access = pd.read_csv(root / "data/processed/resort_coordinate_verification.csv")
    from resort_location_followup import REVIEW, load_review
    reviewed = load_review(root) if (root / REVIEW).exists() else None
    register = review_register(features, access, boundary, reviewed)
    register.to_csv(root / "data/processed/resort_scope_reference_audit.csv", index=False)
    flagged = register[register.is_8_distance_review | register.is_20_manual_position_review].copy()
    flagged.to_csv(root / "data/processed/resort_visual_review.csv", index=False)
    build_review_map(root, register, boundary)
    summary = {"n_retained": len(register), "n_selected": int(register.in_alpine_analysis_set.sum()),
               "selected_points_outside_reference": int((register.in_alpine_analysis_set & ~register.point_inside_reference_perimeter).sum()),
               "excluded_points_inside_reference": int((~register.in_alpine_analysis_set & register.point_inside_reference_perimeter).sum()),
               "n_distance_reviews": int(register.is_8_distance_review.sum()), "n_manual_position_reviews": int(register.is_20_manual_position_review.sum()),
               "n_unique_map_review_positions": len(flagged),
               "n_map_review_overlap": int((register.is_8_distance_review & register.is_20_manual_position_review).sum()),
               "manual_scope_reviews_pending_selected": int((register.in_alpine_analysis_set & register.manual_scope_review_pending).sum()),
               "manual_map_reviews_completed_by_this_script": 0,
               "assistant_visual_screenings_recorded": 0 if reviewed is None else len(reviewed),
               "source_access_corrections_recorded": 0 if reviewed is None else int(reviewed.action.eq("replace_with_named_source_access").sum()),
               "sample_changed": False, "source_manifest": MANIFEST}
    (root / "data/processed/resort_scope_reference_status.json").write_text(json.dumps(summary, indent=2) + "\n")
    return register, summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--download-boundary", action="store_true")
    args = p.parse_args()
    root = project_root(Path(__file__).resolve().parent)
    if args.download_boundary:download_boundary(root)
    _, summary = run_audit(root)
    print(json.dumps(summary, indent=2))
    print("Ready: docs/resort_location_review.html. No manual review or sample change was claimed.")


if __name__ == "__main__":
    main()
