# Copernicus update: Version 2 is available — 9 December 2026

> **Completed V2 follow-up — 10 December 2026:** the full 2720-value winter handover is checked. V2 has finer depths but MAE **48.85 days**, versus original **48.05**; no accuracy improvement in this selected winter. See [the current review](cerra_v2_winter_review_20261210.md) and updated video guide. No further bulk download is needed for the final scope. Earlier pending-winter/setup notes below are historical. The complete daily-data importer/updated course ZIP could not be published after the execution environment failed to restart; the current review and derived station-count summaries are available.


**Timeout/recovery update, 10 December:** use [the V2-specific cache/queue check and resumable transfer](cerra_v2_recovery_20261210.md) before restarting an interrupted winter. Pending job references are now saved privately, and exact existing jobs can be reused. An interruption does not establish the provider's current job state.

Copernicus published a new CERRA-Land Version 2 on **4 December 2026** for **May 2021–July 2025**. This is a rerun of that period, not a new full historical series. The public notice and current form say that **requests without a version still return Version 1**. Rerunning the original project command would therefore not test the new version.

Public announcement: https://forum.ecmwf.int/t/new-version-for-cerra-land-data-for-the-period-may-2021-july-2025/15720

Live dataset notice: https://cds.climate.copernicus.eu/api/catalogue/v1/collections/reanalysis-cerra-land/messages

**Completed follow-up:** Matthias's one-day ZIP has now been received and independently checked. All 19 nonzero sampled values are finer than the original steps; 0/20 threshold classifications change on this day. See [the received-file review](cerra_v2_probe_review_20261209.md). The next proportionate accuracy check is `python src/cerra_v2_check.py --resume-winter 2025` in the same Codespace, rather than repeating the completed probe. The instructions below remain reproducibility/setup guidance.

The announcement describes a rerun following an input-data problem; it does not establish that the snow-depth quantisation we found is corrected. The saved form, constraints and public notice are in `data/config/cerra_land_cds_v2/`, with source URLs and hashes. The original metadata and previous results remain separate.

## One small test in the existing Codespace

Use the Codespace where your private CDS account already works. No new login/token is needed if that configuration is still valid. This executor has no private CDS credentials; the received one-day evidence comes from Matthias's successful account-side retrieval, not a new download here.

```bash
git pull --ff-only https://github.com/lucaricco12/sci-alpi.git main
python src/cerra_v2_check.py --probe
```

Run it **once** and leave that terminal running. It requests **one snow field**, valid **15 February 2025 at 06 UTC**, rather than another five-month download. A local lock blocks a second V2 copy in the same Codespace. Closing/stopping the process does not guarantee a remote CDS job is cancelled; inspect the existing queue before restarting after an interruption. We cannot guarantee how long the provider's queue will take.

The exact request is:

```json
{
  "variable": ["snow_depth"],
  "level_type": ["surface"],
  "product_type": ["forecast"],
  "year": ["2025"],
  "month": ["02"],
  "day": ["15"],
  "time": ["03:00"],
  "leadtime_hour": ["3"],
  "data_format": "grib",
  "version": "2"
}
```

03 UTC plus the three-hour forecast lead means **06 UTC**, matching the station comparison. The current form offers no area selector: one full European grid is downloaded, and 20 station points are extracted locally. Cache identity includes the explicit version, so an old default-version file cannot be mistaken for a V2 result.

## Read and share the result

The terminal reports how many station depths changed, how many are off the previous 12.5 cm steps, and whether any cross the 30 cm threshold. It writes a small, credential-free ZIP:

`data/raw/cerra_land_v2/v2_probe_2025-02-15.zip`

It contains the same-time/same-cell comparison, request, hash and GRIB inspection. To recheck a completed local file without any new API request:

```bash
python src/cerra_v2_check.py --check-probe
```

Some finer values would demonstrate that this sample has finer depths. They would **not** establish accurate station snow, correct terrain elevation or trustworthy twenty-winter changes. If one day's values all stay on the old steps, that is inconclusive; do not claim the whole rerun failed based on one day.

Only after reviewing the probe, an explicit optional command can screen the complete same winter:

```bash
python src/cerra_v2_check.py --resume-winter 2025
```

Each call checks/collects ready files sequentially. If a server job is still pending, it returns with **V2 winter NOT FINISHED** instead of waiting in the queue. Use `--job-status 2025` and call `--resume-winter 2025` later to continue at the same job. The probe prerequisite remains checked. Only when all five files are ready does it write `data/raw/cerra_land_v2/v2_winter_2025.zip`, containing daily station values, station count errors and metadata. Published V1 output is preserved. `--check-winter 2025` evaluates complete exact V2 caches offline; it never submits a job.

V2 supports complete winters ending 2022–2025 within this rerun. It cannot supply a V2 early-decade comparison. Even lower error in winter 2025 would still require suitable early/recent and held-out checks before an all-resort trend/risk model. The final materials therefore retain the measured Swiss conclusions and separate price analysis; no new long download is required to record that defensible scope.
