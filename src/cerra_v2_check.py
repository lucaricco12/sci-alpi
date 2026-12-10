"""Check explicitly requested CERRA-Land Version 2 without replacing old results.

Default is an offline request plan. --probe retrieves one field, not a winter.
Only --download-winter submits the five sequential monthly screening requests.
No mode publishes resort risk, a climate-price coefficient or a validated trend.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pandas as pd

from cerra_land import (API, DATASET, cache_target, compare_winter, download_request,
                        expected_times, file_hash, inspect_grib, last_error_command, monthly_requests,
                        request_for_dates, validate_request)
from snow_validation import load_observations, project_root
from cds_errors import provider_detail, retrieval_error

SNAPSHOT = "data/config/cerra_land_cds_v2"
ANNOUNCEMENT = "https://forum.ecmwf.int/t/new-version-for-cerra-land-data-for-the-period-may-2021-july-2025/15720"
PROBE_DAY = "2025-02-15"
OUTPUT = "data/raw/cerra_land_v2"


def v2_request(root, dates, valid_hour=6):
    request = request_for_dates(dates, valid_hour)
    # The live CDS message published 4 December explicitly specifies this value.
    request["version"] = "2"
    folder = Path(root) / SNAPSHOT
    validate_request(request, json.loads((folder / "form.json").read_text()),
                     json.loads((folder / "constraints.json").read_text()))
    return request


def write_plan(root):
    request = v2_request(root, [PROBE_DAY])
    plan = {"dataset": DATASET, "version": "2", "announcement": ANNOUNCEMENT,
            "metadata_snapshot": SNAPSHOT, "default_version_without_keyword": "1",
            "coverage": "May 2021 to July 2025 only; not all 20 study winters",
            "probe_request": request, "n_fields": len(expected_times(request)),
            "valid_time_utc": expected_times(request)[0].isoformat(),
            "cache_file": str(cache_target(root, request).relative_to(root)),
            "status": "plan_only; no authenticated V2 result verified",
            "limits": "The rerun announcement does not certify snow precision, station agreement or decade trends."}
    path = Path(root) / "data/config/cerra_land_v2_plan.json"
    path.write_text(json.dumps(plan, indent=2) + "\n")
    return plan


def probe_comparison(new, original):
    """Compare the same station, timestamp and grid cell, not different days."""
    new, original = new.copy(), original.copy()
    keys = ["station_id", "valid_time_utc"]
    for frame in (new, original):
        frame["valid_time_utc"] = pd.to_datetime(frame.valid_time_utc, utc=True)
        if frame.empty or frame.duplicated(keys).any():
            raise ValueError("A non-empty panel with unique station/time keys is required.")
    times = pd.to_datetime(new.valid_time_utc, utc=True)
    if times.nunique() != 1:
        raise ValueError("The precision probe must contain exactly one timestamp.")
    old = original.loc[pd.to_datetime(original.valid_time_utc, utc=True).eq(times.iloc[0])].copy()
    if set(new.station_id) != set(old.station_id):
        raise ValueError("The original and V2 probe station sets differ.")
    cols = keys + ["snow_depth_m", "grid_lat", "grid_lon", "grid_id"]
    out = new[cols].merge(old[cols], on=keys, suffixes=("_v2", "_original"), validate="one_to_one")
    for c in ("grid_lat", "grid_lon"):
        if not np.allclose(out[c + "_v2"], out[c + "_original"], atol=1e-8, rtol=0):
            raise ValueError("Grid coordinates changed: do not call this a same-cell precision comparison.")
    if not out.grid_id_v2.eq(out.grid_id_original).all():
        raise ValueError("Grid definitions differ between extractions.")
    values = out.snow_depth_m_v2.to_numpy(float)
    old_values = out.snow_depth_m_original.to_numpy(float)
    if not np.isfinite(values).all() or (values < 0).any() or not np.isfinite(old_values).all() or (old_values < 0).any():
        raise ValueError("Invalid V2 depths; missing depth is not zero snow.")
    out["difference_m"] = out.snow_depth_m_v2 - out.snow_depth_m_original
    out["v2_off_old_0_125m_lattice"] = np.abs(values / .125 - np.rint(values / .125)) > 1e-5
    out["original_at_least_30cm"] = out.snow_depth_m_original.ge(.30)
    out["v2_at_least_30cm"] = out.snow_depth_m_v2.ge(.30)
    summary = {"version": "2", "valid_time_utc": times.iloc[0].isoformat(),
               "n_stations": len(out), "n_changed_depths": int(out.difference_m.abs().gt(1e-6).sum()),
               "n_nonzero_depths": int((values > 0).sum()),
               "n_off_old_0_125m_lattice": int(out.v2_off_old_0_125m_lattice.sum()),
               "n_changed_30cm_classifications": int(out.original_at_least_30cm.ne(out.v2_at_least_30cm).sum()),
               "status": "one_field_diagnostic_only; model_accuracy_and_trends_not_validated",
               "interpretation": "Values off the old lattice demonstrate finer values in this sample, not accurate station depths. No off-lattice values is inconclusive for one day."}
    return out.sort_values("station_id"), summary


@contextmanager
def run_lock(root):
    """Prevent two copies submitting V2 requests in the same Codespace."""
    folder = Path(root) / OUTPUT
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "workflow.lock").open("a") as handle:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("A V2 workflow is already running in this workspace. Leave that terminal running.") from None
        try:
            yield folder
        finally:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def export_zip(folder, stem, payloads):
    target = folder / (stem + ".zip")
    manifest = {name: hashlib.sha256(data).hexdigest() for name, data in payloads.items()}
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        for name, data in payloads.items():
            archive.writestr(name, data)
        archive.writestr("manifest.json", json.dumps(manifest, indent=2) + "\n")
    return target


def probe(root, cached_only=False):
    plan = write_plan(root)
    request = plan["probe_request"]
    with run_lock(root) as folder:
        print("V2: one field valid 15 February 2025 at 06 UTC. Do not restart while waiting.", flush=True)
        path = download_request(root, request, cached_only=cached_only)
        stations = load_observations(root).drop_duplicates("station_id").reset_index(drop=True)
        new = inspect_grib(path, request, stations)
        original = pd.read_csv(Path(root) / "data/processed/cerra_land_2025_station_depths.csv")
        result, summary = probe_comparison(new, original)
        summary.update({"request": request, "response_sha256": file_hash(path),
                        "announcement": ANNOUNCEMENT})
        stem = "v2_probe_" + PROBE_DAY
        csv = result.to_csv(index=False).encode()
        report = (json.dumps(summary, indent=2) + "\n").encode()
        (folder / (stem + ".csv")).write_bytes(csv)
        (folder / (stem + ".json")).write_bytes(report)
        target = export_zip(folder, stem, {stem + ".csv": csv, stem + ".json": report,
                            "grib_inspection.json": path.with_suffix(".inspection.json").read_bytes()})
    print(json.dumps(summary, indent=2))
    print("Share the small diagnostic ZIP:", target.relative_to(root))
    print("This does not replace the published V1 screening or validate all-resort snow risk.")
    return summary


def v2_cache_status(root, winter=2025):
    """Read exact V2 file receipts and private job-record presence; no API call."""
    from cerra_resume import read_job
    items = [("probe", v2_request(root, [PROBE_DAY]))]
    for item in monthly_requests(winter):
        dates = [t.date() for t in expected_times(item["request"])]
        items.append((item["calendar_month"], v2_request(root, dates)))
    lines = ["LOCAL V2 cache check only; no key is read and no job is submitted."]
    complete = 0
    for label, request in items:
        target = cache_target(root, request)
        try:
            download_request(root, request, cached_only=True)
            state = "file + request + SHA-256 agree"
            complete += label != "probe"
        except FileNotFoundError:
            state = "partial download present" if target.with_suffix(".part").exists() else "not downloaded here"
        except (ValueError, OSError) as error:
            state = "local file needs review: " + str(error)
        saved = read_job(target.with_suffix(".job.json"), DATASET, request)
        if saved is not None:
            state += "; private job reference saved" if saved.get("job_id") else "; submission outcome needs checking"
        lines.append(label + ": " + state)
    lines.append(f"Complete V2 monthly cache files: {complete}/5. File checks do not establish model accuracy.")
    lines.append(f"Next: --check-winter {winter} reads completed files only." if complete == 5
                 else f"Use --job-status {winter} for exact saved-job state. --resume-winter returns when a server job is not ready.")
    return "\n".join(lines)


def v2_job_status(root, winter):
    """Read caches and exact saved job states once; never submit or download."""
    from cerra_resume import RecoveryError, read_job, saved_job_metadata
    lines = [f"V2 winter {winter}: read-only status, no submission, download or queue polling loop."]
    client = None
    complete = 0
    key = os.environ.get("CDSAPI_KEY")
    try:
        for item in monthly_requests(winter):
            dates = [t.date() for t in expected_times(item["request"])]
            request = v2_request(root, dates)
            target = cache_target(root, request)
            try:
                download_request(root, request, cached_only=True)
                complete += 1
                lines.append(item["calendar_month"] + ": LOCAL FILE COMPLETE (request/hash agree)")
                continue
            except FileNotFoundError:
                pass
            except ValueError:
                lines.append(item["calendar_month"] + ": LOCAL CACHE NEEDS REVIEW (incomplete pair or hash mismatch)")
            saved = read_job(target.with_suffix(".job.json"), DATASET, request)
            if not saved or not saved.get("job_id"):
                state = "submission outcome unknown" if saved else "no local saved job reference; use --queue for an older active job"
                lines.append(item["calendar_month"] + ": " + state)
                continue
            if client is None:
                if not (key or (Path.home()/".cdsapirc").is_file()):
                    raise RecoveryError("Private CDS setup is needed to read the saved server job. No new job was submitted.")
                import cdsapi
                options = dict(url=API, quiet=True, debug=False, progress=False, timeout=20, retry_max=1, sleep_max=20, delete=False)
                if key:
                    options["key"] = key
                client = cdsapi.Client(**options)
            metadata = saved_job_metadata(client, DATASET, request, target.with_suffix(".job.json"))
            status = metadata.get("status")
            label = status if status in {"accepted", "running", "successful", "failed", "rejected", "dismissed", "deleted"} else "unknown state"
            line = item["calendar_month"] + ": SERVER " + label.upper()
            partial = target.with_suffix(".part")
            if partial.is_file():
                line += f"; partial file {partial.stat().st_size:,} bytes"
            lines.append(line)
            if status in {"failed", "rejected"}:
                meta = metadata.get("metadata") or {}
                details = {k: meta[k] for k in ("reason", "message", "detail", "error", "traceback") if meta.get(k)}
                logs = meta.get("log")
                if isinstance(logs, list) and logs:
                    details["server_log"] = logs[-3:]
                if details:
                    lines.append("  Provider details (redacted): " + provider_detail(SimpleNamespace(json=lambda: details), (key,getattr(client,"key",None))))
        lines.append(f"Complete local V2 month files: {complete}/5. Server success is not yet a locally verified snow result.")
    except RecoveryError as error:
        raise RecoveryError("\n".join(lines + ["STATUS CHECK STOPPED: " + str(error)])) from None
    except Exception as error:
        message = retrieval_error(error, secret_values=(key,getattr(client,"key",None)))
        raise RuntimeError("\n".join(lines + ["STATUS READ FAILED: " + message])) from None
    return "\n".join(lines)


def ready_month_paths(root, items, requests):
    paths = {}
    for item, request in zip(items, requests):
        print("V2 month", item["calendar_month"], "— reuse file or check readiness once", flush=True)
        path = download_request(root, request, ready_only=True)
        if path is None:
            print("V2 winter NOT FINISHED. The server job is saved; this command is returning without waiting for the queue.", flush=True)
            print("Check later with --job-status; use --resume-winter again to collect ready results. No new winter comparison was exported.", flush=True)
            return None
        paths[item["calendar_month"]] = path
    return paths


def screen_winter(root, winter, cached_only=False, ready_only=False):
    if cached_only and ready_only:
        raise ValueError("Choose cached-only evaluation or a ready-only server step.")
    # V2 covers only full study winters ending 2022--2025.
    items = monthly_requests(winter)
    requests = [v2_request(root, pd.to_datetime([t.date() for t in expected_times(x["request"])])) for x in items]
    if not cached_only:
        report = Path(root) / OUTPUT / ("v2_probe_" + PROBE_DAY + ".json")
        if not report.exists():
            raise ValueError("Run the one-field --probe first. Do not start another whole winter yet.")
        saved = json.loads(report.read_text())
        request = v2_request(root, [PROBE_DAY])
        path = download_request(root, request, cached_only=True)
        if saved.get("request") != request or saved.get("response_sha256") != file_hash(path):
            raise ValueError("The probe receipt no longer matches the explicit V2 file.")
        if saved.get("n_off_old_0_125m_lattice", 0) < 1:
            raise ValueError("The one-day probe has not demonstrated finer snow values. Review its ZIP before another long download.")
    with run_lock(root) as folder:
        paths = ready_month_paths(root,items,requests) if ready_only else None
        if ready_only and paths is None:
            return None
        stations = load_observations(root).drop_duplicates("station_id").reset_index(drop=True)
        panels, payloads, grid = [], {}, {}
        for item, request in zip(items, requests):
            print("V2 month", item["calendar_month"], "(sequential; reuses only exact V2 caches)", flush=True)
            path = paths[item["calendar_month"]] if ready_only else download_request(root, request, cached_only=cached_only)
            panels.append(inspect_grib(path, request, stations, grid))
            payloads[item["calendar_month"] + "_inspection.json"] = path.with_suffix(".inspection.json").read_bytes()
        daily = pd.concat(panels, ignore_index=True)
        comparison = compare_winter(root, daily, winter)
        metrics = []
        for model in ("cerra_land", "era5_land"):
            e = comparison[model + "_error_days"].to_numpy(float)
            metrics.append({"model": model, "bias_days": float(e.mean()), "mae_days": float(np.abs(e).mean()),
                            "rmse_days": float(np.sqrt(np.mean(e**2))), "n_stations": len(e)})
        stem = f"v2_winter_{winter}"
        payloads.update({stem + "_station_depths.csv": daily.to_csv(index=False).encode(),
                         stem + "_station_comparison.csv": comparison.to_csv(index=False).encode(),
                         stem + "_summary.json": (json.dumps({"version": "2", "winter": winter, "metrics": metrics,
                             "requests": requests, "resort_risk_validated": False,
                             "limits": "One recent Swiss winter; no early/recent trend validation or certified grid elevation."}, indent=2) + "\n").encode()})
        for name, data in payloads.items():
            (folder / name).write_bytes(data)
        target = export_zip(folder, stem, payloads)
    print(json.dumps(metrics, indent=2))
    print("Screening ZIP:", target.relative_to(root))
    print("All-resort risk and the climate-price question remain unvalidated.")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--probe", action="store_true", help="Retrieve one explicit V2 field, not a winter.")
    modes.add_argument("--check-probe", action="store_true", help="Read the explicit V2 cache only; no network.")
    modes.add_argument("--cache-status", action="store_true", help="Read V2 file/job-record presence only; no network or key access.")
    modes.add_argument("--queue", action="store_true", help="Read active CDS selections including version; no submissions or cancellations.")
    modes.add_argument("--job-status", type=int, choices=range(2022,2026), help="Read exact saved job states including successful/failed, once; no download or submission.")
    modes.add_argument("--resume-winter", "--step-winter", dest="step_winter", type=int, choices=range(2022,2026), help="One pass: collect ready files and leave unfinished server jobs pending; no queue wait loop.")
    modes.add_argument("--download-winter", type=int, choices=range(2022, 2026), help="Long blocking mode; prefer --resume-winter for short steps.")
    modes.add_argument("--check-winter", type=int, choices=range(2022, 2026), help="Read V2 caches only; no network.")
    args = parser.parse_args()
    root = project_root(Path(__file__).resolve().parent)
    try:
        if args.cache_status:
            print(v2_cache_status(root))
        elif args.queue:
            print(last_error_command(queue=True, root=root, probe=v2_request(root, [PROBE_DAY])))
        elif args.job_status:
            print(v2_job_status(root,args.job_status))
        elif args.step_winter:
            screen_winter(root,args.step_winter,ready_only=True)
        elif args.probe or args.check_probe:
            probe(root, cached_only=args.check_probe)
        elif args.download_winter or args.check_winter:
            screen_winter(root, args.download_winter or args.check_winter, cached_only=args.check_winter is not None)
        else:
            print(json.dumps(write_plan(root), indent=2))
            print("Offline plan only. To test using your existing private CDS setup: python src/cerra_v2_check.py --probe")
    except (RuntimeError, ValueError, FileNotFoundError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
