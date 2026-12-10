"""One-pass workflow and read-only exact-job diagnostics after long waits."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from cerra_land import DATASET,cache_target,expected_times,monthly_requests
from cerra_resume import write_job
from cerra_v2_check import ready_month_paths,v2_job_status,v2_request


class OnePassTests(unittest.TestCase):
    def test_pending_month_stops_before_later_months_or_scientific_processing(self):
        items=monthly_requests(2025)
        requests=[v2_request(ROOT,[t.date() for t in expected_times(x["request"])]) for x in items]
        with patch("cerra_v2_check.download_request",side_effect=[Path("synthetic-cached-month.grib"),None]) as download,patch("cerra_v2_check.inspect_grib") as inspect,patch("cerra_v2_check.compare_winter") as compare:
            self.assertIsNone(ready_month_paths(ROOT,items,requests))
        self.assertEqual(download.call_count,2)
        self.assertTrue(all(c.kwargs.get("ready_only") for c in download.call_args_list))
        inspect.assert_not_called();compare.assert_not_called()

    def test_status_without_local_job_references_needs_no_account_or_client(self):
        real_request=v2_request
        with tempfile.TemporaryDirectory() as folder,patch("cerra_v2_check.v2_request",side_effect=lambda root,dates:real_request(ROOT,dates)),patch("cdsapi.Client") as factory:
            text=v2_job_status(Path(folder),2025)
        factory.assert_not_called()
        self.assertIn("0/5",text);self.assertIn("no local saved job reference",text)

    def test_status_uses_cached_files_and_exact_failed_job_without_download_or_secrets(self):
        items=monthly_requests(2025)
        requests=[v2_request(ROOT,[t.date() for t in expected_times(x["request"])]) for x in items]
        real_request=v2_request
        key="synthetic-private-status-key"
        failed=SimpleNamespace(json={"processID":DATASET,"status":"failed","metadata":{"request":{"ids":requests[2]},"reason":key+" https://example.invalid/private-result"}},download=Mock(),delete=Mock())
        api=SimpleNamespace(get_remote=Mock(return_value=failed),submit=Mock())
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            for req in requests[:2]:
                target=cache_target(root,req);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b"GRIB-synthetic-status-only")
                target.with_suffix(".json").write_text(json.dumps({"dataset":DATASET,"request":req,"response_sha256":hashlib.sha256(target.read_bytes()).hexdigest()}))
            job=cache_target(root,requests[2]).with_suffix(".job.json");write_job(job,DATASET,requests[2],"synthetic-failed-status-job")
            with patch.dict(os.environ,{"CDSAPI_KEY":key}),patch("cerra_v2_check.v2_request",side_effect=lambda root,dates:real_request(ROOT,dates)),patch("cdsapi.Client",return_value=SimpleNamespace(client=api,key=key)) as factory:
                text=v2_job_status(root,2025)
        self.assertIn("2/5",text);self.assertIn("2025-02: SERVER FAILED",text)
        self.assertNotIn(key,text);self.assertNotIn("private-result",text);self.assertNotIn("synthetic-failed-status-job",text)
        self.assertEqual(factory.call_args.kwargs["timeout"],20)
        self.assertFalse(factory.call_args.kwargs["delete"])
        api.submit.assert_not_called();failed.download.assert_not_called();failed.delete.assert_not_called()

    def test_status_network_failure_keeps_partial_diagnostics_and_redacts_secrets(self):
        items=monthly_requests(2025)
        req=v2_request(ROOT,[t.date() for t in expected_times(items[0]["request"])])
        key="synthetic-network-error-key"
        api=SimpleNamespace(get_remote=Mock(side_effect=TimeoutError(key+" https://example.invalid/signed-result")),submit=Mock())
        real_request=v2_request
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);job=cache_target(root,req).with_suffix(".job.json")
            write_job(job,DATASET,req,"synthetic-error-job")
            with patch.dict(os.environ,{"CDSAPI_KEY":key}),patch("cerra_v2_check.v2_request",side_effect=lambda root,dates:real_request(ROOT,dates)),patch("cdsapi.Client",return_value=SimpleNamespace(client=api,key=key)):
                with self.assertRaises(RuntimeError) as caught:v2_job_status(root,2025)
        text=str(caught.exception)
        self.assertIn("read-only status",text);self.assertIn("STATUS READ FAILED",text)
        self.assertNotIn(key,text);self.assertNotIn("signed-result",text)
        api.get_remote.assert_called_once();api.submit.assert_not_called()


if __name__=="__main__":
    unittest.main()
