"""Synthetic handover fixtures test integrity and isolation, not model accuracy."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cerra_land import DATASET, cache_target, compare_winter, expected_times, monthly_requests
from export_cerra_screening import export_screening
from snow_validation import load_observations, season_dates


class HandoverTests(unittest.TestCase):
    def prepare(self, root):
        folder = root / "data/processed"; folder.mkdir(parents=True)
        for name in ["meteoswiss_station_winters.csv", "snow_station_validation.csv"]:
            shutil.copyfile(ROOT / "data/processed" / name, folder / name)
        stations = load_observations(root).drop_duplicates("station_id")
        rows = []
        for row in stations.itertuples(index=False):
            for time in season_dates(2025) + pd.Timedelta(hours=6):
                rows.append({"station_id": row.station_id, "valid_time_utc": time.isoformat(), "snow_depth_m": .4,
                             "grid_lat": row.lat, "grid_lon": row.lon, "grid_distance_km": 0., "grid_id": "synthetic-test-grid",
                             "grid_elevation_verified": False, "model": "cerra_land"})
        daily = pd.DataFrame(rows)
        folder = root / "data/raw/cerra_land"; folder.mkdir(parents=True)
        daily.to_csv(folder / "winter_2025_station_depths.csv", index=False)
        compare_winter(root, daily, 2025).to_csv(folder / "winter_2025_station_comparison.csv", index=False)
        for item in monthly_requests(2025):
            request = item["request"]; target = cache_target(root, request)
            target.write_bytes(b"GRIB-synthetic-cache-for-export-tests-only")
            receipt = {"dataset": DATASET, "request": request, "response_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
            target.with_suffix(".json").write_text(json.dumps({**receipt, "unexpected_private_field": "synthetic-private-value"}))
            fields = []
            for time in expected_times(request):
                fields.append({"paramId": 3066, "units": "m", "typeOfLevel": "surface", "stepType": "instant",
                    "validityDate": int(time.strftime("%Y%m%d")), "validityTime": 600,
                    "dataDate": int(time.strftime("%Y%m%d")), "dataTime": 300, "endStep": 3, "bitsPerValue": 24,
                    "gridType": "regular_ll", "md5GridSection": "synthetic-test-grid"})
            inspection = {**receipt, "fields_checked": len(fields), "n_station_points": len(stations), "fields": fields,
                          "status": "file_structure_checked; model_accuracy_and_grid_elevation_not_validated"}
            target.with_suffix(".inspection.json").write_text(json.dumps(inspection))
        (root / ".cdsapirc").write_text("key: synthetic-credential-never-export\n")
        (folder / "unrelated.txt").write_text("synthetic-unrelated-content")
        return folder

    def test_archive_whitelist_recomputes_metrics_without_a_cds_client(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(sys.modules, {"cdsapi": None}):
            root = Path(directory); self.prepare(root)
            target, metrics = export_screening(root)
            with ZipFile(target) as archive:
                self.assertEqual(len(archive.namelist()), 13)
                self.assertFalse(any(name.endswith(".grib") or "cdsapirc" in name or "unrelated" in name for name in archive.namelist()))
                all_data = b"".join(archive.read(name) for name in archive.namelist())
                self.assertNotIn(b"synthetic-private-value", all_data)
                self.assertNotIn(b"synthetic-credential-never-export", all_data)
                manifest = json.loads(archive.read("manifest.json"))
                self.assertEqual(manifest["n_station_days"], 2720)
                self.assertIn("not validation", manifest["status"])
                for name, sha in manifest["files_sha256"].items():
                    self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), sha)
            self.assertEqual(len(metrics), 2)
            self.assertEqual(metrics[0]["n_stations"], 20)

    def test_changed_comparison_does_not_replace_a_previous_valid_handover(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); folder = self.prepare(root)
            target, _ = export_screening(root); before = target.read_bytes()
            path = folder / "winter_2025_station_comparison.csv"; data = pd.read_csv(path)
            data.loc[0, "cerra_land_days_06utc"] -= 1; data.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "Saved comparison differs"):
                export_screening(root)
            self.assertEqual(before, target.read_bytes())

    def test_changed_raw_file_cannot_be_exported_under_an_old_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); self.prepare(root)
            cache_target(root, monthly_requests(2025)[0]["request"]).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "hash does not match"):
                export_screening(root)

    def test_incomplete_header_history_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); self.prepare(root)
            path = cache_target(root, monthly_requests(2025)[0]["request"]).with_suffix(".inspection.json")
            data = json.loads(path.read_text()); data["fields"].pop(); path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "every checked GRIB header"):
                export_screening(root)


if __name__ == "__main__":
    unittest.main()
