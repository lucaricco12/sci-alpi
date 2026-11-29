"""Exercise repaired-data audits, targeted SQLite refresh and cache-only CDS use."""
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cerra_land import cache_status, cache_target, download_request, monthly_requests, request_for_dates
from checkpoint_database import synchronise_roster_database, table_snapshot
from snow_reporting import audit_resorts


class CurrentAuditTests(unittest.TestCase):
    def test_repaired_rows_can_be_shuffled_without_overwriting_identity_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); folder = root / "data/processed"; folder.mkdir(parents=True)
            for name in ["resorts_features.csv", "resorts_geocoded_cache.csv", "snow_resort_input_review.csv"]:
                shutil.copyfile(ROOT / "data/processed" / name, folder / name)
            historical = (folder / "snow_resort_input_review.csv").read_bytes()
            first = audit_resorts(root).set_index("resort_id").sort_index()
            path = folder / "resorts_features.csv"
            pd.read_csv(path).iloc[::-1].to_csv(path, index=False)
            second = audit_resorts(root).set_index("resort_id").sort_index()
            pd.testing.assert_frame_equal(first.drop(columns="source_csv_row"), second.drop(columns="source_csv_row"))
            self.assertEqual(len(first), 293)
            self.assertEqual(int(first.cross_border_url.sum()), 5)
            self.assertEqual((folder / "snow_resort_input_review.csv").read_bytes(), historical)

    def test_conflicting_legacy_cache_is_flagged_not_used_as_a_coordinate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); folder = root / "data/processed"; folder.mkdir(parents=True)
            features = pd.read_csv(ROOT / "data/processed/resorts_features.csv").iloc[:1]
            features.to_csv(folder / "resorts_features.csv", index=False)
            cache = features[["resort_name", "country", "latitude", "longitude"]].copy()
            other = cache.copy(); other["latitude"] += 1
            pd.concat([cache, other]).to_csv(folder / "resorts_geocoded_cache.csv", index=False)
            result = audit_resorts(root)
            self.assertFalse(result.cache_coordinate_available.iloc[0])
            self.assertEqual(result.latitude.iloc[0], features.latitude.iloc[0])


class RosterDatabaseTests(unittest.TestCase):
    def test_only_coordinate_columns_change_and_second_run_is_a_noop(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root / "db").mkdir(); (root / "data/processed").mkdir(parents=True)
            source = root / "db/sci_alpi.db"
            shutil.copyfile(ROOT / "db/sci_alpi.db", source)
            shutil.copyfile(ROOT / "data/processed/resorts_snow_roster.csv", root / "data/processed/resorts_snow_roster.csv")
            with sqlite3.connect(source) as conn:
                conn.execute("UPDATE resort_roster SET latitude=latitude+1 WHERE resort_id=(SELECT MIN(resort_id) FROM resort_roster)")
                conn.commit()
                names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name!='resort_roster'")]
                before = table_snapshot(conn, names)
                roster_before = pd.read_sql_query("SELECT * FROM resort_roster ORDER BY resort_id", conn)
            result = synchronise_roster_database(root)
            self.assertEqual(result, {"n_roster_positions": 293, "changed_positions": 1})
            with sqlite3.connect(source) as conn:
                self.assertEqual(before, table_snapshot(conn, names))
                after = pd.read_sql_query("SELECT * FROM resort_roster ORDER BY resort_id", conn)
                pd.testing.assert_frame_equal(roster_before.drop(columns=["latitude", "longitude"]), after.drop(columns=["latitude", "longitude"]))
                self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            self.assertEqual(synchronise_roster_database(root)["changed_positions"], 0)
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), digest)


class CachedLandTests(unittest.TestCase):
    def cached_file(self, root, request):
        target = cache_target(root, request); target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"GRIB-synthetic-integrity-fixture-not-climate-evidence")
        target.with_suffix(".json").write_text(json.dumps({"dataset": "reanalysis-cerra-land", "request": request,
            "response_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}))
        return target

    def test_missing_cache_stops_without_constructing_a_client(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(sys.modules, {"cdsapi": None}):
            with self.assertRaises(FileNotFoundError):
                download_request(Path(directory), request_for_dates(["2025-04-15"]), cached_only=True)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_status_recognises_complete_months_without_claiming_accuracy(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(sys.modules, {"cdsapi": None}):
            root = Path(directory)
            shutil.copytree(ROOT / "data/config/cerra_land_cds", root / "data/config/cerra_land_cds")
            for item in monthly_requests(2025):
                self.cached_file(root, item["request"])
            output = cache_status(root)
            self.assertIn("5/5", output)
            self.assertIn("--check-winter 2025", output)
            self.assertIn("does not establish snow-model accuracy", output)
            target = cache_target(root, monthly_requests(2025)[0]["request"])
            target.write_bytes(b"tampered")
            self.assertIn("4/5", cache_status(root))
            self.assertIn("cache needs inspection", cache_status(root))


if __name__ == "__main__":
    unittest.main()
