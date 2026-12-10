"""Version selection, cache separation and limits of the small V2 diagnostic."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cerra_land import cache_target, request_for_dates, validate_request
from cerra_v2_check import probe_comparison, run_lock, v2_cache_status, v2_request


class V2Tests(unittest.TestCase):
    def test_explicit_official_version_value_is_in_separate_cache(self):
        request = v2_request(ROOT, ["2025-02-15"])
        self.assertEqual(request["version"], "2")
        self.assertNotEqual(cache_target(ROOT, request), cache_target(ROOT, request_for_dates(["2025-02-15"])))

    def test_v2_is_not_claimed_for_the_early_study_decade(self):
        with self.assertRaisesRegex(ValueError, "unavailable"):
            v2_request(ROOT, ["1995-02-15"])

    def test_scalar_multi_character_selection_is_not_iterated_as_letters(self):
        form = [{"name": "selection", "details": {"values": ["long_value"]}}]
        validate_request({"selection": "long_value"}, form, [{"selection": ["long_value"]}])
        with self.assertRaises(ValueError):
            validate_request({"selection": "long_value"}, form, [{"selection": ["l"]}])

    def panels(self):
        old = pd.DataFrame({"station_id": ["A", "B", "C"], "valid_time_utc": ["2025-02-15T06:00:00+00:00"]*3,
                            "snow_depth_m": [.25, .375, 0], "grid_lat": [46., 47., 48.], "grid_lon": [8., 8., 8.], "grid_id": ["grid"]*3})
        return old.copy(), old

    def test_finer_sample_values_are_not_certified_as_accuracy_or_trends(self):
        new, old = self.panels()
        new["snow_depth_m"] = [.31, .35, 0]
        result, summary = probe_comparison(new, old)
        self.assertEqual(summary["n_off_old_0_125m_lattice"], 2)
        self.assertEqual(summary["n_changed_30cm_classifications"], 1)
        self.assertIn("not_validated", summary["status"])
        self.assertNotIn("mae_days", summary)
        self.assertEqual(len(result), 3)

    def test_all_zero_sample_is_inconclusive(self):
        new, old = self.panels()
        new["snow_depth_m"] = 0.
        _, summary = probe_comparison(new, old)
        self.assertEqual(summary["n_nonzero_depths"], 0)
        self.assertEqual(summary["n_off_old_0_125m_lattice"], 0)
        self.assertIn("inconclusive", summary["interpretation"])

    def test_equivalent_utc_spellings_join_as_the_same_timestamp(self):
        new, old = self.panels()
        old["valid_time_utc"] = "2025-02-15T06:00:00Z"
        result, summary = probe_comparison(new, old)
        self.assertEqual(len(result), 3)
        self.assertEqual(summary["n_changed_depths"], 0)

    def test_wrong_day_station_grid_or_duplicate_cannot_enter_comparison(self):
        for problem in ("day", "station", "grid", "duplicate"):
            with self.subTest(problem=problem):
                new, old = self.panels()
                if problem == "day": new["valid_time_utc"] = "2025-02-16T06:00:00+00:00"
                if problem == "station": new.loc[0, "station_id"] = "other"
                if problem == "grid": new.loc[0, "grid_lat"] += .1
                if problem == "duplicate": new = pd.concat([new, new.iloc[:1]])
                with self.assertRaises(ValueError): probe_comparison(new, old)

    def test_two_simultaneous_copies_in_one_workspace_are_blocked(self):
        with tempfile.TemporaryDirectory() as folder:
            with run_lock(folder):
                with self.assertRaisesRegex(RuntimeError, "already running"):
                    with run_lock(folder): pass

    def test_cache_status_is_version_two_and_does_not_request_missing_files(self):
        from unittest.mock import patch
        with patch("cerra_v2_check.download_request",side_effect=FileNotFoundError) as download:
            text = v2_cache_status(ROOT)
        self.assertIn("Complete V2 monthly cache files: 0/5",text)
        self.assertEqual(download.call_count,6)
        self.assertTrue(all(call.kwargs.get("cached_only") is True and call.args[1]["version"]=="2" for call in download.call_args_list))


if __name__ == "__main__":
    unittest.main()
