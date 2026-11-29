# Copernicus support question and submission record

Prepared and submitted 29 November 2026 through the official ECMWF Support Portal, Data Question, service CAMS / C3S. **Request SD-133706 was created successfully and showed status Open.** No provider response is available yet. [View the request in the submitting account](https://jira.ecmwf.int/plugins/servlet/desk/portal/4/SD-133706). The text below records the question and evidence; the submitted form uses plain text with the same technical content and adds the public project-review link. No credential or raw GRIB file was attached.

**Subject:** CERRA-Land snow depth: 0.125 m value steps despite 24-bit GRIB packing

We are a university project comparing days with at least 0.30 m of natural snow at 20 Swiss stations. We retrieved physical snow depth (`sde`, paramId 3066, metres) from `reanalysis-cerra-land` for 1 December 2024–15 April 2025, forecast initialisation 03 UTC plus 3 hours, valid 06 UTC. All 2,720 extracted station-day depths lie on 0.125 m steps, with 18 unique values from 0 to 2.125 m.

The downloaded files' retained headers report 24 bits per value. A local ecCodes audit reads the first field of each monthly file, compares full-array values with point decoding and with our saved station table, and reports zero difference at the selected station points for the February, March and April lines visible in our terminal capture. These three fields use `grid_simple` packing and a nominal binary step of approximately `3.05175781e-05 m`, much finer than the observed 0.125 m value spacing. The full audit JSON and cached files remain in the Codespace; the screenshot records only three of the five monthly lines.

Your user guide documents accidental 12-bit conversion for 1 May 2021–31 July 2025 and replacement data planned for July 2026. Could you confirm whether the currently served 2024/25 snow-depth fields were regenerated from the original higher-precision source, or whether some responses may contain previously quantised values repacked into 24-bit GRIB? Is this 0.125 m spacing expected for these station cells, and how should we identify/access the corrected source version if available?

We are not asserting that the documented issue caused these values. We would appreciate advice before using these fields for a 0.30 m threshold or a multi-decade comparison.

**Reproduction example:** February 2025, days 01–28, variable `snow_depth`, level `surface`, product `forecast`, time `03:00`, leadtime `3`, format `grib`. Raw February response SHA-256 retained in our receipt: `87ab602dc95e591ff6312c09da10c73651dd5f0782889924eaa35ca2f166eedd`. The observed nominal step is the current field's encoding capacity; it is not proof of the precision of the values before encoding.

References: [official CERRA-Land user guide, Known issues](https://confluence.ecmwf.int/spaces/CKB/pages/278548151/CERRA-Land+surface+reanalysis+Data+User+Guide), checked 29 November 2026; `cerra_land_2025_station_review.md`; the handover source/quality audits in `data/processed/`.

## While awaiting clarification

Keep the downloaded files and the completed one-winter comparison. Use the measured 20-winter Swiss result and the model-quality review for the checkpoint; qualify the geographic scope. Additional bulk downloads and validated resort-risk labels remain on hold. A support answer about precision would not, by itself, resolve the substantial station/grid-elevation mismatches.
