"""Check the actual saved numbers and protect recordings/source files."""
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from assemble_project_video import assemble, probe
from build_final_materials import collect_evidence, material_paths


class FinalEvidenceTests(unittest.TestCase):
    def test_saved_evidence_matches_the_checked_scope_and_prediction_rows(self):
        evidence, snow, countries, models, hours = collect_evidence(ROOT)
        self.assertEqual(evidence["selected_alpine_resorts"], 269)
        self.assertEqual(evidence["measured_station_winters"], 400)
        self.assertAlmostEqual(snow.iloc[0].lost_days, 15.38)
        self.assertEqual(countries["size"].sum(), 269)
        self.assertEqual(set(models.n), {268})
        self.assertTrue(np.isfinite(hours.to_numpy()).all())
        self.assertEqual(evidence["earnings_year_by_origin"]["CH"], 2023)
        self.assertIn("Climate-risk price premium", evidence["not_established"])
        winter=evidence["cerra_v2"]["winter_review"]
        self.assertEqual(winter["models"][1]["mae_days"],48.85)
        self.assertFalse(winter["resort_risk_validated"])
        self.assertEqual(evidence["course_handover"]["group_number"],"4")
        self.assertTrue(evidence["course_handover"]["official_assessment_rubric_verified"])
        self.assertFalse(evidence["course_handover"]["full_project_points_grid_verified"])
        self.assertEqual(evidence["course_handover"]["presentation_minutes"],15)
        self.assertTrue(evidence["course_handover"]["pdf_evidence_appendix_required"])
        self.assertTrue(evidence["postgresql"]["checks_passed"])

    def test_winter_review_inputs_must_be_tracked_before_packaging(self):
        paths=subprocess.check_output(["git","ls-files","-z"],cwd=ROOT).split(b"\0")
        missing=b"data/processed/cerra_land_v2_winter_2025/v2_winter_2025_station_depths.csv"
        with patch("build_final_materials.subprocess.check_output",return_value=b"\0".join(p for p in paths if p!=missing)):
            with self.assertRaisesRegex(ValueError,"tracked before packaging"):
                material_paths(ROOT)


class VideoProtectionTests(unittest.TestCase):
    @patch("assemble_project_video.shutil.which", return_value="test-only-tool")
    def test_an_existing_recording_cannot_be_the_output(self, _):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder)/f"student{i}.mp4" for i in range(3)]
            for path in paths: path.write_bytes(b"original-student-recording")
            with self.assertRaisesRegex(ValueError, "input recording"):
                assemble(paths, paths[0])
            self.assertTrue(all(p.read_bytes() == b"original-student-recording" for p in paths))

    @patch("assemble_project_video.subprocess.run")
    def test_silent_video_is_not_accepted_as_a_recorded_contribution(self, run):
        run.return_value.stdout = '{"streams":[{"codec_type":"video"}],"format":{"duration":"300"}}'
        with self.assertRaisesRegex(ValueError, "recorded speech"):
            probe("silent-test.mp4")

    @patch("assemble_project_video.shutil.which", return_value="test-only-tool")
    @patch("assemble_project_video.probe", return_value=400.)
    def test_overlong_recordings_are_not_silently_cut_or_accelerated(self, _, __):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder)/f"student{i}.mp4" for i in range(3)]
            for path in paths: path.write_bytes(b"original-student-recording")
            output = Path(folder)/"joined.mp4"
            with self.assertRaisesRegex(ValueError, "not cut or sped up"):
                assemble(paths, output)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
