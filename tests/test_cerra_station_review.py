"""Check handover integrity, independent arithmetic and precision diagnostics."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cerra_screening_analysis import PREFIX, precision_check, read_handover, read_saved
from export_cerra_screening import digest, export_screening
from snow_validation import write_csv_if_changed
import test_cerra_screening_handover as fixtures


class ImportedReviewTests(unittest.TestCase):
    def fixture(self, root):
        fixtures.HandoverTests().prepare(root)
        return export_screening(root)[0]

    def rewrite(self, archive, changes):
        with ZipFile(archive) as source:
            payloads = {name: source.read(name) for name in source.namelist()}
        changes(payloads)
        with ZipFile(archive, "w", ZIP_DEFLATED) as target:
            for name, value in payloads.items():
                target.writestr(name, value)

    def test_complete_handover_is_recomputed_without_network(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(sys.modules, {"cdsapi": None}):
            root = Path(directory); archive = self.fixture(root)
            daily, comparison, headers, sources, manifest, payloads = read_handover(root, archive)
            self.assertEqual(len(daily), 2720)
            self.assertEqual(len(comparison), 20)
            self.assertEqual(len(headers), 136)
            self.assertEqual(len(sources), 5)
            self.assertEqual(manifest["archive_sha256"], digest(archive.read_bytes()))
            self.assertEqual(len(payloads), 12)

    def test_payload_corruption_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); archive = self.fixture(root)
            self.rewrite(archive, lambda p: p.__setitem__("winter_2025_station_depths.csv", p["winter_2025_station_depths.csv"] + b"\n"))
            with self.assertRaisesRegex(ValueError, "payload hash"):
                read_handover(root, archive)

    def test_rehashing_an_altered_table_cannot_bypass_arithmetic_check(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); archive = self.fixture(root)
            def change(payloads):
                from io import BytesIO
                name = "winter_2025_station_depths.csv"
                daily = pd.read_csv(BytesIO(payloads[name])); daily.loc[0, "snow_depth_m"] = 0
                payloads[name] = daily.to_csv(index=False).encode()
                manifest = json.loads(payloads["manifest.json"]); manifest["files_sha256"][name] = digest(payloads[name])
                payloads["manifest.json"] = json.dumps(manifest).encode()
            self.rewrite(archive, change)
            with self.assertRaisesRegex(ValueError, "does not reproduce"):
                read_handover(root, archive)

    def test_wrong_reference_or_unexpected_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); archive = self.fixture(root)
            def change(payloads):
                manifest = json.loads(payloads["manifest.json"])
                manifest["reference_files_sha256"]["snow_station_validation.csv"] = "0" * 64
                payloads["manifest.json"] = json.dumps(manifest).encode()
            self.rewrite(archive, change)
            with self.assertRaisesRegex(ValueError, "reference files differ"):
                read_handover(root, archive)
            archive = self.fixture_archive_again(root)
            self.rewrite(archive, lambda p: p.__setitem__("../outside.csv", p.pop("winter_2025_station_depths.csv")))
            with self.assertRaisesRegex(ValueError, "allowlist"):
                read_handover(root, archive)
            self.assertFalse((root.parent / "outside.csv").exists())

    def fixture_archive_again(self, root):
        return export_screening(root)[0]

    def test_lattice_detection_does_not_flag_constant_or_finer_values(self):
        self.assertTrue(precision_check([.125, .25, .375, .5])["coarse_lattice_flag"])
        self.assertFalse(precision_check([0., 0., 0., 0.])["coarse_lattice_flag"])
        self.assertFalse(precision_check([.3, .301, .302, .303])["coarse_lattice_flag"])

    def test_saved_metadata_is_hash_checked_before_rebuilding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); archive = self.fixture(root)
            _, _, headers, sources, manifest, payloads = read_handover(root, archive)
            out = root / "data/processed"
            for suffix in ("station_depths", "station_comparison"):
                (out / f"{PREFIX}_{suffix}.csv").write_bytes(payloads[f"winter_2025_{suffix}.csv"])
            headers.to_csv(out / f"{PREFIX}_header_audit.csv", index=False)
            sources.to_csv(out / f"{PREFIX}_source_audit.csv", index=False)
            manifest["derived_files_sha256"] = {f"{PREFIX}_{suffix}.csv": digest((out / f"{PREFIX}_{suffix}.csv").read_bytes())
                                                for suffix in ("header_audit", "source_audit")}
            (out / f"{PREFIX}_handover_manifest.json").write_text(json.dumps(manifest))
            self.assertEqual(len(read_saved(root)[0]), 2720)
            with (out / f"{PREFIX}_header_audit.csv").open("a") as output:
                output.write("\n")
            with self.assertRaisesRegex(ValueError, "metadata hashes differ"):
                read_saved(root)

    def test_unchanged_numeric_exports_preserve_source_hash_but_real_changes_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.csv"
            path.write_text("count,coordinate\n1,46.1234567890123\n")
            before = path.read_bytes()
            same = pd.DataFrame({"count": [1], "coordinate": [46.123456789012305]})
            self.assertFalse(write_csv_if_changed(same, path))
            self.assertEqual(before, path.read_bytes())
            same.loc[0, "count"] = 2
            self.assertTrue(write_csv_if_changed(same, path))
            self.assertEqual(pd.read_csv(path)["count"].iloc[0], 2)


@unittest.skipUnless(importlib.util.find_spec("eccodes"), "Optional GRIB reader not installed")
class LocalPackingAuditTests(unittest.TestCase):
    def test_full_array_and_point_paths_agree_on_a_synthetic_lambert_field(self):
        from audit_cerra_packing import inspect_first_field
        from cerra_land import inspect_grib, request_for_dates
        from test_cerra_land import RealGribDecoderTests
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.grib"
            RealGribDecoderTests().write_grib(path, [20250415], lambert=True)
            stations = pd.DataFrame({"station_id": ["synthetic-A", "synthetic-B"], "lat": [46., 46.05], "lon": [8., 8.05]})
            request = request_for_dates(["2025-04-15"], 12)
            daily = inspect_grib(path, request, stations)
            result = inspect_first_field(path, request, stations, daily)
            self.assertEqual(result["sample_size"], 2)
            self.assertLess(result["full_array_vs_element_max_abs_m"], 1e-12)
            self.assertLess(result["full_array_vs_saved_max_abs_m"], 1e-12)
            self.assertGreater(result["nominal_binary_step_m"], 0)


if __name__ == "__main__":
    unittest.main()
