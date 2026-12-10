"""Reject altered winter handovers; reproduce the received negative result."""
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from cerra_v2_winter_review import MEMBERS, SAVED, STEM, SUMMARY_COUNTS, import_handover, read_handover, saved_review, sha, validate_payloads


class WinterReviewTests(unittest.TestCase):
    def payloads(self):
        return {name: (ROOT/SAVED/name).read_bytes() for name in MEMBERS}

    def rehash(self, data):
        data["manifest.json"] = json.dumps({n:sha(v) for n,v in data.items() if n != "manifest.json"}).encode()

    def test_completed_winter_reproduces_without_promoting_resort_accuracy(self):
        review = saved_review(ROOT)
        self.assertEqual(review["n_station_days"], 2720)
        self.assertEqual(review["models"][1]["mae_days"], 48.85)
        self.assertAlmostEqual(review["mae_change_v2_minus_v1_days"], .8)
        self.assertEqual(review["n_changed_30cm_station_days"], 20)
        self.assertEqual(review["n_off_old_0_125m_lattice"], 2570)
        self.assertEqual((review["n_stations_better_v2"], review["n_stations_worse_v2"], review["n_stations_tied_v2"]), (2,5,13))
        for flag in ("v2_reduces_mae_in_this_winter", "resort_risk_validated", "historical_trend_validated", "binary_grib_provided_for_independent_decode"):
            self.assertFalse(review[flag])

    def test_changed_member_bytes_are_rejected(self):
        data = self.payloads(); data[STEM+"_station_depths.csv"] += b"\n"
        with self.assertRaisesRegex(ValueError, "hashes"):
            validate_payloads(ROOT,data)

    def test_rehashed_false_metric_or_station_counts_are_not_trusted(self):
        for what in ("metric", "station"):
            with self.subTest(what=what):
                data=self.payloads()
                if what == "metric":
                    report=json.loads(data[STEM+"_summary.json"]); report["metrics"][0]["mae_days"]=1.0
                    data[STEM+"_summary.json"]=json.dumps(report).encode()
                else:
                    frame=pd.read_csv(BytesIO(data[STEM+"_station_comparison.csv"]))
                    frame.loc[0,"cerra_land_days_06utc"]=0
                    data[STEM+"_station_comparison.csv"]=frame.to_csv(index=False).encode()
                self.rehash(data)
                with self.assertRaisesRegex(ValueError, "differs"):
                    validate_payloads(ROOT,data)

    def test_changed_version_missing_day_or_moved_grid_is_rejected(self):
        for what in ("version", "missing_day", "grid", "header"):
            with self.subTest(what=what):
                data=self.payloads()
                if what in {"version","header"}:
                    name="2024-12_inspection.json"; report=json.loads(data[name])
                    if what=="version": report["request"]["version"]="1"
                    else: report["fields"][0]=report["fields"][1]
                    data[name]=json.dumps(report).encode()
                else:
                    name=STEM+"_station_depths.csv"; frame=pd.read_csv(BytesIO(data[name]))
                    if what=="missing_day": frame=frame.iloc[1:]
                    else: frame.loc[frame.station_id.eq("ABO"),"grid_lat"]+=.01
                    data[name]=frame.to_csv(index=False).encode()
                self.rehash(data)
                with self.assertRaises(ValueError): validate_payloads(ROOT,data)

    def test_invalid_archive_cannot_write_project_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            archive=Path(folder)/"bad.zip"; root=Path(folder)/"project"
            with ZipFile(archive,"w") as z:
                for name,value in self.payloads().items(): z.writestr(name,value)
                z.writestr("../../outside.txt",b"unexpected")
            with self.assertRaisesRegex(ValueError,"exactly"):
                import_handover(root,archive)
            self.assertFalse(root.exists())

    def test_valid_import_preserves_member_bytes_and_rechecks_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            archive=Path(folder)/"winter.zip"
            with ZipFile(archive,"w") as z:
                for name,value in self.payloads().items(): z.writestr(name,value)
            self.assertEqual(read_handover(archive),self.payloads())
            root=Path(folder)/"project"
            shutil.copytree(ROOT/"data/config/cerra_land_cds_v2",root/"data/config/cerra_land_cds_v2")
            (root/"data/processed").mkdir()
            for name in ("cerra_land_2025_station_depths.csv", "meteoswiss_station_winters.csv", "snow_station_validation.csv"):
                shutil.copy2(ROOT/"data/processed"/name,root/"data/processed"/name)
            imported=import_handover(root,archive)
            self.assertEqual(saved_review(root),imported)
            self.assertEqual({name:(root/SAVED/name).read_bytes() for name in MEMBERS},self.payloads())
            counts=pd.read_csv(root/SUMMARY_COUNTS);counts.loc[0,"v2_days"]=0
            counts.to_csv(root/SUMMARY_COUNTS,index=False)
            with self.assertRaisesRegex(ValueError,"Public station-count summary"):
                saved_review(root)


if __name__=="__main__":
    unittest.main()
