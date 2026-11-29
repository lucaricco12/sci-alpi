"""Inspect existing first-month fields to diagnose precision; never download."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from cerra_land import download_request, expected_times, monthly_requests, sphere_points, validate_header
from snow_validation import load_observations, project_root


def inspect_first_field(path, request, stations, daily):
    import eccodes as ec
    with Path(path).open("rb", buffering=0) as source:
        gid = ec.codes_grib_new_from_file(source)
        if gid is None:
            raise ValueError("No GRIB field in the cached file.")
        try:
            header = {key: ec.codes_get(gid, key) for key in
                      ("paramId", "units", "typeOfLevel", "stepType", "validityDate", "validityTime",
                       "dataDate", "dataTime", "endStep", "bitsPerValue")}
            time = validate_header(header, expected_times(request))
            packing = {key: ec.codes_get(gid, key) for key in
                       ("packingType", "binaryScaleFactor", "decimalScaleFactor", "referenceValue", "numberOfValues")}
            lat = np.asarray(ec.codes_get_array(gid, "latitudes"), dtype=float)
            lon = np.asarray(ec.codes_get_array(gid, "longitudes"), dtype=float)
            _, indices = cKDTree(sphere_points(lat, lon)).query(sphere_points(stations.lat.to_numpy(), stations.lon.to_numpy()))
            full = np.asarray(ec.codes_get_array(gid, "values"), dtype=float)
            element = np.asarray(ec.codes_get_elements(gid, "values", indices.tolist()), dtype=float)
            missing = ec.codes_get(gid, "missingValue")
            finite = full[np.isfinite(full) & (full != missing)]
            saved = daily.loc[pd.to_datetime(daily.valid_time_utc, utc=True).eq(time)].set_index("station_id").reindex(stations.station_id)
            if saved.snow_depth_m.isna().any():
                raise ValueError("No saved station values for the first field's time.")
            return {"valid_time_utc": time.isoformat(), **header, **packing,
                    "nominal_binary_step_m": float(2. ** packing["binaryScaleFactor"] * 10. ** (-packing["decimalScaleFactor"])),
                    "global_min_depth_m": float(finite.min()), "global_max_depth_m": float(finite.max()),
                    "n_finite_values": len(finite),
                    "full_array_vs_element_max_abs_m": float(np.max(np.abs(full[indices] - element))),
                    "full_array_vs_saved_max_abs_m": float(np.max(np.abs(full[indices] - saved.snow_depth_m.to_numpy()))),
                    "sample_size": len(stations)}
        finally:
            ec.codes_release(gid)


def main():
    root = project_root(Path(__file__).resolve().parent)
    folder = root / "data/raw/cerra_land"
    daily = pd.read_csv(folder / "winter_2025_station_depths.csv")
    stations = load_observations(root).drop_duplicates("station_id").sort_values("station_id")
    rows = []
    for item in monthly_requests(2025):
        # A missing file stops here: no client/import or submission fallback.
        path = download_request(root, item["request"], cached_only=True)
        row = {"calendar_month": item["calendar_month"], **inspect_first_field(path, item["request"], stations, daily)}
        rows.append(row)
        print(f"{row['calendar_month']}: bits={row['bitsPerValue']}; packing={row['packingType']}; "
              f"nominal_step={row['nominal_binary_step_m']:.9g} m; global_max={row['global_max_depth_m']:.9g} m; "
              f"full_vs_elements={row['full_array_vs_element_max_abs_m']:.9g} m; "
              f"full_vs_saved={row['full_array_vs_saved_max_abs_m']:.9g} m", flush=True)
    (folder / "winter_2025_packing_audit.json").write_text(json.dumps({
        "scope": "first field in each of five existing monthly files; no request submitted", "fields": rows}, indent=2) + "\n")
    print("Local packing check complete. Paste the five result lines in chat. This does not certify the provider's correction status.")


if __name__ == "__main__":
    main()
