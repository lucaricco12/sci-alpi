"""Prevent stale geocodes from returning when the climate roster is rebuilt."""
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from resort_review import build_roster, synchronise_coordinates


class RosterSyncTests(unittest.TestCase):
    def inputs(self, root):
        for name in ["data/processed/snow_resort_input_review.csv",
                     "data/processed/resort_location_evidence.csv",
                     "data/config/resort_scope_decisions.csv",
                     "data/processed/resorts_features.csv",
                     "data/processed/resort_coordinate_verification.csv"]:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)

    def test_rebuild_uses_all_repaired_ids_and_is_repeatable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.inputs(root)
            features_path = root / "data/processed/resorts_features.csv"
            features = pd.read_csv(features_path).set_index("resort_id")
            # Changing feature row order cannot change an ID-based join.
            pd.read_csv(features_path).iloc[::-1].to_csv(features_path, index=False)
            preserved = features_path.read_bytes()
            first = build_roster(root)
            second = build_roster(root)
            pd.testing.assert_frame_equal(first, second)
            aligned = features.reindex(first.resort_id)
            np.testing.assert_allclose(first[["latitude", "longitude"]], aligned[["latitude", "longitude"]], rtol=0, atol=1e-8)
            self.assertEqual(len(first), 293)
            self.assertTrue(first.resort_id.is_unique)
            self.assertEqual(int(first.include_in_alpine_candidate_set.sum()), 275)
            self.assertEqual(int(first.country_for_analysis.eq("cross_border").sum()), 5)
            self.assertFalse(first.base_elevation_at_point_verified.any())
            self.assertFalse(first.snow_method_validated.any())
            audit = pd.read_csv(root / "data/processed/snow_roster_coordinate_sync_audit.csv")
            # The 23 November corrections plus Galtuer/Monte Bondone; Brocon was already among the 23.
            self.assertEqual(len(audit), 25)
            self.assertTrue({"galtuer-silvapark", "lagorai-passo-brocon-castello-tesino", "monte-bondone"} <= set(audit.resort_id))
            self.assertIn("hoch-ybrig-unteriberg-oberiberg", set(audit.resort_id))
            # The source is not rewritten by either roster build.
            self.assertEqual(preserved, features_path.read_bytes())

    def test_duplicate_or_missing_feature_ids_fail_without_overwriting_roster(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.inputs(root)
            roster = build_roster(root)
            target = root / "data/processed/resorts_snow_roster.csv"
            before = target.read_bytes()
            path = root / "data/processed/resorts_features.csv"
            features = pd.read_csv(path)
            features.loc[0, "resort_id"] = features.resort_id.iloc[1]
            features.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "same unique resort IDs"):
                synchronise_coordinates(root, roster)
            self.assertEqual(before, target.read_bytes())

    def test_invalid_corrected_coordinates_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.inputs(root)
            roster = build_roster(root)
            path = root / "data/processed/resorts_features.csv"
            features = pd.read_csv(path)
            features.loc[0, "latitude"] = 100
            features.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "complete and valid"):
                synchronise_coordinates(root, roster)


if __name__ == "__main__":
    unittest.main()
