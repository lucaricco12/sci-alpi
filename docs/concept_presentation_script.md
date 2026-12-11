# Concept presentation: speaker script (10 minutes, three speakers)

> **Historical concept script:** the concept presentation is complete. For the current Group 4 results and later final video use `final_project_report.md`, `final_slide_checklist.md` and `next_group_meeting_20261211.md`. Old next-step/target dates below are retained history, not current instructions or verified final deadlines.

**Matthias's four-slide section:** [short rehearsal text, sources and plain-language explanations](matthias_concept_rehearsal.md), for slides 10, 11, 13 and 14. [Checkpoint fallback proposal](checkpoint_fallback_proposal.md). Update 29 November: Copernicus support request **SD-133706** is submitted and Open; source precision remains unresolved.

**Project:** Climate Change, Snow Economics, and Ski Pass Pricing across the Alps
**Presenters:** Luca Ricco · Lorenzo Ciafre · Matthias Gander *(names taken from the git history: **please confirm the exact spelling**; the slide set shows the full names of all three on slide 1)*
**Course:** Data Analytics, ZHAW School of Management and Law (Dr. Mario Gellrich), HS2026
**Format (course page):** on site in Winterthur, at the start of a large-class lecture, **10 minutes per group**, slide set as **PDF uploaded to Moodle**. Date and time: *to be confirmed by Luca* (planned: 1 December 2026).
**Slide set:** 17 slides (15 slides to present, 2 backup slides for questions). Source of the slides: https://claude.ai/artifact/UWjv6AHs5yrFoY5u84QYGk . Figures and code screenshots: `docs/figures/slides/`, produced by `src/make_concept_slide_figures.py`.

This is a **concept** presentation. It is graded on a clear plan, a convincing problem and research question, data, methods and expected results. Final results are not required. Everything shown as a result is labelled **preliminary**.

How to use this script: read it aloud three times with a timer, then speak **freely** from the *cue line* of each slide (one of the criteria is "freely spoken"). The full text is a rehearsal aid, not something to read on stage. The same text is stored as speaker notes in each slide.

---

## 1. Where we score on the professor's eight criteria

| # | Criterion (course page) | What we do to score a 6 | Slides |
| --- | --- | --- | --- |
| 1 | Structure and outline: outline presented and followed, logical thread, balanced weighting, clear title, names of all students | Outline on slide 2 with six blocks and page numbers; the same six blocks appear as a progress bar on every slide; one thread: *snow, price, who pays*; each speaker has about 3 minutes; title and all full names on slide 1 | 1, 2, all |
| 2 | Background and problem: context clear, problem convincingly motivated | Papers (Witmer 1986, Spandre et al. 2019, Matiu et al. 2021, Morin et al. 2021) and the Legambiente report (2026), cited on the slide itself; the problem is a gap: snow data and prices are not in one table and nobody asks whether the price reflects climate risk | 2, 3 |
| 3 | Objective and research question clearly defined | One main question and five numbered sub-questions SQ1 to SQ5, each with its method | 4 |
| 4 | Data: source shown, structure explained | Table of nine sources with method and content; structure of the core table (6 variable groups, example row, map); scraping code screenshot; integration log with records lost and gained; database and SQL screenshot | 5, 6, 7, 8, 9 |
| 5 | Methods appropriate, correctly described and justified | Table "step, method, why this method"; code screenshots of k-means and chi-squared; measures of fit named (R squared, RMSE, 5-fold cross-validation, silhouette, p-values) | 10, 11 (and 7, 9) |
| 6 | Expected results plausible and linked to the research question | Three hypotheses H1 to H3, each tied to sub-questions and backed by a first preliminary number; limits stated | 12, 13, 14 |
| 7 | Language: freely spoken | Cue lines only, no reading, at least three rehearsals with a timer | all |
| 8 | Quality of presentation: graphics, tables, slides to scientific standards | Own figures with axis units, n and source under every figure; one message per slide as the title; no text smaller than 24 px; same colours for the same countries; tag "Preliminary" on first results; reference list on the last slide | all |

The course also wants the final project to meet the minimum requirements and the topic is **formally approved at this presentation**: the backup slide 16 lists every minimum requirement and every extra point with the slide that shows it. Show it only if asked.

---

## 2. Time plan (target about 9:35, hard limit 10:00)

The spoken texts have **1062 words**: 8.2 minutes at 130 words per minute and 8.8 minutes at a calm 120 words per minute (the right pace in a foreign language). With about 3 seconds per slide change the plan below adds up to **9:35**. Luca speaks 3:05, Lorenzo 3:30, Matthias 3:00.

| Slide | Content | Speaker | Time |
| --- | --- | --- | --- |
| 1 | Title and team | Luca | 0:20 |
| 2 | Outline and background | Luca | 0:45 |
| 3 | Problem and gap | Luca | 0:40 |
| 4 | Research question and sub-questions | Luca | 0:35 |
| 5 | Data sources | Lorenzo | 0:40 |
| 6 | Data structure | Lorenzo | 0:35 |
| 7 | Web scraping (code screenshot) | Lorenzo | 0:25 |
| 8 | Integration and quality | Lorenzo | 0:45 |
| 9 | Storage and SQL (code screenshot) | Lorenzo | 0:25 |
| 10 | Methods | Matthias | 0:45 |
| 11 | Methods in code (screenshots) | Matthias | 0:25 |
| 12 | Preliminary results: prices | Lorenzo | 0:40 |
| 13 | Preliminary results: snow model | Matthias | 0:55 |
| 14 | Expected results and limits | Matthias | 0:55 |
| 15 | Next steps, AI use and close | Luca | 0:45 |
| | **Total** | | **9:35** |

Hand-overs are one sentence ("Lorenzo will show you the data"). Do not apologise for numbers; say "preliminary".

**If a rehearsal takes more than 9:45, cut in this order:** (0) on slide 8 drop the sentence on the audit ("The audit also removed 12 invented rows…"), which saves about 10 seconds; do **not** cut the sentence that only 15 of the 269 areas are confirmed as Alpine one by one; (1) say only one sentence on the three code slides 7, 9 and 11 ("this is the code, it is in the repository"), which saves about 60 seconds; (2) drop the stability check on slide 11; (3) shorten slide 6 to "one row per ski area, 36 variables". Never cut the sentence "preliminary" and never cut the limits on slide 14.

---

## 3. Slide by slide

### Slide 1: Title and team *(Luca, 0:20)*

**On the slide:** Title, the three full names with roles, course, link to the public repository.

**Cue:** greet, title, who does what.

> Good morning. We are Luca, Lorenzo and Matthias. Our project is called Climate Change, Snow Economics, and Ski Pass Pricing across the Alps. In ten minutes we show the problem, our data, our methods and the first results.

### Slide 2: Outline and background *(Luca, 0:45)*

**On the slide:** Outline in six blocks (page numbers), three fact cards with the reference under each: 100-day rule (Witmer 1986), no reliable resort in the French Alps and Pyrenees under RCP8.5 (Spandre et al. 2019), 273 dismissed and 106 closed lifts in Italy (Legambiente 2026).

**Cue:** snow is the product, climate threatens it, the evidence is in papers and in closed lifts.

> This is our outline. First, why this topic: a ski resort sells snow. The classic test of snow reliability is the 100-day rule, at least 100 days a year with enough snow (Witmer, 1986). Spandre and colleagues show that, under a high-emission scenario, no resort in the French Alps or the Pyrenees stays reliable on natural snow at the end of the century. And closures are already visible: in Italy, 273 lifts are dismissed and 106 are temporarily closed (Legambiente, 2026).

### Slide 3: Problem and gap *(Luca, 0:40)*

**On the slide:** Three cards: what is known (Matiu et al. 2021), what is hard (data in separate worlds), what we add (own dataset). Blue bar with the open question.

**Cue:** two worlds that are not connected: snow data and prices.

> Snow trends are well documented: Matiu and colleagues analysed snow depth records in the Alps from 1971 to 2019, and most stations show decreases. But the data live in separate worlds. Snow comes from stations and models, prices from resort websites, and nobody gives us one table with both. So we build it ourselves, and we ask: does the price a skier pays reflect the climate risk of the resort?

### Slide 4: Research question and sub-questions *(Luca, 0:35)*

**On the slide:** The research question in one box and the table SQ1 to SQ5 with the method of each.

**Cue:** one main question, five steps, each with its own method.

> Our research question: how much has natural snow reliability declined between 1986–1995 and 2016–2025, how does this depend on elevation and country, and do day-pass prices reflect the risk once we take size, prestige and the national price and wage level into account? We split it into five sub-questions: the climate itself, snow model quality, prices, affordability in hours of work, and closed lifts in Italy.

### Slide 5: Data sources *(Lorenzo, 0:40)*

**On the slide:** Table of nine sources with method and content; bar with 269 Alpine ski areas (AT 74, CH 73, IT 69, FR 53), 36 variables and "24 areas outside the Alps removed".

**Cue:** we collected everything ourselves; two ways of collecting, scraping and APIs.

> All data were collected by us; there is no ready-made dataset. Ski areas, prices and ratings are scraped from skiresort.com: 293 areas, of which 269 lie in the Alps and are analysed. Coordinates and hotels come from OpenStreetMap. Snow comes from two weather models and from 20 MeteoSwiss stations. Eurostat and the ECB give price levels, earnings and the exchange rate, and Legambiente gives us 184 closed ski facilities from a 359-page PDF.

### Slide 6: Data structure *(Lorenzo, 0:35)*

**On the slide:** Table of the six variable groups (10/7/4/6/7/2 variables) with examples, map of the 269 areas of the Alpine analysis set, one real example row (Livigno), provenance flags.

**Cue:** one row per ski area, 36 variables, flags for reliability.

> The core table has one row per ski area: 269 areas in our Alpine analysis set and 36 variables in six groups. Here is one real row, Livigno, and the map. Each area has one country; five cross-border areas, like Zermatt and Cervinia, are flagged and get a sensitivity check. Three flag columns tell us how reliable a value is.

### Slide 7: Web scraping (code screenshot) *(Lorenzo, 0:25)*

**On the slide:** Screenshot of the scraper code (`src/skiresort_parser.py`, lines 74 to 90) and the three patterns explained; "nothing is guessed".

**Cue:** three patterns, nothing guessed.

> The scraper tries three patterns in order: the main sentence, the slopes box, the size table. If none matches, the value stays empty: we prefer a missing value to an invented one. We respect robots.txt and keep the raw HTML.

### Slide 8: Integration and quality *(Lorenzo, 0:45)*

**On the slide:** Pipeline picture (sources, raw files, clean and integrate, databases, analysis) and four cards: positions confirmed or replaced, hotel column rebuilt (a lower bound), "Outside the Alps" (24 areas removed; of the 269 left, 15 confirmed one by one) and 12 invented rows removed.

**Cue:** we do not trust data blindly; every step is documented.

> Here is our pipeline; every join is documented, with the records we lose or gain. Scraping gave 300 rows, 7 pointed to the same page, so we keep one record per ski area: 293. We remove 24 areas outside the Alps; 269 remain. The audit also removed 12 invented rows and rebuilt a hotel column built from a formula. Our honest limit: only 15 of the 269 are confirmed as Alpine one by one; checking the other 254 is our first data task.

### Slide 9: Storage and SQL (code screenshot) *(Lorenzo, 0:25)*

**On the slide:** Screenshot of the SQL query run from Python (SELECT, JOIN, WHERE, GROUP BY), one-line meaning of each keyword, and the hours-of-work table (IT 3.9, AT 3.0, FR 2.8, CH 1.6).

**Cue:** SQL from Python, two databases, first answer to SQ4.

> The data are in SQLite, and in PostgreSQL with the same tables and counts. This SQL query, run from Python, joins the prices to national earnings and groups by country. The result: a day pass costs 1.6 hours of net work in Switzerland, but 3.9 hours in Italy.

### Slide 10: Methods *(Matthias, 0:45)*

**On the slide:** Table: step, method, why this method (scraping and APIs, EDA, ANOVA and correlation, assessing whether the snow model is suitable, k-means, OLS with cross-validation, chi-squared). Footer: automatic tests check the main steps, not every line of code.

**Cue:** every method answers one sub-question.

> Our methods follow the course, and each one answers a sub-question. We collect with scraping and APIs, store with SQL, and explore before we model. Groups are compared with ANOVA and correlations, always with p-values. We assess whether the snow model is suitable by testing it against stations. K-means builds prestige groups without the price, a regression explains prices, judged by R squared, the error in euro and cross-validation, and a chi-squared test checks closures. We compare countries, groups and periods; it is not only prediction.

### Slide 11: Methods in code (screenshots) *(Matthias, 0:25)*

**On the slide:** Screenshots of the k-means cell and the chi-squared cell with a short explanation of each; "we test 2–6 groups and select 2"; stability check (similar groups on average, but the worst start gives 0.01); three p-values to check whether conclusions change across test versions.

**Cue:** the code is real and in the repository.

> K-means: six standardised size and prestige variables, no price; we test two to six groups and select two. Chi-squared: a two-by-two table of closed or operating areas by altitude, with three p-values and the odds ratio, to check whether conclusions change across test versions.

### Slide 12: Preliminary results: prices *(Lorenzo, 0:40)*

**On the slide:** Box plot of the price by country and three numbers: 29 % (ANOVA, n = 269, F = 36.2), +28 % (prestige group, controlling for elevation and distance; +26 % with country added), 15.3 EUR cross-validated error of the planned model (R² = 0.36 for log PLI-adjusted prices) against 19.2 EUR for the mean-only relative-price baseline. Title: "Prices vary by country and resort characteristics". Tag "Preliminary".

**Cue:** prices vary by country and resort characteristics; size and prestige add a premium; the model beats the mean-only baseline but is far from perfect.

> First results on prices, all preliminary. A day pass costs on average 72 euro in Austria, 73 in Switzerland, 62 in Italy and 51 in France. Country alone explains about 29 percent of the variation. The large, prestigious k-means group is 28 percent dearer. The planned regression explains 36 percent of the price adjusted for the national price level, and cuts the cross-validated error from 19 to 15 euro. Associations, not causes; no snow variable yet.

### Slide 13: Preliminary results: snow model *(Matthias, 0:55)*

**On the slide:** Figure of measured snow days (78 to 63 per winter; below 1,500 m 55 to 33), figure of the model check (ERA5-Land bias +65.5, CERRA-Land +20.7 days, mean absolute error 48.1), one-line reading under both: depths in 12.5 cm steps, "We contacted Copernicus support: source precision and grid/site representation remain unresolved". Tag "Preliminary".

**Cue:** measurements show a clear loss; models are not reliable by default; we test before we use.

> Sub-question 2: before we use a snow model, we test it. At 20 Swiss stations, measured days with at least 30 centimetres of snow fell from 78 to 63 per winter; lower stations lost more. ERA5-Land counts 65 days too many. CERRA-Land is better, but its average error is still 48 days, and its depths come in 12.5-centimetre steps, close to our 30-centimetre threshold. We have contacted Copernicus support: source precision and how well a grid cell represents a resort remain unresolved. We use the model only if the checks pass; otherwise we rank resorts by elevation and keep the measured Swiss findings.

### Slide 14: Expected results and limits *(Matthias, 0:55)*

**On the slide:** Table of three hypotheses H1 to H3 with the sub-questions, what we expect and the **current evidence**, each with what remains untested (country differences in snow loss, climate-risk premium, altitude proxy); H2 reads "Prestige premium: +28 % controlling for elevation and distance; +26 % after adding country"; closures figure; red-bordered box with the stated limits. Spoken: the closure association depends on how altitude is defined and is not robust across all comparisons.

**Cue:** three hypotheses, current evidence for each, and what remains untested.

> What do we expect? H1: snow loss is larger at low elevation and differs by country; lower Swiss stations lost about 22 days, higher ones 7, and country differences are untested. H2: prices follow size, prestige and country with little climate premium; country explains 29 percent, the prestige premium is 28 percent controlling for elevation and distance and 26 percent with country added, and the climate-risk premium is untested. H3: closed Italian lifts are mostly low, 59 against 9 percent of operating areas, but the association depends on how altitude is defined and is not robust across all comparisons. One season of list prices: no causal claims.

### Slide 15: Next steps, AI use and close *(Luca, 0:45)*

**On the slide:** Timeline (2 Dec: data checks, one record per area, one-by-one Alpine check, coordinate labels; 7 Dec: sensitivity checks without cross-border areas, Copernicus answer and more winters; 10 Dec internal deadline; 10 Jan submission), box on the use of AI, "Thank you. Questions?" and the repository link.

**Cue:** what comes next, when, and thank you.

> Next, data quality first: one record per ski area, a one-by-one check that every area lies in the Alps, and a quality label for each position. We test whether country comparisons change without cross-border areas. For snow we wait for Copernicus and test more winters; a snow variable enters the price model only if validation supports it. Deadlines: 10 December internal, 10 January final. We used Claude and Gemini for code and checks, and logged where they failed. Thank you, we are happy to take your questions.

### Slides 16 and 17: backup *(only for questions)*

- **Slide 16, course requirements:** two tables, minimum requirements (own data, two or more sources joined, SQLite and SQL from Python, EDA, regression or classification, fit measures, interpretation, AI documentation, material on Moodle) and extra points (creative design, PostgreSQL with JOIN and GROUP BY, geographic data, ANOVA or chi-squared or correlation with p-value, k-means, public GitHub repository), each with the slide that shows it and a status (Done, Preliminary, Planned, Ongoing, 10 January).
- **Slide 17, references:** Legambiente (2026); Matiu et al. (2021); Morin et al. (2021); Spandre et al. (2019); Witmer (1986); and the data providers.

---

## 4. Slide quality checklist (criterion 8)

- One message per slide, written as the title.
- Every figure has axis labels with units, the sample size n, the source and the word "preliminary" if it is a first result.
- Code screenshots only for the four things the professor can check: scraper (`src/skiresort_parser.py`), SQL from Python (notebook 05), k-means and OLS (notebook 07), chi-squared (notebook 08). Each is explained in one sentence.
- All papers are cited on the slide where they are used and listed on slide 17: Witmer (1986); Matiu et al. (2021), *The Cryosphere* 15, 1343; Spandre et al. (2019), *The Cryosphere* 13, 1325; Morin et al. (2021), *Climate Services* 22, 100215; Legambiente (2026), *Nevediversa*.
- Export as **PDF** from the slide editor (Share, Export), name it `presentation_group_XX.pdf` with our group number, check that slide 1 shows all three full names, and upload it to Moodle before the deadline. The slide set must also be uploaded for the *final* project (10 January 2027), with the appendix "what we did to earn the points" (screenshots and code snippets): that appendix is **not** needed for the concept presentation.

## 5. Questions the professor might ask (short answers)

| Question | Answer |
| --- | --- |
| Why 30 cm and 100 days? | The 100-day rule is the reference approach in the literature (Witmer 1986; used in Spandre et al. 2019). The 30 cm depth is our working definition of skiable natural snow (documented in the README); a check with other thresholds is planned for the final project, not done yet. |
| Why do you not use ERA5-Land? | We tested it: at 20 Swiss stations in winter 2025 it counts about 65 snow days too many (bias +65.5, mean absolute error 66.2). CERRA-Land is better on average (bias +20.7, error 48.1; better at 10 stations, worse at 2, tied at 8) but tested for one winter only. |
| Why do you not simply use CERRA-Land for all resorts? | In the station check all 2,720 daily depths lie on 12.5 cm steps, so our 30 cm rule effectively means at least 37.5 cm. We do not yet know whether this is a source-precision issue (a known ECMWF problem is documented for some files) or something else, and the grid cells may not represent the resort sites. So the gate stays open: precision and site representation first, then more winters. Evidence: `docs/cerra_land_2025_station_review.md`. |
| Can you say that climate change *causes* lower prices? | No. Prices come from one season, so we only describe associations and say so on the slides. |
| What about snowmaking? | It matters (Spandre et al. 2019). We study natural snow reliability. Our scraped snowmaking counts were not usable, so snowmaking is a stated limit. |
| Why k-means without the price? | So that the groups are not built from the thing we want to explain. The price is used only afterwards to compare the groups. Stability: 20 other random starts give the same groups on average (adjusted Rand index 0.86), the worst start 0.01; we report both. |
| Why the price relative to the national price level? | A Swiss and a French price are not directly comparable; dividing by the Eurostat price level index is a first correction. Country effects stay important, which we report (country alone 29 % in the 269 Alpine areas). |
| How do you know the data are right? | Audit and tests: we found and removed 12 invented rows, a hotel column built from a formula, and replaced 3 wrong positions (282 of 293 confirmed within 5 km before the Alpine filter); automatic tests (126 pass) on the main data steps, not on every line of code, and a log of every correction. |
| What is new in your project? | We build our own dataset that links snow, prices, wages and closures, and we test the snow model before we use it. |
| Is the sample representative? | 269 Alpine areas (53 to 74 per country), scraped from one website; not all ski areas. We removed the 24 areas outside the Alps because they do not fit the title. We say so. |
| What if CERRA-Land fails the test? | Fallback is decided: no modelled snow variable; the climate part uses the measured stations and the ranking by elevation, and the limit is stated. |
| The association with closures disappears in your most cautious comparison. Why show it? | Because we report all versions: uncorrected, Yates-corrected and Fisher exact p-values, and the odds ratio with its interval. Altitude is only a proxy; we will replace it with real snow data. |
| Are all 269 areas really in the Alps? | Not yet proven one by one. 15 areas are explicitly confirmed (`scope_decision = in_alps`), 254 passed the perimeter screen but are marked `not_individually_reviewed`, and 24 are excluded. Our first data task is a systematic check of every area with its position, region and the Skiresort page, so the sample is Alpine by evidence and not by assumption. |
| How good are the coordinates? | 285 of 293 positions were checked against the lift access point on the source page (within 5 km); 8 are 5 to 7 km off and still to review. Method: 237 geocoded, 36 read from the source, 20 corrected by hand (approximate). We will merge this into one clear label: verified on the source, geocoded, corrected by hand, still to verify. |
| What does a hotel count of zero mean? | Not that there are no luxury hotels. The counts come from OpenStreetMap and include only hotels with a registered 4 or 5 star tag, so they are a **lower bound** (minimum estimate). We say so in the notebook, the data dictionary and on slide 14. |
| What about the cross-border areas? | Five areas span two countries (for example Zermatt and Cervinia, Ischgl and Samnaun). Each is one row with one country and a flag. We will repeat the country comparisons without them and report whether the results change. |
| Two prices were entered by hand. Why? | The pages show no price for Alta Badia (74 EUR) and Galtür – Silvapark (56.50 EUR). We cannot verify them. They stay flagged `manual_entry` (one record per ski area) and a comment in the repair notebook says so. |
| Why is Aiguille du Midi left out of the models? | The Skiresort page gives no groomed slope length, only 24 km of marked ski routes (the glacier descent Vallée Blanche), and its 5 lifts are cable cars and a cog railway that are not comparable with ski lifts. So slope length and lift count stay missing, the reason is documented in the data dictionary, and the area is not used in the models (268 of 269). |
| Which AI tools did you use and what went wrong? | Claude and Gemini for code and checks. Problems our checks found: a wrong Eurostat table chosen by the AI, a hotel column built from a formula, 12 invented rows in an earlier file. All fixed and logged in `docs/ai_log.md`. |

---

## 6. Data-quality steps we announce (after the review of 29 November)

What we say on slides 8 and 15 and what we do next, in the order of priority:

1. **Check that every analysed area lies in the Alps (first priority).** In the 269-area set only 15 areas are confirmed one by one; 254 are not individually reviewed. We add a systematic geographic check (position, region and the information on the Skiresort page) and record the result for each area. Until then we say "analysis set", not "verified Alpine areas".
2. **Keep one record per ski area.** 300 scraped rows became 293 distinct areas (one per Skiresort URL); this rule stays.
3. **Sensitivity analysis for cross-border areas.** Repeat the country comparisons (ANOVA, hours of work, price means) without the 5 cross-border areas and report whether the conclusions change.
4. **One clear label for the quality of each coordinate:** verified on the source, geocoded, corrected by hand, still to verify. Today the information is in `coordinate_method` and `coordinate_check`; mapping (precedence: still to verify first): 8 still to verify (5 to 7 km off), 36 read from the source, 19 corrected by hand and verified, 230 geocoded and verified.
5. **Hotel counts are a lower bound.** Stated in the data dictionary and the notebooks.
6. **Aiguille du Midi:** slope length and lift count are not available in a comparable form on the page; they stay missing, the reason is documented, the area stays out of the models.
7. **Snow:** CERRA-Land stays a candidate only. We contacted Copernicus support (request SD-133706, open); source precision and grid/site representation remain unresolved. No modelled snow variable enters the price model unless validation supports it.
