"""Protect long-running V2 jobs against duplicate submissions after interruption."""
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cerra_land import DATASET, cache_target, download_request, request_for_dates
from cerra_resume import RecoveryError, find_existing, normalise, resume_download, saved_job_metadata, write_job


def request(version="2"):
    return {**request_for_dates(["2025-02-15"]), "version": version}


def remote(selected=None, status="accepted", job_id="synthetic-job-1"):
    selected = request() if selected is None else selected
    obj = SimpleNamespace(request_id=job_id,
                          json={"processID": DATASET, "status": status, "metadata": {"request": {"ids": selected}}},
                          delete=Mock())
    obj.download = Mock(side_effect=lambda path: Path(path).write_bytes(b"GRIB-synthetic-transfer-only"))
    return obj


def api_for(remotes=()):
    lookup = {r.request_id: r for r in remotes}
    rows = [{"jobID": r.request_id, "processID": r.json["processID"]} for r in remotes]
    page = SimpleNamespace(json={"jobs": rows}, next=None)
    return SimpleNamespace(get_jobs=Mock(return_value=page), get_remote=Mock(side_effect=lambda key: lookup[key]),
                           submit=Mock(), delete=Mock()), lookup


class ResumableTransferTests(unittest.TestCase):
    def test_ready_only_returns_for_pending_job_without_sdk_wait_or_download(self):
        r = remote(); api, lookup = api_for(); api.submit.return_value=r; lookup[r.request_id]=r
        with tempfile.TemporaryDirectory() as folder:
            ledger=Path(folder)/"job.json"; target=Path(folder)/"file.part"
            self.assertFalse(resume_download(SimpleNamespace(client=api),DATASET,request(),target,ledger,ready_only=True))
            self.assertFalse(resume_download(SimpleNamespace(client=api),DATASET,request(),target,ledger,ready_only=True))
            api.submit.assert_called_once(); r.download.assert_not_called()
            self.assertTrue(ledger.is_file()); self.assertFalse(target.exists())
            r.json["status"]="successful"
            self.assertTrue(resume_download(SimpleNamespace(client=api),DATASET,request(),target,ledger,ready_only=True))
            api.submit.assert_called_once(); r.download.assert_called_once()

    def test_read_only_saved_status_includes_terminal_states_without_mutations(self):
        for status in ["accepted","running","successful","failed","rejected"]:
            with self.subTest(status=status),tempfile.TemporaryDirectory() as folder:
                r=remote(status=status); api,_=api_for([r]); ledger=Path(folder)/"job.json"
                write_job(ledger,DATASET,request(),r.request_id)
                metadata=saved_job_metadata(SimpleNamespace(client=api),DATASET,request(),ledger)
                self.assertEqual(metadata["status"],status)
                api.submit.assert_not_called();r.download.assert_not_called();r.delete.assert_not_called()

    def test_pending_wrapper_does_not_promote_a_missing_file_or_resubmit(self):
        r=remote();api,lookup=api_for();api.submit.return_value=r;lookup[r.request_id]=r
        with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,{"CDSAPI_KEY":"synthetic-test-key"}),patch("cdsapi.Client",return_value=SimpleNamespace(client=api)):
            self.assertIsNone(download_request(folder,request(),ready_only=True))
            target=cache_target(folder,request())
            self.assertFalse(target.exists());self.assertFalse(target.with_suffix(".json").exists())
            self.assertTrue(target.with_suffix(".job.json").exists())
            self.assertIsNone(download_request(folder,request(),ready_only=True))
            api.submit.assert_called_once();r.download.assert_not_called()

    def test_download_timeout_retains_job_and_restart_does_not_submit_twice(self):
        r = remote(); api, lookup = api_for(); api.submit.return_value = r; lookup[r.request_id] = r
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"month.part"; ledger = Path(folder)/"month.job.json"
            r.download.side_effect = TimeoutError("synthetic transfer timeout")
            with self.assertRaises(TimeoutError): resume_download(SimpleNamespace(client=api), DATASET, request(), path, ledger)
            self.assertEqual(json.loads(ledger.read_text())["job_id"], r.request_id)
            self.assertEqual(stat.S_IMODE(ledger.stat().st_mode), 0o600)
            r.download.side_effect = lambda target: Path(target).write_bytes(b"GRIB-synthetic-only")
            resume_download(SimpleNamespace(client=api), DATASET, request(), path, ledger)
            api.submit.assert_called_once()
            self.assertEqual(path.read_bytes(), b"GRIB-synthetic-only")
            r.delete.assert_not_called()

    def test_old_unrecorded_active_job_is_found_and_reused(self):
        r = remote(); api, _ = api_for([r])
        with tempfile.TemporaryDirectory() as folder:
            ledger = Path(folder)/"job.json"
            resume_download(SimpleNamespace(client=api), DATASET, request(), Path(folder)/"file.part", ledger)
            api.submit.assert_not_called()
            self.assertEqual(json.loads(ledger.read_text())["job_id"], r.request_id)

    def test_successful_existing_job_can_be_downloaded_without_submission(self):
        r = remote(status="successful"); api, _ = api_for([r])
        with tempfile.TemporaryDirectory() as folder:
            resume_download(SimpleNamespace(client=api), DATASET, request(), Path(folder)/"file.part", Path(folder)/"job.json")
            api.submit.assert_not_called(); r.download.assert_called_once()

    def test_single_choice_scalar_and_list_are_equivalent_but_versions_are_not(self):
        self.assertEqual(normalise(request()), normalise({k: v if isinstance(v,list) else [v] for k,v in request().items()}))
        self.assertNotEqual(normalise(request()), normalise(request("1")))

    def test_version_one_job_cannot_be_reused_for_version_two(self):
        old = remote(request("1")); new = remote(job_id="synthetic-new-job"); api, _ = api_for([old]); api.submit.return_value = new
        with tempfile.TemporaryDirectory() as folder:
            resume_download(SimpleNamespace(client=api), DATASET, request(), Path(folder)/"file.part", Path(folder)/"job.json")
            api.submit.assert_called_once(); old.download.assert_not_called(); new.download.assert_called_once()

    def test_uncertain_submit_with_no_match_is_not_replayed(self):
        api, _ = api_for(); api.submit.side_effect = TimeoutError("synthetic lost reply")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"file.part"; ledger = Path(folder)/"job.json"
            with self.assertRaises(TimeoutError): resume_download(SimpleNamespace(client=api), DATASET, request(), path, ledger)
            self.assertEqual(json.loads(ledger.read_text())["phase"], "submitting")
            with self.assertRaisesRegex(RecoveryError, "unknown outcome"):
                resume_download(SimpleNamespace(client=api), DATASET, request(), path, ledger)
            api.submit.assert_called_once()

    def test_uncertain_submit_can_reattach_when_job_appears(self):
        r = remote(); api, _ = api_for([r])
        with tempfile.TemporaryDirectory() as folder:
            ledger = Path(folder)/"job.json"; write_job(ledger, DATASET, request(), phase="submitting")
            resume_download(SimpleNamespace(client=api), DATASET, request(), Path(folder)/"file.part", ledger)
            api.submit.assert_not_called(); r.download.assert_called_once()

    def test_failed_saved_job_is_not_silently_replaced(self):
        r = remote(status="failed"); api, _ = api_for([r])
        with tempfile.TemporaryDirectory() as folder:
            ledger = Path(folder)/"job.json"; write_job(ledger, DATASET, request(), r.request_id)
            with self.assertRaisesRegex(RecoveryError,"failed"):
                resume_download(SimpleNamespace(client=api), DATASET, request(), Path(folder)/"file.part", ledger)
            api.submit.assert_not_called(); r.download.assert_not_called(); r.delete.assert_not_called()

    def test_saved_reference_cannot_download_another_selection(self):
        r = remote(request("1")); api, _ = api_for([r])
        with tempfile.TemporaryDirectory() as folder:
            ledger = Path(folder)/"job.json"; write_job(ledger, DATASET, request(), r.request_id)
            with self.assertRaisesRegex(RecoveryError,"differs"):
                resume_download(SimpleNamespace(client=api), DATASET, request(), Path(folder)/"file.part", ledger)
            api.submit.assert_not_called(); r.download.assert_not_called()

    def test_uninspectable_relevant_job_stops_new_submission(self):
        r = remote(); r.json["metadata"] = {}; api, _ = api_for([r])
        with self.assertRaisesRegex(RecoveryError,"could not be inspected"):
            find_existing(api, DATASET, request())
        api.submit.assert_not_called()

    def test_near_match_with_extra_metadata_is_not_guessed_or_duplicated(self):
        r = remote({**request(),"download_format":"unarchived"}); api, _ = api_for([r])
        with self.assertRaisesRegex(RecoveryError,"could not be inspected"):
            find_existing(api,DATASET,request())
        api.submit.assert_not_called(); r.download.assert_not_called()

    def test_paginated_match_is_reused_and_truncated_search_stops(self):
        r = remote(); api, _ = api_for([r]); match_page = api.get_jobs.return_value
        api.get_jobs.return_value = SimpleNamespace(json={"jobs":[]},next=match_page)
        self.assertIs(find_existing(api,DATASET,request()),r)
        with self.assertRaisesRegex(RecoveryError,"incomplete"):
            find_existing(api,DATASET,request(),max_pages=1)
        api.submit.assert_not_called()

    def test_malformed_or_linked_ledger_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)/"source.json"; target.write_text("not-json")
            link = Path(folder)/"job.json"; link.symlink_to(target)
            api,_ = api_for()
            with self.assertRaises(RecoveryError):
                resume_download(SimpleNamespace(client=api),DATASET,request(),Path(folder)/"file.part",link)
            self.assertEqual(target.read_text(),"not-json"); api.get_jobs.assert_not_called(); api.submit.assert_not_called()

    def test_v2_download_uses_one_post_attempt_and_keeps_legacy_cache_contract(self):
        r = remote(); api, _ = api_for(); api.submit.return_value = r
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ,{"CDSAPI_KEY":"synthetic-test-private-key"}), patch("cdsapi.Client",return_value=SimpleNamespace(client=api)) as construct:
            target = download_request(folder,request())
            self.assertEqual(construct.call_args.kwargs["retry_max"],1)
            self.assertFalse(construct.call_args.kwargs["delete"])
            self.assertEqual(json.loads(target.with_suffix(".json").read_text())["request"],request())
            self.assertTrue(target.with_suffix(".job.json").is_file())
            self.assertNotIn("synthetic-test-private-key",target.with_suffix(".job.json").read_text())
            self.assertEqual(download_request(folder,request()),target)
            construct.assert_called_once(); api.submit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
