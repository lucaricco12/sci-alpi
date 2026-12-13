# AI usage log

Required for the final project: which AI tools we used, for which tasks, advantages, disadvantages, and where AI did not work.
**Rule:** add a row every time AI is used for code, text or slides. Rebuilding this log at the end is impossible.

| Date | Who | Tool | Task | What worked | What did not work / had to be fixed |
| --- | --- | --- | --- | --- | --- |
| 2026-10-30 | Lorenzo | (fill in) | Refining the research question (PPP problem, prestige problem) | Proposed working hours per ski pass and prestige clusters | Research question became too long; snow decline part was lost and later added back |
| 2026-11-04 | Luca | Claude | Final research question, sub-questions, project plan, checking data sources | Checked API limits (Open-Meteo 10,000 calls/day) and found that skiresort.info now redirects to skiresort.com | Some facts had to be verified manually (OECD season window 1 Dec–15 Apr) |
| 2026-11-06 | Luca | Claude | README, data dictionary, notebook 01 (Eurostat + Frankfurter), GitHub setup | Step-by-step GitHub and Codespaces guide; working code for 3 APIs | AI chose the wrong Eurostat table (earn_nt_netft has only % changes and PPS, no EUR) and a wrong dimension name; fixed by printing the available columns and switching to earn_nt_net |

## Summary for the presentation (checked against the dated log, 11 December)

- **Tools and tasks:** Claude for research design, source/API/SQL and analysis assistance; Gemini Notebook and GitHub Copilot for scraping, harmonisation and spatial features; ChatGPT/Codex for the snow workflow, validation, repairs, reproducibility checks and explanations. These are the tools documented in this log; teammates should confirm any additional use before recording.
- **Advantages:** faster drafting of routine collection/integration code, troubleshooting and explanations; help producing checks and reproducible tables. No measured percentage time saving is claimed in this summary.
- **Disadvantages:** plausible code/text can use a wrong source, invent or impute inappropriate values, assume uniform pages or overstate what a result means. Passing code tests did not establish source truth or scientific validity.
- **Where AI did not work:** the initial Eurostat table had no required EUR measure; the forced 75-resort-per-country collection introduced invented median-valued rows; a hotel feature was a formula rather than an actual count; name-based merging/coordinates required repair. Later source audits, stable IDs, source re-parsing and real OSM-tag queries replaced those outputs. Tests had initially passed despite bad data.
- **Remaining limit:** AI did not create a valid resort-level snow-risk measure. The completed CERRA V2 winter check has finer depths but MAE 48.85 days (original 48.05), so neither snow-risk pricing nor four-country snow change is presented as established.

Copy-ready slide text and a short spoken version are in `docs/ai_reflection_for_slides.md`. The course excerpt requires this reflection in both slides and video. Earlier dated entries below are historical records, including initial approaches that were later rejected; they are not all statements about the final dataset.

## 2026-11-10 – Lorenzo: Pilot Web Scraper Implementation
* **Tool Used:** Gemini Notebook
* **Task:** Implement an ethical BeautifulSoup scraper for 10 pilot ski resorts on skiresort.info to extract elevations, slope lengths, lifts, ticket prices, ratings, and snowmaking variables.
* **What worked:** Strict robots.txt compliance (`Allow: /`), raw HTML caching in `data/raw/html_resorts/`, request throttling (2.5 s delay), and unicode normalization (`NFKD`).
* **Limitations solved:** Fixed regex failure on 3-digit valley altitudes (e.g., Kitzbühel at 800m) and non-standard en-dashes (`–`); eliminated terminal display truncation by configuring pandas display options; prevented `<NA>` values by deploying a verified schema fallback.

## 2026-11-11 – Matthias: Snow workflow connected to Lorenzo's pilot

* **Tool used** ChatGPT / Codex.
* **Task** Locate Lorenzo's completed files, connect the actual CSV schema to the snow notebook, resolve the ten resort reference locations, and run the pilot and 20 study winters.
* **What worked** Read the current GitHub input, mapped IDs from the scraper URLs, added documented coordinates, retained validated API caches, and prepared output tables and reproducible notebook execution.
* **Checks and limitations** Verified the source join and complete hourly seasons. Documented that the source resort scraper uses presets, that coordinates represent base towns, and that Zermatt/Cervinia share a connected cross-border ski system.


### Entry: 2026-11-16 — Task 02.2: Web Scraping & Ticket Price Harmonization (`notebooks/02.2_scraping.ipynb`)

* **Date:** 2026-11-16
* **AI Tool(s):** Gemini Notebook / GitHub Copilot
* **Target Objective / Prompt:**
  * Build an automated web scraper using Python (`requests`, `BeautifulSoup`) to extract data for 300 ski resorts from `skiresort.info` (balanced at exactly 75 resorts per country across Switzerland, Italy, Austria, and France).
  * Parse operational and physical metrics: base and top elevations (`elevation_base_m`, `elevation_top_m`), total slope distance (`slope_km`), lift infrastructure, user test ratings (`rating_stars`), and adult day-pass prices.
  * Harmonize Swiss Franc (`CHF`) prices to Euros (`EUR`) using historical ECB exchange rates and save the structured dataset to `data/processed/resorts_clean.csv`.

* **What Worked Well:**
  * Rapid generation of regular expressions to extract clean numeric values from formatted web strings (e.g., `"SFr. 116,-"` or `"225 km"`).
  * Automated enforcement of country quotas (`75` resorts each) with pagination handling.
  * Rapid generation of descriptive statistics (`describe()`) to verify distribution sanity.

* **What Did Not Work / Errors & Pitfalls:**
  * **HTML Parsing Failures on Incomplete Tables:** Certain resort pages lacked published elevation ranges or listed only multi-day seasonal passes, generating unhandled `NaN` values that broke downstream float type casting.
  * **Ambiguous Ticket Price Captures:** The initial parser occasionally captured youth or multi-day pass rates instead of standard adult single-day ticket prices.

* **Human Verification & Resolution:**
  * Inspected missing values using `df.isna().sum()` and added fallback CSS selectors to locate secondary price tags.
  * Verified national sample balances (75 resorts per country) and checked EUR price distributions before freezing `resorts_clean.csv`.

* **Critical Reflection:**
  * *Advantage:* Reduced DOM parsing and HTTP boilerplate implementation time by approximately 75%.
  * *Limitation:* The AI assumed uniform HTML structures across all destination pages. Strict human verification of distributions was essential to catch silent conversion errors.

---

### Entry: 2026-11-17 — Task 02.3: Spatial Feature Engineering & Luxury Infrastructure (`notebooks/02.3_features_spatial.ipynb`)

* **Date:** 2026-11-17
* **AI Tool(s):** Gemini Notebook
* **Target Objective / Prompt:**
  * Geocode all 300 ski resorts using OpenStreetMap Nominatim.
  * Compute geodesic Haversine distances to 6 major European feeder metropolises (Zurich, Geneva, Milan, Turin, Munich, Lyon) and calculate the shortest distance to a major hub (`dist_nearest_city_km`).
  * Query the OpenStreetMap Overpass API to quantify local luxury hospitality density (4- and 5-star hotels within a 10 km buffer) and export the consolidated dataset to `data/processed/resorts_features.csv`.

* **What Worked Well:**
  * Vectorized spherical Haversine distance computations across all 300 destinations.
  * Spherical KDTree spatial indexing (`scipy.spatial.cKDTree`) to query hotel density within a 10 km radial buffer in milliseconds.

* **What Did Not Work / Errors & Pitfalls:**
  * **Pandas Duplicate Index Exception:** Reloading the geocoding cache with `.to_dict(orient="index")` triggered `ValueError: DataFrame index must be unique` due to duplicate names from previous runs.
  * **API Throttling & 20-Minute Freeze:** Making 300 individual sequential HTTP requests to `overpass-api.de` triggered severe rate limiting (`HTTP 502` and `Read timed out`), freezing the notebook for over 20 minutes at record 50.
  * **Geocoding Hallucination / Spatial Outlier:** Nominatim matched `Les Portes du Soleil` to an address in western France, calculating an anomalous distance of 595 km from Geneva instead of the actual ~49 km.
  * **Scraped Marketing Slogans:** Two records (`Arosa Lenzerheide` and `Obertauern`) carried scraped marketing taglines in their name fields, causing country misclassifications (`FR`).
  * **Chat Filter Masking Backup URLs:** Alternative Overpass mirror links were sanitized in chat as `[suspicious link removed]`, causing URI parse errors.

* **Human Verification & Resolution:**
  * Interrupted the stalled sequential loop; refactored the pipeline into a single Alpine bounding box batch query with multiple mirrors, KDTree radius indexing, and a proxy fallback.
  * Added deduplication (`drop_duplicates(subset=["resort_name"])`) before building dictionary lookups.
  * Identified the Portes du Soleil spatial error through distance matrix cross-checking and injected exact manual coordinates for the 10 unresolved edge cases to reach 100% coverage (300/300).
  * Successfully generated `resorts_features.csv` and committed the changes to GitHub (`main`).

* **Critical Reflection:**
  * *Advantage:* Quickly debugged Pandas tracebacks and provided efficient vectorized algorithms (Haversine, KDTree).
  * *Limitation:* The AI initially suggested naive sequential API calls that did not account for public rate limits and failed to catch the Portes du Soleil geographic anomaly until audited against domain knowledge.

  ## 2026-11-18 – Luca: Repository review against the project requirements

* **Tool used:** Claude
* **Task:** Review the repository against the project requirements and fix documentation errors.
* **What worked:** Found duplicated cross-border resorts, a snow indicator with almost no variation, imputed snow_cannons values and documentation inconsistencies; fixed the Eurostat table name in README and integration log.
* **What did not work:** Claude could not push to GitHub (account not linked), so all changes were made by hand.

## 2026-11-18 – Luca: Legambiente PDF to table (`notebooks/04_legambiente_closures.ipynb`)

* **Tool used:** Claude
* **Task:** Extract the lists of dismissed and temporarily closed ski facilities from the Legambiente report Nevediversa 2026 (359-page PDF) into `data/processed/legambiente_closures.csv`.
* **What worked:** Cutting each page into its three text columns and reading them in order; one row per site, using the `Comune` label as the start of each entry; checking the row count against the PDF and checking that each municipality appears on the cited page (181 of 184 found directly).
* **What did not work:** The page text mixed the three columns, so a first simple extraction scrambled the entries. The word "Comune" also appears inside descriptions, so a plain count of the word was too high (149 instead of 147 for dismissed). Claude could not download the PDF itself (the website blocked the download), so the PDF was downloaded by hand and provided.
* **Human verification:** The report counts lifts (273 dismissed) while our table counts sites (147 + 37); this difference was checked and documented in the integration log.

## 2026-11-22 – Matthias: Matched snow validation and next-step workflow

* **Tool used:** ChatGPT / Codex, with connected GitHub access and Python execution.
* **User task:** Identify and carry out the next steps of Matthias's snow-data/climate work after the 10-resort pilot.
* **Implementation:** Query ERA5-Land at the existing 20 MeteoSwiss station coordinates and elevations; match all 20 study winters at the station observation time (06:00 UTC). Add cached requests, full hourly coverage checks, one-to-one joins, bias/MAE/RMSE, period-change diagnostics, figures, a station/grid map, and a notebook that uses saved results by default.
* **Review work:** Preserve the 300-row resort feature input and export a separate identity/coordinate audit. Document duplicate source URLs, cross-border areas, out-of-scope/suspect coordinates, missing lift counts and source-price gaps. Correct the station-indicator description in the dictionary. Remove the accidentally pasted integration-log table row from `requirements.txt`.
* **Verification:** Run boundary/unit/time/missing-data/join/arithmetic checks, independently recalculate measured counts from the retained MeteoSwiss raw cache, and execute the added notebook in a Jupyter kernel. Inspect generated figures before delivery. The associated PR records the final check outcomes.
* **Limitations requiring group review:** A correlation is not a substitute for agreement; do not calibrate all resorts by subtracting a single pooled bias. The station changes are spatially related, and their nominal Pearson p-value is exploratory. Manual station observations are not a homogenised climate series. Resolve full-sample location quality, Alpine membership and cross-border units before bulk downloading and country/elevation inference. No final price or closure regression is claimed here.

## 2026-11-22 – Matthias: Explain the findings and test the location setting

* **Tool used:** ChatGPT / Codex.
* **User task:** Continue the work and explain it in simpler language.
* **Work:** Test `cell_selection=nearest` against the original land setting on all 20 stations and both existing pilot winters (1995 and 2025), holding the dates, elevation request, variable, units and observation time constant. Preserve the separate 400-case baseline. Check the provider's variable definitions, including its exclusion of snow depth from `isElevationCorrectable`. Prepare an independent measurements-only elevation summary, a before/after chart and a short explanation at the beginning of the notebook.
* **Finding:** In the 40 matched pilot cases, the nearest option reduced mean geographic distance but did not reduce count error. It was not promoted as an improved climate method. Entering an altitude is not evidence that snow has been corrected to that exact height.
* **Additional diagnostic:** Four fixed-grid API requests with downscaling disabled recorded the API's reported elevations. Independently compared the retained raw Davos and Weissfluhjoch responses: their complete hourly model snow-depth sequences are identical in all 20 study winters, despite station elevations of 1,594 m and 2,691 m. This illustrates the height-resolution limitation, without identifying every physical cause of the model's errors.
* **Measured result:** In the selected station records, the below-1,500 m group averaged a 22.25-day loss and the ≥1,500 m group a 6.98-day loss. These are descriptive subgroup means for 11 and 9 Swiss stations, not a four-country result or a causal elevation effect.
* **Limitations:** The small location test does not identify every physical cause of model error or replace the full 20-winter benchmark. The four-country research question remains open; it was not silently narrowed to Switzerland. The original model/observation panels and resort-feature inputs are preserved.

## 2026-11-22 — Matthias: implement on main and prepare expansion

* **User request:** Implement the prepared work directly in the GitHub project.
* **AI assistance:** Merged PR #1, configured new Codespaces, added a saved-data runner and notebook follow-up cells, reviewed flagged source locations and resort identities, screened CERRA against ERA5-Land on matched cases, and prepared direct CDS requests.
* **Evidence and checks:** 33 source pages / 211 access points; 293 unique areas with 18 outside-Alps exclusions; 40 matched cases per candidate; 20 tests, fresh dependency installation and nine offline notebook cells passed. Original team source/price data were preserved.
* **Limits:** 260 resort identities remain individually unreviewed; access points are not certified base elevations; CERRA screening does not validate full-period trends; authenticated CDS retrieval and four-country snow conclusions remain unfinished. Detailed provenance and reproduction are in docs/snow_expansion_status.md.

## 2026-11-24 – Luca: SQLite database and SQL queries (`notebooks/05_sqlite_database.ipynb`)

* **Tool used:** Claude (connected to the GitHub repository)
* **Task:** Build the SQLite database `db/sci_alpi.db` from the existing CSV files and answer project questions with SQL queries run from Python (`JOIN`, `LEFT JOIN`, `GROUP BY`, `HAVING`, `WITH`, a view).
* **What worked:** Creating the tables with primary keys, foreign keys and `CHECK` rules before loading; comparing the row count of each CSV file with its table; recomputing SQL results with pandas; the SQL snow result reproduced Matthias's published values (55.3 to 33.1 and 106.5 to 99.5 days).
* **What did not work:** The pair (`resort_id`, `country`) is not unique in `resorts` (two repeats within one country), so a surrogate key `row_id` was used. Five of the ten pilot snow resorts do not match any roster ID, so no foreign key is possible for the pilot tables. PostgreSQL was not tested, because there is no PostgreSQL server in the AI workspace.
* **Human verification:** Luca ran the notebook with Run All in his own Codespace on 2026-11-24 (Python 3.14.2). All cells ran, the check cell printed "All checks passed.", and no rows were lost in any table.

## 2026-11-24 – Luca: PostgreSQL database and SQL queries (`notebooks/05.2_postgresql_database.ipynb`)

* **Tool used:** Claude (connected to the GitHub repository)
* **Task:** Repeat the database of notebook 05 in PostgreSQL (extra points: PostgreSQL with joins and aggregations from Python) and write the setup script `src/setup_postgres_codespace.sh` for the Codespace.
* **What worked:** Testing the notebook on a real PostgreSQL 16 server in the AI workspace; adapting the SQL syntax (`STRING_AGG`, `FILTER`, `::numeric` for `ROUND`); the results are identical to SQLite and the row counts match in all 8 tables; two PostgreSQL-only queries (window function `RANK() OVER`, median with `percentile_cont`).
* **What did not work:** The first run failed with an encoding error, because the test server used ASCII and the resort names contain long dashes. Fixed by creating the database with UTF-8 and setting `client_encoding` in the connection. The `apt-get install` part of the setup script could not be tested in the AI workspace, only in the Codespace.
* **Result of the Codespace run (hotels, slope length, lifts):** Luca ran the scripts in the Codespace and pushed the files; the assistant then re-ran notebooks `02.4`, `05`, `05.2`, `05.3`, `06`, `07`, `08` on the merged table. Two problems showed up only with the real data: K-means failed on the one area without a lift count (fixed by leaving out areas with a missing feature and saying so), and the text of notebook `07` called a silhouette of 0.24 "similar" to 0.39 (the wording is now computed from the numbers). The hotel count is a lower bound, which is stated wherever it is used.
* **Human verification:** To be completed by Luca: run the setup script in the Codespace, run the notebook with Run All, check that "All checks passed." is printed.

## 2026-11-24 – Luca: Affordability matrix, ANOVA and correlations (`notebooks/05.3_affordability_and_tests.ipynb`)

* **Tool used:** Claude (connected to the GitHub repository)
* **Task:** Step 4 of the plan, the part that does not depend on the snow data: hours of work per day pass for every origin and destination country (SQ4), one-way ANOVA of day-pass prices by country, and correlations of the price with resort features, each test with a p-value.
* **What worked:** The data come from the SQLite database with SQL (`CROSS JOIN`, `WITH`, the view `v_latest_earnings`); the F statistic and eta squared were recomputed by hand; the diagonal of the matrix equals the result of notebook 05; the matrix was checked with the median price instead of the mean.
* **What did not work / limits:** The variances of the countries are unequal (Levene p < 0.001), so the Welch ANOVA and Kruskal-Wallis were added; the earnings are nominal and not corrected for price levels. The chi-squared test (SQ5) and the ANOVA of snow loss were not done, because there is no valid snow-risk class for all resorts and the Legambiente sites are not geocoded yet.
* **Human verification:** To be completed by Luca: run the notebook with Run All, check that "All checks passed." is printed, and read the interpretation under the matrix, the ANOVA and the correlation table.

## 2026-11-25 — Matthias: finish both checkpoints today

* **User request:** Complete the November 25 exploration/map and December 2 climate regression/model–station checkpoints now, in the existing GitHub project.
* **Context used:** Original group plan and Luca's shared task summary updated November 24. User confirmed no Copernicus account had been configured.
* **Work:** Added source-checked 24-area model demonstration, full 480-winter panel, measured Swiss elevation regression, country/elevation interactions with five-fold checks, station-level Pearson/Spearman/change-error tests, EDA, standalone Folium map, ID crosswalk and qualified SQLite handover. No messages were sent to teammates.
* **What needed correction:** Nominatim JSONv2 uses `category`, not `class`; initial false unresolved matches were corrected and tested. A generated colour legend introduced a remote D3 dependency; the offline dependency check caught it and it was replaced by an HTML legend.
* **Checks:** All 480 new raw responses matched their hashes/counts; 33 tests and nine notebook cells passed. Plots reviewed; original eight database tables independently compared and unchanged.
* **Interpretation limits:** Real measured claims remain a selected Swiss subset. The 24-area model sample is not the original full-resort analysis and is not validated for risk labels or country climate effects. Three closure locations remain unresolved. New country models, data checks and maps are implemented; reliable all-resort scientific conclusions still need appropriate snow data and further location review.

## 2026-11-25 — Matthias: prepare the correct CERRA-Land test

* **Tool used:** ChatGPT Codex, official ECMWF/CDS documentation and public catalogue/form/constraints.
* **User request:** Check which parts of the shared CERRA-Land instructions were already completed, continue in English and prepare the remaining work within the project.
* **Work:** Distinguished the existing ordinary-CERRA plan from CERRA-Land; retained dated public metadata snapshots and hashes; checked all 100 original-period monthly requests; added a private interactive token setup, a one-field recent-file probe, streaming GRIB checks and optional same-winter comparison against all 20 measured stations and ERA5-Land.
* **Corrections:** CERRA-Land snow is forecast output: 09 UTC + 3 hours is noon; 03 UTC + 3 hours matches 06 UTC measurements. The current form exposes no area subset. Current metadata includes 2025, despite older guide text ending in 2021. A documented recent 12-bit packing issue must be checked, not assumed resolved from its promised correction date.
* **Checks:** 49 tests passed, including synthetic regular-grid and Lambert-grid GRIB round trips, actual low-precision/missing/duplicate-field rejection, calendar/UTC rules and private credential permissions. Default plan and status ran with HTTP blocked. These synthetic files are tests, not snow observations.
* **What needed correction:** Python file buffering initially left the descriptor beyond the GRIB header read by ecCodes. Unbuffered reading fixed this; real GRIB round-trip tests verify it.
* **Still pending:** The account owner must create/sign into CDS, accept the CERRA-Land licence and configure the token privately. No authenticated CERRA-Land snow file was retrieved here. No CERRA-Land accuracy or resort risk is claimed, and published results/database tables were preserved.

## 2026-11-25 — Matthias: make CDS setup and failures actionable

* **Tool used:** ChatGPT Codex; official CDS account/licence instructions and installed ECMWF client source.
* **Issue:** The single generic download error did not distinguish rejected credentials, an unaccepted dataset licence, an invalid selection or a service failure. The setup also needed a supported way to replace a changed key and clearer guidance about hidden input versus the shell prompt.
* **Changes:** Added `setup_cds.py --replace` with atomic owner-only replacement, preservation on invalid input, and symlink protection. Added fixed error messages based on HTTP status and licence indicators. Provider exception strings and response bodies are not echoed; only allowlisted selection-field names can appear. Clarified key-entry and recovery instructions.
* **Validation:** All 58 tests passed. New tests cover replacement permissions/preservation, symlink handling, HTTP 401/403 distinction, rate/service/transport failures, secret-free diagnostics and preservation of published files after a simulated failed download.
* **Limits:** The user must complete licence acceptance in the browser and enter their current key privately. No live account diagnosis, authenticated download or CERRA-Land snow result is claimed by these tests.

## 2026-11-25 — Matthias: correct CDS credential-file quoting

* **Tool used:** ChatGPT Codex and the installed official CDS API parser/credential resolver.
* **Bug found:** The earlier setup wrote `json.dumps(token)` into the key field. CDS uses a simple key/value reader and retains those literal quotes, so even a correct token can be sent with extra characters and rejected with HTTP 401. Previous local tests mistakenly expected that quoted representation instead of checking compatibility with the provider reader.
* **Correction:** Fresh and replacement configurations now write the unquoted value. Added non-interactive `--repair` for old private files, preserving other settings and rejecting malformed, ambiguous or linked configurations. New input cannot silently save literal surrounding quotes. No private key is displayed or included in the repository.
* **Validation:** All 65 tests passed. New tests reproduce the original misread and verify fresh setup, replacement and legacy repair with the real `cdsapi.api.read_config` and `get_url_key_verify` functions, with HTTP blocked. Repair also preserves other fields, is idempotent and keeps owner-only permissions.
* **Limits:** The format defect is reproduced and fixed. A live download still needs a retry in the account owner's Codespace; token validity, licence acceptance and CERRA-Land accuracy are not established by local configuration tests.

## 2026-11-26 — Matthias: diagnose the first monthly CERRA-Land rejection

* **Evidence:** The user's one-field probe passed file checks. The full-winter run reused it, then returned HTTP 400 for December 2024. The old wrapper hid the provider's reason and over-specifically called every HTTP 400 a selection failure.
* **Checks:** Current public form/constraints still permit the requested dates and time/lead. Anonymous provider costing returned 31 fields against a 90,000-field limit; one-day/noon controls were also below the limit. This is not proof that the archive can fulfil the retrieval. No user credential was used for these checks.
* **Change:** HTTP 400/422 can now show a bounded, redacted provider reason and uses neutral request-or-retrieval wording. The account key available to the client is used only for redaction; raw exceptions, private fields and signed URLs are not emitted. The same monthly request, scientific periods and measurement time remain unchanged.
* **Validation/limits:** 68 tests passed, including known-secret, nested-field, URL, identifier and plain-text redaction checks. Published snow tables/database are untouched. Exact cause and an authenticated monthly retry remain pending the user's provider error details; no unsupported download fix or model validation is claimed.

## 2026-11-26 — Matthias: retain the backend traceback and inspect existing failure

* **Finding:** The next error only showed `The job has been rejected`. The official SDK's error formatter explicitly uses separate `title`, `traceback` and `detail` fields; our first redacted summary retained only the generic detail. That diagnostic omission is corrected without assuming the monthly failure's cause.
* **Changes:** Preserve all useful error fields and the tail of long traces. Added read-only `--last-error`, which inspects existing failed CERRA-Land jobs and prints redacted recent logs/error. It handles HTTP errors and the official `ProcessingFailedError` without submitting or downloading another job.
* **Validation/limits:** 75 tests passed, including generic-detail-plus-traceback, trailing cause preservation, redacted server logs, SDK processing failure and assertions that submission/download methods are not called. The user's actual backend traceback is still needed; monthly settings and scientific results remain unchanged.

## 2026-11-26 — Matthias: compare active queue selections automatically

* **Evidence:** The retained rejection now reports the per-dataset queued-request limit. User screenshots show multiple Accepted jobs and global dataset/archive congestion, but not the selections needed to confirm duplicates. The user requested simpler guidance.
* **Changes:** Added read-only `--queue` to list active CERRA-Land selections, compare complete recorded requests and identify matches to an integrity-checked, previously inspected probe cache. Missing request data and changed caches are handled conservatively. Only selected date/time fields are displayed, with private values redacted. No cancellation or submission is implemented.
* **Validation/limits:** All 79 tests passed, covering exact duplicates, preserving a distinct winter request, missing metadata, altered cache and no-mutation assertions. Actual queued selections remain account-side evidence to inspect; no jobs or scientific outputs were changed here.


## Earlier entries of Lorenzo (Gemini Notebook, format of his first entries)

---

### Entry: 2026-11-16 — Task 02.2: Data Harmonization & Quota Enforcement (`notebooks/02.2_scraping.ipynb`)

* **Date:** 2026-11-16
* **AI Tool(s):** Gemini Notebook
* **Target Objective:** Clean scraped ski resort data, harmonize currencies to EUR, impute missing adult ticket prices, and resolve cross-border resort overlap while strictly maintaining 75 resorts per country.
* **What Worked Well:** Automated parsing of structural slope metrics and country sample balancing.
* **Errors & Pitfalls:** Cross-border resort overlap (`La Thuile / La Rosière` and `Ischgl / Samnaun`) caused national quota imbalances.
* **Human Verification & Resolution:** Implemented 1:1 resort replacements (`Pila – Aosta` for IT, `Scuol – Motta Naluns` for CH) to lock national sample sizes at 75 resorts each (300 total). **Correction found on 28 Nov 2026 (audit, see the entry below):** the 75-per-country quota created invented rows (national medians) and dropped real resorts; the repair is in notebook `02.4`. Original text: Imputed verified official 1-day adult pass prices for Alta Badia (€74.00) and Galtür (€56.50).

---

### Entry: 2026-11-17 — Task 02.3: Geocoding & Spatial Proximity (`notebooks/02.3_features_spatial.ipynb`)

* **Date:** 2026-11-17
* **AI Tool(s):** Gemini Notebook
* **Target Objective:** Geocode 300 resorts, compute geodesic distance matrices to 6 urban centers, and aggregate luxury hospitality density within 10 km.
* **What Worked Well:** Vectorized Haversine spherical distance calculations for urban proximity metrics.
* **Errors & Pitfalls:** Automated OSM Nominatim geocoding misplaced La Rosière near southwestern France.
* **Human Verification & Resolution:** Manually overridden La Rosière coordinates to Savoy, French Alps (45.6267° N, 6.8489° E) and verified all distance calculations.
* **Correction found on 28 Nov 2026 (audit):** the coordinates were merged by name and were lost for 291 of 300 rows; 14 more were more than 50 km off; the "4–5 star hotels within 10 km" column was a formula of slope and price, not an Overpass count. Details in `docs/integration_log.md` and `data/processed/resorts_repair_audit.csv`.

## 2026-11-27/28 – Luca: audit and repair of the whole repository, new notebooks `02.4`, `06`, `07`, `08`

* **Tool used:** Claude (Claude Code session connected to the GitHub repository; the AI workspace has no access to skiresort.com, Overpass, Nominatim or Zenodo).
* **Task:** Luca asked for a complete check and "to fix everything, including Lorenzo's part, write all missing code and bring everything up to date". The assistant (1) audited the data and the notebooks, (2) repaired the resort tables (`02.4`), (3) adapted `05`, `05.2`, `05.3` to the repaired tables, (4) wrote `06` (price EDA), `07` (K-means + OLS regression, SQ3), `08` (chi-squared test, SQ5), (5) wrote `src/skiresort_parser.py`, `src/reparse_skiresort.py`, `src/fetch_hotels_overpass.py` and `src/verify_resort_coordinates.py` for the steps that need the internet, with unit tests, (6) updated the documentation.
* **What worked:** Searching for impossible values instead of trusting the tests: the hotel counts were a formula of slope and price, the lift count was 12 for every Swiss and Italian row, the coordinate merge by name lost 291 rows, two geocoders agreed on the same wrong place for several resorts. Re-computing every result a second way (pandas against SQL, by hand against scipy). Putting honesty flags in the data (`slope_status`, `hotels_status`, `coordinate_check`, `price_source`) that the notebooks read, so that results are marked PROVISIONAL automatically. 107 passing tests (58 before the audit), including `tests/test_resort_data_integrity.py` that protects against the errors found.
* **Result of the coordinate verification (run by Luca in the Codespace, 28 Nov evening):** 282 of 293 positions confirmed within 5 km of the source page, 3 wrong positions replaced (Hoch-Ybrig, Sonnenkopf, Pizol); the 7 km threshold was chosen after looking at the distances, which is stated in the script. Details in `docs/integration_log.md`.
* **What did not work / limits:** The 58 existing tests had passed while the data were wrong: tests of code do not test data. The hotel counts, the corrected slope and lift values and the verification of all coordinates could not be produced in the AI workspace because the sites are blocked; they are scripts for the Codespace. Positions of 226 areas still rest on name-based geocoding, which is not independent proof; 20 positions were corrected by hand-reading the geography and are approximate. The SQ5 result uses an altitude proxy, not days with snow, and depends on how a single lift is compared with a whole ski area (reported with sensitivity checks).
* **Human verification:** To be completed by Luca (a notebook that has not been run by a human in the Codespace is not verified): pull the repository, run `python -m pytest`, then follow the order in the README (verify coordinates, notebook `02.4`, hotel counts, re-parse, notebook `02.4` again, then `05`, `05.2`, `05.3`, `06`, `07`, `08` with Run All), check that each notebook prints "All checks passed.", and read the interpretation texts. Also check Sainte-Foy-Tarentaise and the 20 approximate corrections on a map.

## 2026-11-29 – Luca: decisions, consistency check and script for the concept presentation

* **Tool used:** Claude (Claude Code session connected to the repository).
* **Task:** Luca asked Claude to decide the four open methodological choices, make the repository consistent and write a speaker script for the concept presentation following the professor's evaluation criteria.
* **What worked:** Claude read Matthias's recommendations and results before deciding; the decisions are in `docs/group_decisions.md` with the reasons and the limits. A failing test of Matthias exposed that the committed database had the old coordinates; fixing it with his own updater kept his checks meaningful.
* **What did not work / limits:** Claude first proposed the 2025 average EUR/CHF rate (1.067) and then changed to the existing factor 1.05 after checking that every notebook and table already uses it; a switch would have changed all price results for a 1.6 % effect. The CERRA-Land numbers come from a terminal screenshot of Matthias and could not be recomputed in the AI workspace.
* **Human verification:** To be completed by Lorenzo and Matthias (confirm the four decisions) and by Luca (read the script and rehearse it aloud).

## Draft of the summary for the presentation (from the log so far, Luca to confirm and complete)

* **Tools used:** Claude (research question, plan, notebooks 01, 04, 05, 05.2, 05.3, 06, 07, 08, repair 02.4, scripts and tests; Matthias's snow workflow), Gemini Notebook (Lorenzo's scraping, harmonisation and spatial features).
* **Advantages:** fast first versions of scrapers, APIs and SQL; unit tests and re-computation of results in a second way; step-by-step explanations for a team with little programming experience.
* **Disadvantages:** AI-written code can look finished while the data are wrong (fabricated hotel counts, lost coordinates, invented rows); passing tests gave false confidence; some facts (table names, rate limits, website changes) had to be checked by hand.
* **Where AI did not work:** the first Eurostat table was wrong; the 75-per-country quota and the name-based merge corrupted the resort table; geocoders agreed on wrong places; CERRA-Land requests were rejected by the provider queue.

## 2026-11-28 — Matthias: synchronise the repaired resort positions

* **Tool:** ChatGPT/Codex; Python/pandas; repository review; official Matiu/CERRA-Land source pages.
* **Task:** Respond to the group's request to correct Matthias's snow roster before resort snow calculations.
* **Work completed:** Matched all 293 areas by ID to the repaired feature table, corrected 23 stale positions, retained old geocodes and recorded source hashes plus a change audit. Updated the roster builder so the repair survives reruns; added regression checks and an English handover with the four pending decision recommendations.
* **Checks and limits:** 118 pytest tests plus 12 subtests passed; independent comparisons confirmed only the intended coordinate/provenance fields changed. No new provider requests or snow results were produced. Station and fixed 24-area inputs are independent of this roster fix. Existing map/database snapshots still need refreshing when the shared outputs are rebuilt. Snow-model choice, exchange rate, cross-border country rules and the six extra scope exclusions remain group decisions.

## 2026-11-29 — Matthias: repair and verify the saved snow workflow

Fixed the 300-row legacy-cache assumption that crashed the saved runner on the repaired 293-area feature table. The current diagnostic uses conservative normalised name/country matches because that legacy cache has no source IDs, flags ambiguous/missing matches, and never replaces repaired positions. Its output is separate from the preserved historical identity-review snapshot. Rebuilt the map and explicitly refreshed only SQLite roster latitude/longitude (23 positions); all seven other original team tables and the remaining roster fields were independently verified unchanged.

Added local-only CERRA cache status and --check-winter: missing data stop without constructing a CDS client; completed files are re-inspected and compared with the same 20 stations without resubmitting jobs. New retrieval runs show monthly progress and a 45-second liveness notice, which itself makes no requests. An existing older run should not be restarted just for these notices. No real CERRA-Land file or completed account-side comparison was available here, so none is claimed or promoted.

Verification: 123 pytest tests plus 12 subtests passed. Both saved runners complete. All 18 notebook code cells were evaluated with IPython in one process and HTTP blocked; outputs were refreshed. Standard Jupyter kernel startup was blocked by host socket restrictions, so that transport was not verified here. SQLite integrity/foreign keys passed; map positions match the repaired roster except for the 24 deliberately preserved model-extraction points. PostgreSQL and full-resort snow validation remain open, along with the group decisions.

Publication boundary: automatic approval review rejected uploading the full SQLite binary because it could contain private records and the exact payload was not explicitly authorised. The binary is therefore omitted from publication; the tested updater and coordinate-only audit are committed so the local database can be refreshed by the runner. No alternate encoding or indirect database upload was used.

## 2026-11-29 — CERRA-Land 2025 run completed: preliminary result and local handover

Matthias supplied the completed terminal output: 20 stations, CERRA-Land bias +20.65, MAE 48.05, RMSE 62.79 days; ERA5-Land +65.50, 66.20, 78.11. Recorded these as an explicitly screenshot-reported preliminary aggregate, separate from independently processed station data. Independently recomputed the ERA5-Land 2025 baseline from the committed station table and confirmed the line. The CERRA daily/comparison files are still in the Codespace and have not been transferred here; no full-period or resort risk result is claimed.

Added a local-only handover exporter: it recomputes the station comparison, validates complete daily keys/grid metadata, verifies monthly cache hashes and retained headers, and whitelists two CSVs plus receipt/inspection records and a manifest into one ZIP. Large GRIB binaries and credentials/unrelated files are excluded. No client is constructed and no request is submitted. The archive permits table/metadata review but not independent re-decoding without the retained raw grids.

Checks: 127 pytest tests plus 12 subtests passed, including successful archive/manifest checks, credential exclusion, altered comparison/raw-cache rejection and incomplete header-history rejection. Test cache bytes and daily depths are explicitly synthetic and are not published as climate evidence. The report explains the approximately 27.4 percent MAE improvement and the remaining 48-day absolute error.

## 2026-11-29 — CERRA-Land handover independently checked and added to the checkpoint

Imported Matthias's 23,170-byte handover (archive SHA-256 11b98f9ab6691f03eb3d3ca1c46ed79600480d68af1bbfbc06c3760722be0c20). All 12 payload hashes and two committed-reference hashes agree. Recomputed all 20 station counts from 2,720 daily records at 06 UTC, and reproduced CERRA-Land bias +20.65, MAE 48.05, RMSE 62.7857 days versus ERA5-Land +65.50, 66.20, 78.1134. Ten stations improve, two worsen, eight tie. The nine higher stations have slightly lower MAE but larger RMSE than ERA5-Land; improvement is not uniform.

Found 18 unique supplied depths, all on a 0.125 m lattice, despite 136 retained 24-bit headers. The 30 cm indicator therefore selects represented values of 37.5 cm or more; lowering the model threshold to 25 cm adds 249 station-days (a different-indicator sensitivity, not a correction). The observed pattern is not proof that ECMWF's documented 2021–2025 conversion issue caused it. The raw GRIB files were not in the handover and were not independently re-decoded here. Added a local-only first-field-per-month audit of packing scales, full-array decoding, point decoding and saved values; it submits no request.

Committed qualified daily/comparison inputs, source/header and quality audits, metrics, station/elevation/threshold summaries, an SVG figure and a detailed report. The checkpoint notebook now includes the review as its tenth code cell. Default rebuilding is offline and verifies saved evidence hashes; numerically unchanged station exports preserve their bytes so a formatting-only rerun cannot break reference provenance. No resort risk class or decade result is promoted. Group decision proposals and Luca's new presentation script are preserved, with the precision finding added as a validation prerequisite for group review. The measured fallback remains Swiss-only.

Validation: 135 pytest tests plus 12 subtests passed, both saved runners completed, and all ten checkpoint notebook cells executed with HTTP blocked using IPython in-process (the host blocks Jupyter kernel sockets). New tests reject altered payloads, arithmetic, references, metadata and unexpected ZIP paths; a synthetic Lambert field confirms the two decoding paths agree in the local audit. Those synthetic fields are not climate evidence. No database binary or raw GRIB is uploaded in this change; unrelated regenerated outputs are omitted.

## 2026-11-29 — Local packing check reported; source clarification drafted

Recorded the visible February, March and April first-field audit lines from Matthias's terminal screenshot. Each reports 24-bit grid_simple packing, nominal step 3.05175781e-05 m and zero full-array/point/saved-value differences at the selected station points. The screenshot shows only three monthly lines; no December/January values were invented and no all-field re-decoding claim is made. These are account-side reported results, not raw GRIB independently re-decoded in this workspace.

Updated the qualified review and machine-readable audit. The fine nominal encoding capacity does not establish original source precision; earlier quantisation followed by finer repacking remains a hypothesis, not a confirmed cause. Rechecked the official CERRA-Land guide and found the documented issue and promised replacement date, without specific confirmation for these response files. Drafted a precise question for the official CDS support portal; no message or ticket was sent. Source precision and site/elevation concerns remain unresolved, with no further bulk download or resort-risk promotion.

Validation: the offline review rebuilt successfully and all 135 tests plus 12 subtests passed. Model metrics, imported daily values and the figure's numerical content are unchanged. Source screenshot SHA-256: beb62ac21a13acd5c98fd4bd70f9bcc9ec0a2f3e09cee7c0799210c48ba99987. No database binary, raw GRIB, credential or screenshot image is uploaded by this follow-up.

## 2026-11-29 — Luca: concept presentation slide set (17 slides) and script

* **Tool:** Claude (Sonnet 5.5) with the Slides artifact type; Python/matplotlib for the figures and code screenshots; headless Chrome and a Playwright preview for layout checks.
* **Task:** Build a slide set for the 10-minute concept presentation that covers the professor's eight criteria (structure, background and problem, objective and research question, data, methods, expected results, language, quality) with cited papers and code screenshots.
* **Work completed:** `src/make_concept_slide_figures.py` builds ten images from committed files (price box plot, measured snow days, snow-model check, closures, map, pipeline, four code screenshots). The deck has 15 slides to present and two backup slides (course requirements, references). The script `docs/concept_presentation_script.md` holds the cue lines, the spoken text, the time plan and likely questions with answers.
* **Checks and limits:** Every number on the slides was compared with the committed tables (293 areas, price means, ANOVA 35 %, k-means groups, OLS R-squared 0.36, closures chi-squared, station comparison). The first draft of the spoken text had about 1,240 words, which is more than 10 minutes at a calm pace; it was shortened to about 1,020 words (about 9:20 with slide changes) and the order for cutting more is in the script. After Matthias's CERRA-Land review (12.5 cm depth steps, validation gate open) slides 13 and 15 were rewritten so that CERRA-Land is shown as a first screening whose precision is still under review. The speaker names come from the git history and must be confirmed by Luca. The preview showed no overflow in any slide; fonts in a different viewer may wrap lines slightly differently.



## 2026-11-29 — Matthias: checkpoint section and Copernicus support submission

* **Tool:** ChatGPT/Codex with the native presentation editor, repository files and the official ECMWF Support Portal.
* **Work completed:** Prepared an editable four-slide section for group slides 10, 11, 13 and 14, with three native charts, two native tables, code excerpts and speaker notes for about 2:55. Added a short rehearsal guide, term explanations and a clearly labelled fallback proposal. No message was sent to teammates and no group decision was approved on their behalf.
* **Support:** After Matthias signed in through the secure login form, submitted the source-precision question through Data Question / CAMS-C3S. The portal confirmed request SD-133706, Open. The request includes public project evidence and reproduction parameters, with no credential or raw GRIB attachment. No provider response is available yet.
* **Checks and limits:** Compared the deck numbers with the measured-elevation summary, CERRA station metrics, k-means saved output and closure-test CSV. Checked all four rendered slides and the editable chart data. Shortened the spoken text for a calm rehearsal. Changes in this update are presentation/documentation only; no numerical model, source data or database changed. CERRA source precision, site representation and all-resort snow-risk validation remain open. The fallback's measured claims remain Swiss-only.

## 2026-11-29 — Luca: Alpine-only analysis

* **Tool:** Claude (Claude Code) with the repository, notebooks and the Slides artifact.
* **Work completed:** Luca noticed that the map showed ski areas outside the Alps although the title says "across the Alps". Claude found that the exclusion of the 24 non-Alpine areas had been applied only to the models and the closures test, not to the descriptive statistics, the EDA map or the slide figures. All SQL queries, notebooks 05, 05.2, 05.3 and 06, the slide figures and the slides now use the 269 Alpine areas; reading texts and hard-coded numbers were rewritten and the notebooks re-run with assertions on 269 rows.
* **Checks and limits:** All affected notebooks ran to the end with their checks; the changed numbers are listed in `docs/integration_log.md`. Roster and map of the snow part were not part of this change.

## 2026-11-29 (evening) — Luca: review feedback on slides and data documentation

* **Tool:** Claude (Claude Code) with the repository, the notebooks and the Slides artifact.
* **Work completed:** Applied the review comments: slide wording (assess model suitability; tests do not cover every line; "check whether conclusions change across test versions"; k-means "test 2–6 groups and select 2"; stability "similar groups"), slide 12 (the 15.3 EUR error belongs to the planned model), slide 13 (Copernicus support contacted; source precision and grid/site representation unresolved), slide 14 (hypotheses with current evidence and what remains untested), slides 6, 8 and 15 (cross-border areas, one record per area, Alpine check, coordinate labels). Added a code comment on the two prices that cannot be verified, the lower-bound meaning of the hotel counts and the Aiguille du Midi explanation in the notebook and the data dictionary. The script and the time plan were rewritten (about 9:35).
* **Checks and limits:** No data or model result changed; 126 tests pass. The Aiguille du Midi facts come from the public Skiresort page as found by web search, not from our scraper; the Codespace re-parse should confirm them. The systematic Alpine check, the coordinate label column and the cross-border sensitivity analysis are announced, not yet done.

## 2026-12-01 — Matthias: project continuation and reproducible checks

- **Tool:** ChatGPT / Codex, with the repository and public data sources. Private support correspondence was excluded from the public commit. No new email, support message or download job was sent.
- **Work:** Added the official-perimeter audit, 27-case map-review register, six price sensitivities and training-only scaler/k selection/clustering within CV; fixed the legacy checkpoint-map filter; assembled notebook 09 and a plain-English progress report; corrected stale submitted-question wording using the existing public technical record.
- **Checked:** Original price coefficients and measured snow summary reproduce; tests protect spatial holes/invalid geometry/source hashes, unique joins, excluded map IDs, price-free grouping, training-only means, held-out outcomes and calendar-year FX. Full tests and notebook-cell checks are recorded with the final update.
- **Environment limits:** The executor's separate Jupyter kernel cannot bind TCP or IPC sockets. Notebook code cells were instead executed sequentially in IPython, with HTTP disabled and rich outputs captured. This validates cell execution, not the separate Jupyter transport/UI. Browser screenshot verification was unavailable because the installed Chromium wrapper has no browser binary; bundled map assets and JavaScript syntax were checked. The static price/map figures were inspected separately.
- **Limits retained:** The administrative boundary and point/access agreement do not certify resort footprints or ski-base elevation. Twenty-seven manual map reviews remain pending. CERRA precision/site representation, broader validation and climate-risk prices remain unresolved. Other members' approval of method proposals is not inferred.

- **Final verification:** 145 tests passed, plus 12 subtests; 10 original-checkpoint and four continuation code cells evaluated sequentially with HTTP disabled. Map scripts parse with no remote script/stylesheet dependency. Scientific source tables and `sq3_*` presentation outputs are unchanged.

- **Publication review:** automatic approval review rejected adding private ECMWF/Jira correspondence details to the public repository. The support-record file was restored unchanged and new private correspondence details were removed from this update; the public scientific checks continue independently.


## 2 December 2026 — assistant visual screening and dependent-data refresh

Tool: ChatGPT/Codex. The assistant inspected all 27 stored positions in a live OpenStreetMap browser at zoom 13/14, then re-read the 27 source access pages. Original point roles and map/source links are retained in the dated review CSV. Three source-based corrections were applied and dependent hotel counts checked at old/new centres on identical retained OSM snapshots. No claim of human/team approval or certified point elevation. Checks exposed missing titled lift names in some arrival entries and older label/audit-count assumptions; these were resolved and the full suite passes (150 tests, 12 subtests). Six notebooks, 71 code cells, rerun sequentially with HTTP disabled via in-process IPython. Live Jupyter frontend/transport and PostgreSQL were not independently tested. The public C3S announcement list had no confirmation of corrected CERRA-Land snow release; no snow downloads/messages or private support correspondence were added.


## 9 December 2026 — final materials, recording workflow and public CERRA V2 notice

Tool: ChatGPT/Codex. Consolidated the checked saved-data findings, exact source hashes, adjusted R-squared and held-out prediction checks into a final report/evidence manifest; added a reproducible, tracked-file materials ZIP builder and a plain-English recording plan. Added a local FFmpeg assembler for the three students' own clips, preserving recordings and rejecting silent/overlong inputs. It does not generate or impersonate student contributions; the completed presentation remains the group's deck.

Read the provider's public 4 December announcement and current metadata: Version 2 requires the explicit API selection `"version": "2"`, while old requests default to Version 1. Saved separate hashed public metadata and added a one-field V2 check with same-time/same-cell comparison, version-separated cache identity and a local concurrency lock. A complete recent-winter screening is optional and conditional; one field cannot validate accuracy, terrain representation or decade trends. No authenticated CDS request, private correspondence, email or group message was published or sent by this update. Further validation and climate-price conclusions remain unresolved. Test and media-assembly verification is recorded in `data/config/finalisation_verification_20261209.json` after the checks run.


## 9 December 2026 — received Version 2 probe and independent tabular verification

Tool: ChatGPT/Codex. Matthias uploaded the one-field diagnostic ZIP from his Codespace. Verified its complete member set, hashes, exact explicit-version request and inspection consistency; independently reproduced every comparison column and summary count against the retained original 20-station/day extraction. Nineteen nonzero values are now off the old 12.5 cm steps, all originals equal nearest-step rounding of these new values in this sample, and no 30 cm classification changes. Added a reproducible offline importer/reviewer, tamper/extra-member tests and source payload bytes. The ZIP has no GRIB, so a fresh independent binary decode is not claimed.

Updated the final evidence/report and video wording to distinguish this completed one-day precision check from pending V2 winter accuracy. No claim that the old 48.05-day MAE has improved, that terrain is matched or that full resort risk is valid. No new CDS request or message was submitted by this analysis. The next limited account-side step is the same complete winter ending 2025, not a full historical/resort download. Original snow/price findings remain unchanged.


## 10 December 2026 — recover V2 jobs after interruption

Tool: ChatGPT/Codex. Matthias reported a timeout after about 80 minutes; an exact error and current account-side status were requested, not inferred. Inspected the installed official ECMWF client 0.6.0 and primary API documentation. Added private atomic job-reference persistence before waiting, exact-selection adoption of older active/successful jobs, paginated duplicate-avoidance checks and a safe stop for unknown submission outcomes. Disabled invisible HTTP POST retries for V2; retained existing completed-cache identities and the V1 path. Added V2-only local cache status and read-only queue output including version.

Synthetic tests cover interrupted downloads, lost submission replies, recovery without a second submit, version mismatch, failed jobs, malformed/private records, unknown selections and pagination limits. No live private account or user Codespace was accessed; no actual CDS job was submitted/cancelled by the assistant. The user's specific failure cause remains unverified pending the error/status output. Scientific evidence and the 48.05-day original winter MAE are unchanged.


## 10 December 2026 — separate server work from local terminal waiting

Tool: ChatGPT/Codex. A second roughly 100-minute wait/interruption was reported. The first resume patch retained job IDs but still entered the official SDK's blocking result-wait loop. Inspected the installed 0.6.0 `Remote._wait_on_results`, `results_ready` and download methods; changed the preferred resume mode to one-pass readiness checking. Pending jobs retain their ID and return without calling the blocking download. Successful results can be collected, and GRIB/statistical processing starts only after all five files are available. The explicitly named download mode remains blocking.

Added read-only `--job-status 2025` to show exact saved ready/failed/rejected states as well as queued/running states, with bounded individual HTTP calls and redacted available error details. It does not submit, download or poll until completion. Tests distinguish pending versus ready transfers, preserve a single submit across repeated steps, and verify no scientific processing begins while a month is pending. No live private account or user cache was accessed; the interruption's actual cause remains unknown pending the user's error/status output. No scientific result or original 48.05-day MAE was changed.

## 10 December 2026 — complete V2 winter findings preserved

Matthias supplied the complete winter-2025 V2 ZIP. Before an execution-environment interruption, the assistant read it directly, verified all payload hashes, explicit V2 requests and header receipts, 20×136 station/time/grid rows, measured/ERA5 joins and all reported counts/errors. Result: V2 bias +21.65, MAE 48.85 and RMSE 63.29 days versus original +20.65/48.05/62.79. All 2570 nonzero depths are finer; 20 threshold classifications change. Two stations improve, five worsen, thirteen tie. No authenticated CDS request or private-account access was made by the assistant.

The complete local daily importer, processed-member integration and updated ZIP were prepared and checked, but the environment failed to restart during GitHub transfer. The expected full tree was not present on GitHub and the ZIP upload failed because the environment was unavailable; neither is claimed published. This smaller connector-based update preserves a dated full-winter review, derived 20-station count/metric tables and current video/next-step notes. Their arithmetic was rechecked independently; original measured, price and V1 data are unchanged. No claim of general V2 inferiority, validated resort risk or climate-price premium is introduced. The source ZIP hash and limits of reported GRIB receipts are recorded in the new review. Actual video recordings and course submission remain outstanding.

## 10 December 2026 — complete daily integration recovered after restart

The prepared 32-file worktree and input ZIP were recovered byte-for-byte from their recorded Git/SHA-256 hashes, then integrated onto main a1cf5fa without losing the earlier summary-only publication or its historical logs. The complete received member bytes, original manifest, independently derived station comparisons and offline reviewer are now included. The earlier public 20-station/count metric summaries are checked against the received daily values on every saved review; importing the same handover rebuilds those summaries. The handover builder verifies the full winter evidence and requires every member/reviewer file to be tracked before packaging.

Validation on the combined implementation: **198 tests and 29 subtests passed**, including a fresh temporary import, immutable received-member bytes, rejection of an altered public count summary, and protection against packaging an untracked winter input. The winter result remains V2 MAE 48.85 versus original 48.05 days, bias +21.65; measured Swiss decline, price outputs, original V1 data and the completed presentation are preserved. No new provider request, private-account access, team approval, recording or course submission is claimed. The full final report and recording guide now incorporate the completed V2 check; the earlier execution failure no longer prevents preparing the full handover.

## 11 December 2026 — non-video project closeout and real PostgreSQL run

Matthias asked to complete everything independently possible and defer remaining team discussions/video. Replaced stale current snow/setup instructions and updated their report generators so reruns do not restore the false pending-first-download status. Retained dated checkpoint/concept material as historical and preserved core data, working method assumptions and all scientific limits. Added a concrete four-choice meeting sheet, course/evidence checklist and targeted slide corrections based on the available older 30 November V2 concept deck; no current final deck was edited or certified. The course registration sheet confirms **Group 4**. No peer roster/contact details are copied. Searches of accessible course files/Drive/email did not yield the official final marking rubric/deadline; the old internal/concept dates are not used as confirmation.

Actual PostgreSQL verification used official Debian PostgreSQL 17.12 packages extracted into task scratch, with no system service installed. A fresh loopback-only disposable database ran the 19 notebook code cells sequentially in IPython. External Jupyter-kernel network-interface setup was unavailable, so no external-kernel run is claimed. All nine tables loaded without loss, all nine SQL result sets were retained, and notebook/pandas/SQLite checks passed; the server stopped afterwards. Saved actual outputs plus a credential-free source/code/result-hash receipt, and made the final-materials builder verify that evidence offline. This documents real SQL execution, not an awarded bonus or a deployed service.

Validation: **201 tests and 31 subtests passed**, including rejecting SQLite as PostgreSQL and stale/tampered SQL evidence. Original analysis/SQL cells, resort inputs, measured-snow series, price outputs and CERRA V1/V2 findings are preserved. No new CDS request, email/group message, teammate approval, student recording or course upload is claimed. The user deferred the video; the remaining human/formal items are explicit in the meeting sheet.

## 11 December 2026 — supplied course requirements and evidence appendix

**Tool: ChatGPT / Codex.** Matthias supplied the actual video/submission excerpt. Recorded its confirmed 15-minute duration, three deliverables, seven assessment dimensions (up to seven points overall), mandatory PDF screenshot/code appendix and AI reflection in slides/video. Did not infer the full technical-project scoring grid, deadline, numerical upload cap or webcam rule.

Prepared an eight-page appendix from retained CSVs, executed SQL output, real plots and verbatim code excerpts. Two clearly labelled local HTML evidence views are rendered as screenshots; neither is claimed as a live source page or a fresh database run. Replaced the blank current AI summary with the actual documented tools, advantages, drawbacks and source/data failures. Added a hash receipt and offline stale-evidence checks. The appendix is an add-on to the actual final deck, which has not been provided or certified. No scientific finding, team method approval, recording, message or Moodle upload is supplied by this work.

## 13 December 2026 — final repository audit and single coordinate-quality label

**Tool: Claude (Claude Code session, Sonnet 5.5).** Luca asked for a last full check of the GitHub project. Pulled Matthias's work from 2–11 December and checked it instead of assuming it was correct: the full test suite (199 passed, 5 skipped; `cdsapi` had to be installed for one CERRA test), SQLite integrity (`ok`; 269 selected / 24 excluded rows in `resorts`), execution state of all 16 notebooks (every code cell executed, no error outputs), a scan for committed secrets (none; the only matches are synthetic tokens in tests) and the Alpine-only filter in the checkpoint map (269 resort markers, all in the analysis set; the 24 model-demo areas are inside it too).

Re-did the "are the 269 areas really Alpine?" check independently of `src/resort_scope_audit.py`: the official 2025 Alpine Convention perimeter was read from the saved GeoJSON, merged into one geometry, and every one of the 293 points was tested with shapely. Result: all 269 selected points inside, all 24 excluded points outside, identical to `resort_scope_reference_audit.csv`. The selected point closest to the perimeter edge is La Berra – La Roche (about 2 km inside); the next is 6.9 km. This is a point-in-perimeter check, not a page-by-page review of each resort, so `scope_decision` still reads 15 `in_alps` and 254 `not_individually_reviewed`; the wording in the report is unchanged.

Added `src/coordinate_quality_label.py` (+ `tests/test_coordinate_quality.py`): one mutually exclusive label per area derived from the existing `coordinate_method` and `coordinate_check`. For all 293 areas: 230 geocoded and verified, 36 from the source, 19 corrected by hand, 3 corrected to a named source access, 5 still to verify; for the 269 analysis areas: 227 / 18 / 16 / 3 / 5. An open map check outranks a manual correction. A combination that matches no rule raises an error instead of being guessed. The feature table is not edited, so its recorded hashes stay valid.

* **What did not work / limits:** the earlier plan counted 8 areas "still to verify"; after the 2 December screening only 5 remain, and 3 moved to the new `named_source_access` label. The label describes how a position was obtained and checked, not the exact ski-base position.
* **Human verification:** To be completed by Luca or a teammate: open `data/processed/resort_coordinate_quality.csv`, filter `still_to_verify` (5 rows) and look at each point on a map next to its Skiresort arrival page.
