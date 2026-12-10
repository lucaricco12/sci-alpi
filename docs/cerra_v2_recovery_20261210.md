# Recover a V2 winter run after a timeout

10 December 2026. Matthias reported an interruption after roughly 80 minutes. The exact terminal error and current account-side job state have not yet been supplied. A local timeout, a stopped Codespace and a rejected provider job are different failures; elapsed time alone does not identify the cause.

The original workflow already kept completed monthly files, but did not persist the ID of a pending request before waiting. The updated V2 transfer records that reference privately and can attach to a previously submitted exact request. It uses ECMWF's documented `submit`, `get_remote` and `download` API, verified against the installed client 0.6.0.

## First inspect the current state

In the same Codespace, paste:

```bash
git pull --ff-only https://github.com/lucaricco12/sci-alpi.git main && python src/cerra_v2_check.py --cache-status && python src/cerra_v2_check.py --queue
```

The first diagnostic reads **Version 2** file/request/hash agreement and job-reference presence locally, without a key or API call. The second reads active jobs and shows the version and date selection; it submits, downloads and cancels nothing. The active-job list alone does not list completed jobs; combine it with the local files and, if necessary, the retained error. Do not paste a key or private configuration into chat.

If all five monthly cache files are complete, evaluate them without any network request:

```bash
python src/cerra_v2_check.py --check-winter 2025
```

If files remain missing and the error has not established an account, licence or permanent request failure, recovery can use:

```bash
python src/cerra_v2_check.py --resume-winter 2025
```

`--resume-winter` is an alias of the updated `--download-winter`, not another parallel worker. Run only one copy. It preserves completed files, reattaches to saved jobs, and also searches active/successful account jobs for an exact request from an older interrupted script. Only a missing request with a sufficiently complete, inspectable search can be submitted. Scalar/list choices are normalised, but version, dates, forecast timing and all selection fields must agree. A V1 job cannot satisfy a V2 request.

## What the update protects

- A job ID is saved before queue/download waiting, under ignored `data/raw/cerra_land/*.job.json`, with owner-only permissions. Keys, result URLs and cookies are not stored there or printed in status output.
- On a download/polling interruption, rerunning uses that ID rather than submitting the same selection again.
- Older pending/successful jobs without a local ID can be found through a paginated search and reused. A missing recorded selection or truncated search stops a new submission instead of guessing.
- The SDK's automatic HTTP retries are disabled for V2 so an uncertain submission POST is not replayed invisibly. A marker is written before submission; if the reply was lost and no matching job can be found, the script stops for inspection rather than submitting twice.
- A saved failed/rejected job is not silently replaced. Review `python src/cerra_land.py --last-error` for the retained redacted cause. The legacy diagnostic reports the latest matching CERRA-Land failure; compare the displayed time with the V2 run.
- The original V1 workflow/cache identities remain unchanged. No remote job is deleted or cancelled, and no snow/price result is changed by recovery.

This prevents duplicate submissions through the supported recovery paths; it cannot guarantee provider availability or queue speed. A stopped Codespace stops its local program. `nohup` would not keep a stopped Codespace running. A remote request may still be active or complete, which the diagnostics check; the new saved ID is useful when the same persistent workspace is resumed. Do not delete its untracked caches or private job records merely to restart.

## What is still unverified

No live authenticated account, current user cache or remote job was inspected by the assistant for this patch. The local cache-status invocation and synthetic interruption tests validate the code, not the user's current download state. A precise diagnosis still needs the final terminal error or the two read-only diagnostic outputs.

The one-day V2 precision result remains 19 finer nonzero values and no changed 30 cm classifications. Full-winter accuracy is still pending; the original 48.05-day MAE remains the original-data result. Recovery code is not new scientific evidence.

Official API reference: https://github.com/ecmwf/ecmwf-datastores-client and https://ecmwf.github.io/ecmwf-datastores-client/ . Both document retrieving a previously submitted job by ID and downloading its result.
