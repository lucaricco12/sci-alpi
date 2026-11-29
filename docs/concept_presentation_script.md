# Concept presentation: speaker script (10 minutes, three speakers)

**Project:** Climate Change, Snow Economics, and Ski Pass Pricing across the Alps
**Presenters:** Luca [full name] · Lorenzo [full name] · Matthias [full name] *(the slide set must show the full names of all three)*
**Course:** Data Analytics, ZHAW School of Management and Law (Dr. Mario Gellrich), HS2026
**Format (from the course page):** on site in Winterthur, at the start of a large-class lecture, **10 minutes per group**, slide set as **PDF uploaded to Moodle**. Date and time: *to be confirmed by Luca* (planned: 1 December 2026).

This is a **concept** presentation. It is graded on a clear plan, a convincing problem and research question, data, methods and expected results. Final results are not required. Everything we show as a result is labelled **preliminary**.

How to use this script: read it aloud three times, then speak **freely** from the *cue line* of each slide (one of the criteria is "freely spoken"). The full text is a rehearsal aid, not something to read on stage.

---

## 1. Where we score on the professor's eight criteria

| # | Criterion (from the course page) | What we do to score a 6 | Slides |
| --- | --- | --- | --- |
| 1 | Structure & outline: clear outline presented and followed, logical thread, balanced weighting, clear title, names of all students | Outline on slide 2 with the same six blocks as the talk; one thread: *snow → price → who pays*; each of us speaks about 3 minutes; title and all full names on slide 1; the outline reappears as a small progress bar on each slide | 1, 2, all |
| 2 | Background & problem: context clear, problem convincingly motivated | Paper-based context (Witmer 1986, Spandre et al. 2019, Matiu et al. 2021, Legambiente 2026) and a concrete problem: climate risk is visible in snow data and closed lifts, but nobody asks whether the price reflects it | 2, 3 |
| 3 | Objective & research question clearly defined | One main question plus five numbered sub-questions SQ1 to SQ5, each with its method | 4 |
| 4 | Data: source shown, structure explained | Source table with method and content; one-row-per-resort structure; how the sources are joined (keys, records lost and gained) | 5, 6 |
| 5 | Methods appropriate, correctly described and justified | One table: sub-question, method, why this method. Shows the course content (scraping, API, SQL, EDA, regression, k-means, chi-squared, ANOVA) and the evaluation measures | 7, 8 |
| 6 | Expected results plausible and linked to the research question | Three hypotheses H1 to H3, each tied to a sub-question and supported by a first preliminary number | 7, 9, 10 |
| 7 | Language: freely spoken | Cue lines only, no reading from slides, rehearsal at least three times with a timer | all |
| 8 | Quality of presentation: graphics, tables and slides to scientific standards | Our own figures from `docs/figures/` (axes with units, sources under each figure, one message per slide, code screenshots only where they explain a method), numbers always with sample size | all |

Also required by the course for the *final* project (mention, do not dwell): minimum requirements and bonus points are covered by the plan (slide 8), and the topic is **formally approved at this presentation**, so slide 8 shows that the topic meets the minimum requirements.

---

## 2. Time plan (target 9 min 15 s, hard limit 10 min)

The spoken texts below have about 1,070 words: 7.6 minutes at 140 words per minute and about 9 minutes at a calm 120 words per minute, which is the right pace for a presentation in a foreign language. Add the time for changing slides and pointing at figures. If a rehearsal takes more than 9:30, cut sentences from slides 6 and 9 first.

| Slide | Content | Speaker | Time |
| --- | --- | --- | --- |
| 1 | Title and team | Luca | 0:15 |
| 2 | Outline and background | Luca | 0:50 |
| 3 | Problem and gap | Luca | 0:40 |
| 4 | Objective, research question, sub-questions | Luca | 0:55 |
| 5 | Data sources and structure | Lorenzo | 1:00 |
| 6 | Integration, quality and database | Lorenzo | 1:00 |
| 7 | Preliminary results: prices | Lorenzo | 1:00 |
| 8 | Methods and course requirements | Matthias | 1:00 |
| 9 | Snow data: validation before use | Matthias | 1:10 |
| 10 | Expected results and limits | Matthias | 0:50 |
| 11 | Next steps, timeline, AI use, close | Luca | 0:35 |
| | **Total** | | **9:15** |

Hand-overs are one sentence ("Lorenzo will show you the data"). Do not apologise for numbers; say "preliminary".

---

## 3. Slide by slide

### Slide 1: Title *(Luca, 0:15)*

**On the slide:** title, the three full names, course, date, logo of the school if allowed, link to the public repository `github.com/lucaricco12/sci-alpi`.
**Cue:** greet, title, who does what.

> Good morning everyone. We are Luca, Lorenzo and Matthias. Our project is called "Climate Change, Snow Economics, and Ski Pass Pricing across the Alps". In the next ten minutes we show the problem, our data, our methods and the first results.

### Slide 2: Outline and background *(Luca, 0:50)*

**On the slide:** left, the outline in six blocks (1 Background and problem, 2 Research question, 3 Data, 4 Methods, 5 Preliminary results and expectations, 6 Next steps). Right, three short facts with the reference under each:
- 100-day rule: a ski area is snow-reliable if it has at least 100 days with enough snow (Witmer 1986);
- Under a high-emission scenario no resort in the French Alps and the Pyrenees would be reliable on natural snow at the end of the century (Spandre et al. 2019);
- 273 dismissed and 106 temporarily closed lifts in Italy (Legambiente, Nevediversa 2026).

**Cue:** snow is the product, climate threatens it, the evidence is in papers and in closed lifts.

> This is our outline, and we follow it step by step. First, why this topic. A ski resort sells snow. For decades the standard test of whether a resort is safe is the "100-day rule": it needs at least 100 days a year with enough snow. Scientists use it to study the future of ski tourism. Spandre and colleagues showed for the French Alps and the Pyrenees that, under a high-emission scenario, natural snow alone would no longer make any resort reliable at the end of the century. And the effect is already visible: the Legambiente report Nevediversa 2026 counts 273 dismissed and 106 temporarily closed lifts in Italy.

### Slide 3: Problem and gap *(Luca, 0:40)*

**On the slide:** three columns: *what is known* (snow trends are measured, e.g. Matiu et al. 2021 for the Alps since 1971), *what is hard* (snow data are not available in the same way for all resorts and countries; ski pass prices are on websites, not in a dataset), *what we add* (we build the dataset ourselves and connect snow, prices and national price and wage levels).

**Cue:** two worlds that are not connected: snow data and prices.

> The snow trends are well documented, for example by Matiu and colleagues for the Alps since 1971. But the data live in separate worlds. Snow data come from weather stations and models. Ski pass prices are on the websites of the resorts. Nobody gives us one table with both. So our problem is practical and scientific at the same time: we have to build the dataset ourselves, and then ask whether the price a skier pays reflects the climate risk of the resort.

### Slide 4: Objective, research question, sub-questions *(Luca, 0:55)*

**On the slide:** the research question in one box (shortened, full wording in the PDF notes), then SQ1 to SQ5 as a list with the method in brackets:
- SQ1 Climate: days lost with at least 30 cm of snow, 1 Dec to 15 Apr, by elevation and country (ANOVA, regression)
- SQ2 Data quality: does the weather model agree with measured snow? (correlation, bias, RMSE)
- SQ3 Prices: do size, prestige, country and climate risk explain the day-pass price? (k-means, OLS)
- SQ4 Affordability: hours of work needed for one day pass, 4 × 4 matrix of origin and destination country (descriptive, ANOVA)
- SQ5 Closures: are closed Italian lifts more often in "at-risk" areas? (chi-squared)

**Cue:** one main question, five steps, each with its own method.

> Our objective is to measure how natural snow reliability has changed in Switzerland, Italy, Austria and France between 1986 to 1995 and 2016 to 2025, and to test whether day-pass prices reflect this climate risk. Our research question is: how much has snow reliability declined, how does this depend on elevation and country, and do prices reflect the risk once we take size, prestige, and the national price and wage level into account? We split it into five sub-questions. Climate. Data quality, because we want to know if the weather model can be trusted. Prices. Affordability, measured in hours of work. And closures of lifts in Italy.

### Slide 5: Data sources and structure *(Lorenzo, 1:00)*

**On the slide:** the source table:

| Source | Method | Content |
| --- | --- | --- |
| skiresort.com | web scraping | price, elevation, slope length, lifts, rating of 293 ski areas |
| Nominatim / OpenStreetMap | web API | coordinates of resorts, closures and large cities |
| OpenStreetMap Overpass | web API | 4 to 5 star hotels within 10 km |
| Open-Meteo (ERA5-Land) and Copernicus (CERRA-Land) | web API | modelled snow depth |
| MeteoSwiss Open Data | CSV | measured snow depth at 20 Swiss stations |
| Eurostat, ECB (Frankfurter) | web API | price level, net earnings, EUR/CHF |
| Legambiente, Nevediversa 2026 | PDF report | 184 closed ski facilities in Italy |

Under the table: "293 ski areas: AT 75, IT 74, CH 73, FR 71. One row per area, 36 variables".

**Cue:** we collected everything ourselves; two ways of collecting (scraping and APIs); one row per ski area.

> All data were collected by us, none from a ready-made dataset. Ski areas, prices, elevations and ratings are scraped from skiresort.com: 293 areas, about 75 per country. Coordinates, hotels and closures come from OpenStreetMap services. Snow comes from two weather models and from 20 measuring stations of MeteoSwiss. Eurostat and the ECB give price levels, net earnings and the exchange rate. And Legambiente gives us 184 closed ski facilities in Italy, extracted from a 359-page PDF. The core table has one row per ski area.

### Slide 6: Integration, quality and database *(Lorenzo, 1:00)*

**On the slide:** a pipeline diagram (sources → raw files → cleaning → SQLite and PostgreSQL → analysis) and a short list "what the checks found": 7 repeated URLs merged (300 → 293 rows); hotel column was a formula, replaced by real counts (median 2, maximum 82, a lower bound); 3 of 293 positions wrong by more than 7 km replaced; every other position checked against the access points of the source page (282 within 5 km). Add a code screenshot of an SQL query from Python (notebook 05.3, check cell with `JOIN v_latest_earnings`).

**Cue:** we do not trust data blindly; we checked and documented every step; data live in a database and are queried with SQL from Python.

> The sources are joined by keys and documented in an integration log: how many records we lose or gain at each step. For example, scraping gave 300 rows, but 7 pointed to the same page, so we keep 293. The data are stored in a SQLite database, with PostgreSQL as a second one, and we query them with SQL from Python. We also audited our own data. We found a hotel column that had been calculated by a formula, not counted, so we replaced it with real counts from OpenStreetMap. We checked all 293 positions against the lift access points on the source pages and replaced three that were wrong. We prefer a missing value to an invented one.

### Slide 7: Preliminary results: prices *(Lorenzo, 1:00)*

**On the slide:** left the box plot `docs/figures/price_by_country_boxplot.png` (mean day pass: AT 72 EUR, CH 73, IT 61, FR 49; n = 293), right three numbers: country explains 35 % of the price variation (ANOVA, p < 0.001); two groups from k-means (large and prestigious resorts are 28 % dearer, 95 % interval +20 % to +35 %); cross-validated error 15.3 EUR against 19.2 EUR for the mean. Footer: "Preliminary. Associations, not causes."

**Cue:** prices differ mostly by country; size and prestige add a clear premium; the model is better than the mean but far from perfect.

> First results on prices. A day pass costs on average 72 euro in Austria, 73 in Switzerland, 61 in Italy and 49 in France. The country alone explains about 35 percent of the differences, and the ANOVA is clearly significant. Then we grouped the resorts with k-means, using only size and prestige, never the price. The group of large and prestigious resorts is 28 percent dearer, also when we control for the national price level. A regression explains 36 percent of the variation and, in cross-validation, reduces the average error from 19 to 15 euro. These are associations, not causes, and we do not include any snow variable yet.

### Slide 8: Methods and course requirements *(Matthias, 1:00)*

**On the slide:** table "sub-question → method → why": scraping and web APIs (collect our own data), SQLite + PostgreSQL with SQL from Python (store and join), EDA with non-graphical and graphical steps (find patterns before models), ANOVA and correlation with p-values (compare groups and relations), OLS regression of the log price relative to the national price level, evaluated with R², RMSE and 5-fold cross-validation (the question goes beyond prediction: comparison of countries and groups), k-means with standardised variables and silhouette score (prestige groups), chi-squared test with odds ratio (closures against risk class), map of the resorts (geographic data). Footer: code on public GitHub, all steps tested (119 tests).

**Cue:** every method answers one sub-question; we also check the results in a second way.

> Our methods follow the course. We scrape and use web APIs, store everything in SQL databases, and explore the data before modelling. For group comparisons we use ANOVA and the chi-squared test, with p-values. For prices we use k-means to build prestige groups and a regression of the price relative to the national price level. We judge it with R squared, the error in euro, and cross-validation, so we do not fool ourselves with the training data. The question is not only prediction: we compare countries, groups and time periods. All code is public on GitHub and checked by automatic tests.

### Slide 9: Snow data: validation before use *(Matthias, 1:10)*

**On the slide:** figure `docs/figures/snow_measured_before_after.png` (measured days with at least 30 cm per winter, 20 Swiss stations, 1986 to 1995 against 2016 to 2025) and the validation table:

| Model, winter 2025, 20 stations | Bias (days) | MAE (days) |
| --- | ---: | ---: |
| ERA5-Land | +65.5 | 66.2 |
| CERRA-Land | +20.7 | 48.1 |

Text: "Measured loss: 15.4 snow days per winter; lower stations lost more." Footer: "CERRA-Land: one winter, Switzerland only; 12.5 cm depth steps flagged. Local decoding paths agree in inspected fields; source precision and sites remain unresolved." Detailed evidence: `docs/cerra_land_2025_station_review.md`.

**Cue:** measurements show a clear loss; models are not reliable by default; we test before we use.

> This is why we do SQ2. At 20 Swiss stations, the measured number of days with at least 30 centimetres of snow fell by about 15 days per winter between the two decades, and lower stations lost more. Can a model give us the same for every resort? In the 2025 screening, ERA5-Land counts about 65 days too many. CERRA-Land is better on average, but its absolute error is still 48 days. We checked all daily records and found depths reported in steps of 12.5 centimetres, close to our 30-centimetre threshold. We need to check that precision and the grid locations before extending the download. CERRA-Land remains our candidate; if validation fails, we retain the measured Swiss result and clearly label any elevation-only resort comparison as a proxy.

### Slide 10: Expected results and limits *(Matthias, 0:50)*

**On the slide:** three hypotheses linked to the sub-questions, each with a first signal:
- **H1 (SQ1, SQ2):** loss of snow days is larger at lower elevation and differs by country. First signal: measured stations, lower elevation lost more.
- **H2 (SQ3, SQ4):** prices are explained mainly by size, prestige and country, and show little or no premium for climate risk. First signal: country 35 %, size and prestige +28 %.
- **H3 (SQ5):** closed Italian facilities are concentrated at low altitude. First signal: 59 % of closed facilities are in the low-altitude class against 9 % of operating areas (chi-squared p < 0.001), but the altitude is only a proxy and the effect disappears in the most cautious comparison.

Below: "Limits: one season of prices (cross-section); list prices, not spending; natural snow only, snowmaking is not modelled; hotel counts are a lower bound; associations, not causes."

**Cue:** three hypotheses, one first signal each, and an honest list of limits.

> What do we expect? H1: the loss of snow is larger at lower elevation and differs between countries. We already see this in the measured stations. H2: prices are explained mostly by size, prestige and country, and we expect little premium for climate risk. H3: closed lifts in Italy are mostly in low areas. A first test with altitude as a proxy says yes, but it is fragile, and we will replace the proxy by real snow data. We are open about the limits: we see one season of prices, so no causal claims. We use list prices. We model natural snow only, so snowmaking is not included. And our hotel counts are a lower bound.

### Slide 11: Next steps, timeline, AI use and close *(Luca, 0:35)*

**On the slide:** timeline (checks of snow data on further winters, snow variable in the price model, sensitivity checks, final report; internal deadline 10 December; final submission on Moodle 10 January), one line "AI use: Claude and Gemini for code and checks; every use documented in `docs/ai_log.md`, including what did not work", and the GitHub link. Last line: "Questions?"

**Cue:** what comes next, when, and thank you.

> Next we check CERRA-Land's precision and site representation, then test further winters if appropriate. A snow variable enters the price model only if validation supports it; otherwise we report the limitation and retain the measured Swiss findings. We also run sensitivity checks. Our internal deadline is 10 December and the final submission is on 10 January. We used AI tools for code and checks, and documented where they helped and where they failed in our public repository. Thank you for your attention. We are happy to take your questions.

---

## 4. Slide quality checklist (criterion 8)

- One message per slide, as a sentence in the title (for example "Prices differ mostly by country").
- Every figure: axis labels with units, sample size (n), source, and "preliminary" if it is a first result. Use the figures in `docs/figures/` (they are produced by the notebooks, so they are reproducible).
- Use colour for meaning only, the same colour per country on all slides, no 3D, no decorative images.
- Code screenshots only for four things: scraping parser (`src/skiresort_parser.py`), one SQL query from Python (notebook `05.3`), k-means and OLS cell (notebook `07`), chi-squared cell (notebook `08`). Crop to 10 to 15 lines, large font, and explain it in one sentence.
- Reference list as the last slide or in the notes: Witmer (1986); Matiu et al. (2021), *The Cryosphere* 15, 1343; Spandre et al. (2019), *The Cryosphere* 13, 1325; Morin et al. (2021), *Climate Services* 22, 100215; Legambiente (2026), *Nevediversa*.
- Export as **PDF**, check that all three full names are on slide 1, and upload to Moodle before the deadline.

## 5. Questions the professor might ask (short answers)

| Question | Answer |
| --- | --- |
| Why 30 cm and 100 days? | The 100-day rule is the reference approach in the literature (Witmer 1986; used in Spandre et al. 2019). The 30 cm depth is our working definition of skiable natural snow (documented in the README); a check with other thresholds is planned for the final project, not done yet. |
| Why do you not use ERA5-Land? | We tested it: at 20 Swiss stations it counts about 54 to 65 snow days too many and does not reproduce the measured change. CERRA-Land has a lower error, but it is still preliminary. |
| Can you say that climate change *causes* lower prices? | No. Prices come from one season, so we only describe associations and say so on the slide. |
| What about snowmaking? | It matters (Spandre et al. 2019). We study natural snow reliability. Our scraped snowmaking counts were not usable, so snowmaking is a stated limit. |
| Why k-means without the price? | So that the groups are not built from the thing we want to explain. The price is only used afterwards to compare the groups. |
| Why the price relative to the national price level? | Because a Swiss price and a French price are not directly comparable; dividing by the price level index (Eurostat) is a first correction. Country dummies show that it is not enough, which we report. |
| How do you know the data are right? | Audit and tests: we found and removed invented rows, a fabricated hotel column and wrong positions; 119 automatic tests and a log of every correction. |
| What is new in your project? | We build our own dataset that links snow, prices, wages and closures, and we check the snow model before we use it. |
| Is the sample representative? | About 75 areas per country, scraped from one website; not all ski areas. We say so. |
| What if CERRA-Land fails the test? | Fallback is decided: no modelled snow variable; the climate part uses the measured stations and the ranking by elevation, and the limit is stated. |

## 6. What not to say

- Do not say the model "proves" or "shows the effect of" climate on prices.
- Do not present CERRA-Land as validated. It is "better than ERA5-Land in a first screening".
- Do not present the closures result as final: the altitude class is a proxy.
- Do not say "all ski areas": it is a sample of 293 areas from one website.
- Do not read slides aloud, and do not exceed 10 minutes.

## 7. Rehearsal and submission checklist

- [ ] Date, time and room confirmed (Luca).
- [ ] The three full names are on slide 1 and in the PDF file name (`presentation_group_XX.pdf`).
- [ ] All three read the script aloud; a full run-through with a timer at least three times; target 9:15.
- [ ] Hand-overs rehearsed (one sentence each).
- [ ] Lorenzo and Matthias have confirmed the four decisions in `docs/group_decisions.md`; Matthias confirms the CERRA-Land numbers on slide 9.
- [ ] Slides use only numbers that exist in the repository (check against `docs/group_decisions.md`, notebooks `05.3`, `07`, `08` and Matthias's `docs/matthias_group_update.md`).
- [ ] PDF uploaded to Moodle; repository link works (public).
