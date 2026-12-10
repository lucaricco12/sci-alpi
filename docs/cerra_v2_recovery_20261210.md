# V2: check once, leave server work pending, collect ready results

> **Completed V2 follow-up — 10 December 2026:** the full 2720-value winter handover is checked. V2 has finer depths but MAE **48.85 days**, versus original **48.05**; no accuracy improvement in this selected winter. See [the current review](cerra_v2_winter_review_20261210.md) and updated video guide. No further bulk download is needed for the final scope. Earlier pending-winter/setup notes below are historical. The complete daily-data importer/updated course ZIP could not be published after the execution environment failed to restart; the current review and derived station-count summaries are available.


10 December 2026. Matthias reported an interruption after about 80 minutes, then another after about 100 minutes. The exact error and whether the Codespace itself stopped remain unconfirmed. An earlier screenshot showed two of five monthly files complete; that is an earlier observation, not the current account state.

The first recovery patch saved job references but still called the SDK's blocking download, which polls until a server result is ready. That protected the request but did not remove the long terminal wait. The current preferred workflow separates a read-only status check from a one-pass collection step.

## 1. Read the exact saved job state once

```bash
git pull --ff-only https://github.com/lucaricco12/sci-alpi.git main && python src/cerra_v2_check.py --job-status 2025
```

This checks the five V2 cache files and reads any exact saved server job, including **successful, failed and rejected** states. It does not submit or download, does not enter the SDK's queue-wait loop, and does not cancel anything. Network calls use a 20-second timeout and one attempt; this is not a guarantee for total wall-clock runtime across several calls. Job IDs, private keys and signed result URLs are not printed. Available provider error fields/log tails are redacted.

- **LOCAL FILE COMPLETE:** request and SHA-256 agree; the file can be reused.
- **SERVER ACCEPTED / RUNNING:** the provider has not reported completion. No local waiting is needed for this status command.
- **SERVER SUCCESSFUL:** the server reports a finished job; the file still needs retrieving and checking locally.
- **SERVER FAILED / REJECTED:** inspect the redacted reason before a new submission. A failed saved job is not silently replaced.
- **No local saved job reference:** this is not proof that no remote job exists. `--queue` reads older active jobs; the collection step can also search older successful exact selections.

The status command can be used in a second terminal while an older worker is running. Do not start a second collecting worker in parallel. If the old blocking worker is still running and you choose to switch to short steps, stop that local process with Ctrl+C in its terminal first; this does not send a remote cancellation.

## 2. Collect what is ready, without waiting in the queue

```bash
python src/cerra_v2_check.py --resume-winter 2025
```

`--resume-winter` (also `--step-winter`) now makes **one pass**. It reads completed files, attaches to exact existing jobs or submits a missing request when the safe search allows it. If a job is accepted/running, its private reference is retained and the command returns with **V2 winter NOT FINISHED**. It does not call the SDK's blocking result download for that pending job. Run it later to check/collect again; the interval does not determine provider priority.

A result reported successful can be downloaded. Actual file transfer, HTTP errors and the final GRIB/station analysis still take time; the no-wait claim concerns queue polling, not a fixed runtime or a faster provider. Requests stay sequential. Later months are not queued past the first pending month. Scientific processing and the winter ZIP wait until all five files are present.

Once all five files are complete, the same command inspects all fields and exports `data/raw/cerra_land_v2/v2_winter_2025.zip`. The offline alternative is `--check-winter 2025`. A returned shell prompt with **NOT FINISHED** is not a completed winter result.

`--download-winter 2025` remains an explicit **blocking** legacy option. Prefer the short-step mode for interactive use.

## What is protected

Private, owner-only job records under ignored `data/raw/cerra_land/*.job.json` are saved before waiting. Interrupted jobs can be attached by ID; older active/successful selections can be adopted through a bounded paginated search. Versions, all dates, forecast timing and other selection fields must agree. Ambiguous metadata, a lost submission reply or a failed saved job do not trigger a blind second POST. V2 automatic HTTP retries are disabled. No remote job is deleted or cancelled, and completed caches are preserved.

`--cache-status` remains local-only. `--queue` remains read-only but lists **active** jobs only, so zero active jobs is not proof of either success or failure. `python src/cerra_land.py --last-error` reads the latest retained matching failure; compare its timestamp with the V2 run.

The changes cannot guarantee provider availability, queue duration or that a stopped/deleted Codespace retained its local data. A remote job may still exist after the client stops; its actual state must be checked. No live private account or user cache was accessed by the assistant for this patch. Local synthetic tests validate the control flow, not the cause of the reported interruptions.

The one-day V2 result remains 19 finer nonzero depths with no changed 30 cm classifications. Full-winter accuracy remains pending; the original 48.05-day MAE, measured Swiss findings and price analysis are unchanged.

Official interface: https://github.com/ecmwf/ecmwf-datastores-client and https://ecmwf.github.io/ecmwf-datastores-client/ . The installed 0.6.0 implementation was inspected to distinguish saved-job reads from the blocking `Remote.download()` result-wait loop.
