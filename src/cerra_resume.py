"""Retain V2 job references privately and attach to existing exact selections.

Uses the documented ECMWF submit/get_remote/download interface. Never deletes
remote jobs, stores credentials/results URLs, or retries an uncertain submit.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import tempfile

class RecoveryError(RuntimeError):
    """A fixed, credential-free recovery instruction safe to show directly."""


ACTIVE_OR_READY = {"accepted", "running", "successful"}


def normalise(value):
    """CDS represents some single choices as scalars and others as lists."""
    if isinstance(value, dict):
        return {k: normalise(v) for k, v in sorted(value.items())}
    items = value if isinstance(value, list) else [value]
    return sorted(items, key=lambda v: json.dumps(v, sort_keys=True))


def write_job(path, dataset, request, job_id=None, phase="submitted"):
    path = Path(path)
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise RecoveryError("The saved job reference is a link or special file; it was preserved.")
    state = {"dataset": dataset, "request": request, "phase": phase,
             "updated_utc": datetime.now(timezone.utc).isoformat()}
    if job_id is not None:
        if not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", job_id):
            raise RecoveryError("The service returned an invalid job reference.")
        state["job_id"] = job_id
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".cerra-job-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(state, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def read_job(path, dataset, request):
    path = Path(path)
    if not path.exists() and not path.is_symlink():
        return None
    if path.is_symlink() or not path.is_file():
        raise RecoveryError("The saved job reference is not a regular file; no new request was submitted.")
    try:
        saved = json.loads(path.read_text())
    except (ValueError, OSError):
        raise RecoveryError("The saved job record cannot be read; it was preserved and no new job was submitted.") from None
    if (not isinstance(saved, dict) or saved.get("dataset") != dataset
            or saved.get("request") != request or saved.get("phase") not in {"submitting", "submitted", "file_downloaded"}):
        raise RecoveryError("The saved job reference does not match this request; it was preserved.")
    job_id = saved.get("job_id")
    if job_id is not None and (not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", job_id)):
        raise RecoveryError("Invalid saved job reference; no new request was submitted.")
    return saved


def selection(metadata):
    wrapper = (metadata.get("metadata") or {}).get("request")
    return wrapper.get("ids") if isinstance(wrapper, dict) else None


def remote_metadata(remote, dataset, request):
    metadata = remote.json
    selected = selection(metadata)
    if (metadata.get("processID") != dataset or not isinstance(selected, dict)
            or normalise(selected) != normalise(request)):
        raise RecoveryError("Saved/remote selection differs in dataset, version or request; no download or new submission was made.")
    return metadata


def exact_remote(remote, dataset, request):
    metadata = remote_metadata(remote, dataset, request)
    if metadata.get("status") not in ACTIVE_OR_READY:
        raise RecoveryError("The saved CDS job is failed, rejected or unavailable. Inspect with python src/cerra_land.py --last-error; it was not silently resubmitted.")
    return metadata["status"]


def find_existing(api, dataset, request, max_pages=5):
    """Search active/completed jobs, stopping safely if the view is incomplete."""
    page = api.get_jobs(limit=100, sortby="-created", status=sorted(ACTIVE_OR_READY))
    unknown = False
    for _ in range(max_pages):
        if page is None:
            if unknown:
                raise RecoveryError("Some CERRA job selections could not be inspected; no new request was submitted. Use --queue to review them.")
            return None
        jobs = page.json.get("jobs")
        if not isinstance(jobs, list):
            raise RecoveryError("CDS job-list response is incomplete; no new request was submitted.")
        for job in jobs:
            if job.get("processID") not in (None, dataset):
                continue
            job_id = job.get("jobID")
            if not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", job_id):
                unknown = True
                continue
            remote = api.get_remote(job_id)
            metadata = remote.json
            if metadata.get("processID") != dataset or metadata.get("status") not in ACTIVE_OR_READY:
                continue
            selected = selection(metadata)
            if not isinstance(selected, dict) or not selected:
                unknown = True
                continue
            recorded, wanted = normalise(selected), normalise(request)
            if recorded == wanted:
                return remote
            # A V2 selection with omitted/extra metadata but no conflicting
            # requested value might be the same job. Do not submit a copy on
            # that ambiguity. Unversioned/V1 jobs cannot satisfy V2.
            shared = recorded.keys() & wanted.keys()
            if (recorded.get("version") == wanted.get("version") and "version" in recorded
                    and all(recorded[k] == wanted[k] for k in shared)):
                unknown = True
        page = page.next
    if page is None and not unknown:
        return None
    raise RecoveryError("CDS job search was incomplete; no new request was submitted. Review the queue first.")


def resume_download(client, dataset, request, partial, job_file, ready_only=False):
    api = getattr(client, "client", None)
    if api is None or not all(callable(getattr(api, name, None)) for name in ("get_jobs", "get_remote", "submit")):
        raise RecoveryError("V2 recovery needs the current optional CDS client; install requirements-cerra-land.txt.")
    saved = read_job(job_file, dataset, request)
    if saved and saved.get("job_id"):
        remote = api.get_remote(saved["job_id"])
        print("Reattaching to the saved CDS job; no new job is submitted.", flush=True)
    else:
        remote = find_existing(api, dataset, request)
        if remote is not None:
            write_job(job_file, dataset, request, remote.request_id)
            print("Found a matching existing CDS job; reusing it without resubmission.", flush=True)
        elif saved is not None:
            raise RecoveryError("A previous submission has an unknown outcome and no matching job was found. No second submission was attempted; inspect --queue first.")
        else:
            # Mark uncertainty BEFORE the POST. A lost reply must not cause a
            # second POST on restart. Client HTTP retries are disabled for V2.
            write_job(job_file, dataset, request, phase="submitting")
            remote = api.submit(dataset, request)
            write_job(job_file, dataset, request, remote.request_id)
            print("CDS job submitted and its reference saved privately before waiting.", flush=True)
    status = exact_remote(remote, dataset, request)
    print("CDS job status:", status, "— queue/processing time is controlled by the provider.", flush=True)
    if ready_only and status != "successful":
        print("The server job is not finished. Its reference is saved; returning without polling or downloading.", flush=True)
        return False
    print("Downloading the result of the CDS job.", flush=True)
    remote.download(str(partial))
    write_job(job_file, dataset, request, remote.request_id, phase="file_downloaded")
    return True


def saved_job_metadata(client, dataset, request, job_file):
    """Read the exact saved job once, including failed/ready states; no wait."""
    saved = read_job(job_file, dataset, request)
    if saved is None or not saved.get("job_id"):
        return None
    api = getattr(client, "client", None)
    if api is None or not callable(getattr(api, "get_remote", None)):
        raise RecoveryError("The current CDS client is required to read saved job status.")
    return remote_metadata(api.get_remote(saved["job_id"]), dataset, request)
