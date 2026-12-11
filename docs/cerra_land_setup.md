# CERRA-Land setup and retrieval reference

Updated 11 December 2026. **The original and explicit-V2 winter handovers are complete. No account setup, probe or download is required to use the saved final project.** V2 MAE is 48.85 days versus original 48.05; grid/site representation and historical validity remain unresolved. Read [the result](cerra_v2_winter_review_20261210.md).

## Work offline with the received evidence

```bash
python -m pip install -r requirements.txt
python src/cerra_v2_winter_review.py
python src/build_final_materials.py
```

These read retained tables and receipts, verify hashes and reproduce the comparison. GRIB decoding dependencies and a private CDS account are needed only when deliberately retrieving/rechecking original GRIB caches.

## Optional setup for source recollection

1. Sign into [Copernicus CDS](https://cds.climate.copernicus.eu/) and accept the specific [CERRA-Land dataset licence](https://cds.climate.copernicus.eu/datasets/reanalysis-cerra-land?tab=download) while signed into the same account used by the API.
2. Copy the current Personal Access Token from your CDS profile privately.
3. In your own Codespace, install the optional reader and run the hidden-input setup:

```bash
python -m pip install -r requirements.txt -r requirements-cerra-land.txt
python src/setup_cds.py
```

The token belongs at the script's hidden prompt, not the normal shell prompt. It is saved outside the repository with owner-only permissions. Never put it in chat, notebooks, screenshots or Git. An existing setup is retained; use `python src/setup_cds.py --replace` only when replacing a key, or `--repair` for the documented older quoted-key format.

## Explicit Version 2 and correct time/units

Version 2 must be selected explicitly with `"version": "2"`; old requests default to the original version. Its rerun covers May 2021–July 2025 and cannot supply a V2 early-decade comparison. The saved public form and notice are in `data/config/cerra_land_cds_v2/`; see [the exact request](cerra_v2_update_20261209.md).

Physical snow depth is parameter 3066 in metres. The request uses forecast start 03 UTC plus a 3-hour lead to obtain 06 UTC, matching the measurement indicator. Snow-water equivalent is not snow depth. The saved form has no area selector; full-grid fields are retrieved and station points extracted locally. A 24-bit header alone does not certify source precision or grid elevation.

## Reuse existing jobs and files

These are reference commands, not a new task for Matthias:

```bash
python src/cerra_v2_check.py --cache-status
python src/cerra_v2_check.py --job-status 2025
python src/cerra_v2_check.py --resume-winter 2025
```

`--cache-status` is local-only. `--job-status` reads exact saved ready/failed/pending states without a submission or download. `--resume-winter` makes one pass, preserves completed files and returns if a server job is still pending. It can submit a genuinely missing selection after its safe exact-job search; do not run a second collecting worker in parallel. Use [the recovery guide](cerra_v2_recovery_20261210.md) for saved job references and uncertain submission outcomes.

If all exact V2 GRIB caches already exist, `python src/cerra_v2_check.py --check-winter 2025` evaluates them without submitting a request. The small handover is `data/raw/cerra_land_v2/v2_winter_2025.zip`.

## Interpret failures before changing settings

HTTP 401 indicates rejected credentials; licence-specific 403 needs the named terms accepted in the same account. A generic 403 does not prove a licence issue. HTTP 400/422 may be a request, queue or retrieval problem: use the redacted provider reason and `python src/cerra_land.py --last-error`, without blindly resubmitting. The old rejected December request was traced to a queue limit; it was not proof that those dates were unavailable. Provider processing times are not guaranteed.

The old `src/cerra_land.py` commands retain their original-version behaviour for reproducibility. Use the V2-specific script to test V2. A successful local file check is not model validation, and a completed winter does not validate a twenty-winter resort trend.
