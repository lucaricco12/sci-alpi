# Matthias: concept presentation and rehearsal

Prepared 29 November 2026. This four-slide section fits group slides **10, 11, 13 and 14** in [the shared presentation script](concept_presentation_script.md). Target: **2 minutes 55 seconds**, including pauses and slide changes. Keep Lorenzo's slide 12 between the second and third slides. The accompanying editable deck is in Matthias's ChatGPT account; share/export it explicitly before adding it to the group deck.

## GROUP SLIDE 10. Target 45 seconds.

**Slide title:** Each method answers a project question

Our methods follow the project questions. We collect data with scraping and APIs, join them with SQL, and explore the data first. ANOVA and correlations compare groups and relationships. For snow, we compare models with measured stations. K-means forms size and prestige groups without using price. OLS explains prices, and five-fold cross-validation checks prediction error in euros. Finally, chi-squared tests closures against an altitude proxy. A snow-risk variable enters these models only if validation supports it.

Sources: current repository, notebooks 05.3, 07, 08 and docs/cerra_land_2025_station_review.md. https://github.com/lucaricco12/sci-alpi. This slide lists implemented project methods, not a claim that every method is required by the lectures.

## GROUP SLIDE 11. Target 25 seconds.

**Slide title:** The code makes the comparisons reproducible

These are excerpts from our actual notebooks. K-means standardises six size and prestige features. Price never defines the groups. We check different group counts and random starts. Chi-squared tests the closure table, with three p-values and an odds ratio. Altitude remains a provisional proxy.

Sources: notebooks/07_clustering_and_regression.ipynb cells 6–7 and notebooks/08_closures_chi_squared.ipynb cell 8. data/processed/sq3_status.json and sq5_chi_squared_results.csv, A_main. K chosen from 2–6, at least 15 observations in every group, highest silhouette. ARI mean 0.86 and minimum 0.01 over 20 n_init=1 starts. Main table [[68,48],[6,63]] compares 116 closed Italian Alpine facilities with 69 operating Italian Alpine areas. It compares different units. p-values do not establish a causal effect of snow. Notebook selection/normalisation occurs before the OLS cross-validation in the present workflow, so do not describe its error as a fully nested pipeline evaluation.

## GROUP SLIDE 13. Target 60 seconds.

**Slide title:** Snow days fell. CERRA still needs validation.

At our twenty selected Swiss stations, days with at least thirty centimetres of snow fell from about seventy-eight to sixty-three per winter. Lower stations lost about twenty-two days. For winter 2025, CERRA reduces the mean absolute model error from sixty-six to forty-eight days. That is an improvement, but the remaining error is large. CERRA also gives depths in twelve-and-a-half-centimetre steps, close to our thirty-centimetre threshold. The local decoding check agrees with the saved values. We need the provider to clarify source precision, and we need to review grid and station elevation. The measured Swiss findings are ready. Full-resort snow classifications remain on hold.

Sources: data/processed/snow_measured_elevation_summary.csv, cerra_land_2025_metrics.csv and station_review.csv. Measured observations: 20 selected MeteoSwiss manual snow stations, all 1,028–2,691 m, 400 complete station-winters, unhomogenised records. Each winter uses Dec 1–Apr 15 and physical depth >=0.30 m. Model check 2025: Dec 1 2024–Apr 15 2025, 136 days, selected nearest grid points, forecast 03 UTC +3h valid 06 UTC. A 30 cm rule on the observed 12.5 cm lattice selects >=37.5 cm. Raw GRIB decoding was checked locally only for first monthly fields, with February–April lines visible, not independently repeated here. Official source: https://confluence.ecmwf.int/spaces/CKB/pages/278548151/CERRA-Land+surface+reanalysis+Data+User+Guide. Known issue does not establish the cause for our specific values. One winter does not validate decade changes or other countries.

## GROUP SLIDE 14. Target 45 seconds.

**Slide title:** Early signals have clear limits

Lower Swiss stations lost twenty-two days, against seven at higher stations. Country differences remain untested. The price model includes size, prestige and country, but a climate-risk premium remains untested. In the closure comparison, fifty-nine percent of closed facilities are below fifteen hundred metres, against nine percent of operating areas. This depends on how we define altitude and loses significance in a cautious comparison. Our proposed fallback keeps the Swiss measurements, the price analysis and clearly labelled elevation comparisons. We study natural snow and associations, with one season of listed prices.

Sources: snow_measured_elevation_summary.csv and sq5_chi_squared_results.csv. H3 counts: closed Alpine facilities 68/116, operating Italian Alpine areas 6/69, midpoint altitude <1500 m. Units and selection differ. Sensitivity S8 compares closed lift midpoint with operating area base: Yates p=0.0825, Fisher p=0.0814, OR0.5383 (CI0.2825–1.0257). This changes the definition as well as the result and is not proof of absence of association. Natural snow only, no causal identification, Switzerland-only measured findings, one model-screening winter. The fallback here is a proposal for team confirmation, not a new approved group decision. H2 needs a validated snow covariate before any climate-risk premium claim. Group plan reference docs/concept_presentation_script.md, slides10,11,13,14.

## Words to understand before rehearsing

| Term | Simple meaning |
| --- | --- |
| Bias | Average model count minus the measured count. Positive means too many snow days. Positive and negative errors can cancel. |
| MAE | Average size of the model's errors, ignoring their sign. CERRA's 48.05 means about 48 snow days wrong per station in this winter. |
| Validation | Checking whether the model is useful for the intended question, using observations and additional checks. Downloading a file is only the start. |
| K-means | Groups areas with similar standardised features. We exclude price when forming the groups. |
| OLS | Fits a regression to explain how the outcome varies with the included variables. An association alone does not prove causation. |
| Cross-validation | Fits on part of the sample and checks predictions on the rest. The current workflow's preprocessing/group selection occurs before the price-model folds, so this is not fully nested pipeline validation. |
| Altitude proxy | An elevation-based comparison that stands in for a possible snow exposure. It is not a measured snow-risk score. |
| p-value | Under the test's assumptions and no association, how unusual a result at least this extreme would be. It is not the probability that the hypothesis is true. |

## What is ready and what remains open

The Swiss 20-winter measured result and the CERRA 2025 screening are completed and reproducible from committed data. A validated snow indicator for all 269 Alpine areas, four-country snow effects and a price premium for climate risk remain open. Copernicus received the source-precision question as **SD-133706**, status Open, on 29 November 2026. See [the support record](cerra_land_provider_question.md).

Rehearse once with a timer. Say the results in plain words; do not read every table cell or p-value. Keep the geographic limits and the validation status in the spoken explanation. No additional download is needed for this checkpoint section.

