"""Keep the uploaded one-field evidence separate from accuracy claims."""
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cerra_v2_review import MEMBERS, SAVED, STEM, import_handover, read_handover, saved_review, sha, validate_payloads


class ProbeReviewTests(unittest.TestCase):
    def payloads(self):
        return {name: (ROOT / SAVED / name).read_bytes() for name in MEMBERS}

    def rehash(self, payloads):
        payloads["manifest.json"] = json.dumps({n: sha(b) for n, b in payloads.items() if n != "manifest.json"}).encode()

    def test_received_values_reproduce_without_promoting_accuracy(self):
        review = saved_review(ROOT)
        self.assertEqual(review["n_changed_depths"], 19)
        self.assertEqual(review["n_off_old_0_125m_lattice"], 19)
        self.assertEqual(review["n_changed_30cm_classifications"], 0)
        self.assertEqual(review["n_above_30cm_v2"], 14)
        self.assertTrue(review["one_field_precision_check_passed"])
        self.assertFalse(review["full_winter_v2_accuracy_verified"])
        self.assertFalse(review["binary_grib_provided_for_independent_decode"])
        self.assertEqual(review["original_winter_mae_days_unchanged"], 48.05)

    def test_tampered_member_hash_is_rejected(self):
        payloads = self.payloads()
        payloads[STEM+".csv"] += b"\n"
        with self.assertRaisesRegex(ValueError, "hashes"):
            validate_payloads(ROOT, payloads)

    def test_self_consistent_false_summary_is_recomputed_not_trusted(self):
        payloads = self.payloads()
        summary = json.loads(payloads[STEM+".json"])
        summary["n_changed_30cm_classifications"] = 20
        payloads[STEM+".json"] = json.dumps(summary).encode()
        self.rehash(payloads)
        with self.assertRaisesRegex(ValueError, "summary differs"):
            validate_payloads(ROOT, payloads)

    def test_relabelled_version_and_changed_original_depth_are_rejected(self):
        for problem in ("version", "original"):
            with self.subTest(problem=problem):
                payloads = self.payloads()
                if problem == "version":
                    report = json.loads(payloads[STEM+".json"])
                    report["request"]["version"] = "1"
                    payloads[STEM+".json"] = json.dumps(report).encode()
                else:
                    data = pd.read_csv(BytesIO(payloads[STEM+".csv"]))
                    data.loc[0, "snow_depth_m_original"] += .125
                    payloads[STEM+".csv"] = data.to_csv(index=False).encode()
                self.rehash(payloads)
                with self.assertRaises(ValueError):
                    validate_payloads(ROOT, payloads)

    def test_archive_extras_and_duplicate_names_cannot_be_extracted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"unexpected.zip"
            with ZipFile(path, "w") as archive:
                for name, data in self.payloads().items(): archive.writestr(name, data)
                archive.writestr("../../outside.txt", b"not-project-data")
            with self.assertRaisesRegex(ValueError, "exactly"):
                read_handover(path)
            self.assertFalse((Path(folder)/"outside.txt").exists())

    def test_invalid_import_creates_no_project_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"wrong.zip"
            with ZipFile(path,"w") as archive: archive.writestr("wrong.txt",b"wrong")
            root = Path(folder)/"project"
            with self.assertRaises(ValueError): import_handover(root,path)
            self.assertFalse(root.exists())


if __name__ == "__main__":
    unittest.main()
