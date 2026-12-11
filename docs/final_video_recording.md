# Later video: record the completed Group 4 project

**Deferred by the user on 11 December.** Use this guide when the group is ready. Group 4 is verified. The course excerpt supplied by Matthias confirms **15 minutes total: three students x five minutes**. It assesses structure, topic, substance, language/free speech, presentation/slides, AI reflection and timing, for **up to seven points overall**; it does not give each criterion a separate point weight. Use the group's actual final PDF as the basis. Budget each five-minute contribution including its transitions; no official timing tolerance is specified. The earlier team plan assigns assembly to Matthias and upload to Luca; confirm these practical roles when recording.

## Suggested running order

| Time budget | Speaker | Explain in ordinary language | Visuals already available |
| --- | --- | --- | --- |
| 0:00–5:00 | Luca | Research question; integration and SQL; country context, affordability and exploratory closures | Existing introduction/database slides, working-hours matrix and closure table |
| 5:00–10:00 | Lorenzo | Resort/hotel collection and repair; size/prestige grouping; price models and prediction checks; AI reflection | Collection example, country plot, grouping/model comparison and AI-reflection slide |
| 10:00–15:00 | Matthias | Measured snow change; separate one-winter model checks; Copernicus V2; conclusions and unanswered questions | Station change chart, original/V2 comparison and conclusion slide |

This is a proposed order to avoid repeating one another, not confirmation that everyone has accepted it. Each student should describe their actual contribution and be able to explain the overall project. Move existing slides as needed; exact slide numbers depend on the final deck, which this workflow has not edited or verified.

## Matthias: a plain-English version to practise

Use the following to understand the story. Then record from the short cues underneath, not by reading it word for word. About 600 words at 125–130 words per minute is roughly five minutes; time your own recording.

**What did we count?**

“My part was mainly the snow data and checking whether we could trust it. We wanted to count how many days a place had at least 30 centimetres of snow on the ground. So this is snow depth, not how much fresh snow fell. We used the same winter window each time, from December to mid-April, and compared ten older winters with ten recent winters.

**What did the real measurements show?**

“We started with measurements from 20 Swiss stations, all above 1000 metres. Each station had all 20 winters. The average went from about 78 qualifying days to 63. That is around 15 fewer days per winter. The 11 stations below 1500 metres lost about 22 days. The nine higher stations lost about seven. That supports a stronger decline at the lower stations in our sample. It does not tell us what happened in every Alpine country, because all these stations are in Switzerland.

**Why did we need a computer model?**

“We also wanted comparable snow data for the ski resorts, where we do not have the same long measurement records. A weather reanalysis gives an estimate for each cell on a map. But an estimate still needs checking. A cell can represent a different height or terrain from the actual station, which matters a lot in the mountains.

**Did the models work?**

“We compared their counts with the station measurements. First, ERA5-Land counted far too many snow-covered days and did not reproduce the measured decline. Then we tested CERRA-Land. This next comparison is separate: it uses just the winter ending in 2025, not the whole twenty-winter study. CERRA counted about 21 days too many on average, compared with about 66 for ERA5. But its average absolute error was still 48 days per station. Positive and negative mistakes can cancel in the average bias, so the smaller bias does not mean the model is accurate.

**What happened with Copernicus?**

“We also found that the original snow depths came in 12.5-centimetre steps. We contacted the provider and then tested the new Version 2 for the same complete winter: 2,720 values at the same 20 station locations. The new depths are more detailed, but the average absolute error is still about 49 days, compared with 48 before. So better precision did not mean better accuracy in our sample. We still have not verified the height and terrain represented by each grid cell. That is why we did not turn the model into a risk score for every resort.

**What can we say about prices?**

“The separate price analysis is already possible. Resorts were grouped using six size and prestige indicators, such as slope length, lift numbers and nearby tagged four- and five-star hotels. Price was not used to make the groups. We then compared prices while accounting for base elevation, distance and country. The larger, higher-scoring group had an association of about 26 percent with higher adjusted prices when country was included. That is an association, not proof that prestige causes the difference.

**How did we check the price model?**

“We repeatedly left some resorts out, fitted the model on the others and predicted the left-out prices. The country-plus-characteristics model had a root-mean-square error of about 12 euros, compared with about 19 euros for a simple baseline. We also checked alternative exchange rates and questionable observations. So our useful result is the measured Swiss snow decline and the separate price patterns. Whether climate risk itself affects prices remains an unanswered question.”

## The short cue card

1. **Count:** ground depth ≥30 cm; Dec–mid-April; same observation time.
2. **Measured:** 20 Swiss stations; 78 → 63 days; lower −22, higher −7; Swiss sample only.
3. **Check models:** station measurement versus map-cell estimate; height/terrain mismatch.
4. **Separate winter 2025:** CERRA bias +21, MAE 48; ERA bias +66; bias can cancel errors.
5. **Provider:** original 12.5 cm steps; complete V2 winter has finer depths but MAE 48.85 versus 48.05; grid/site and trend validity unresolved.
6. **Prices:** six features → two groups; price excluded from grouping; adjusted association about +26%.
7. **Prediction:** full training-fold procedure; EUR 12 RMSE versus 19 baseline; no causal or climate-premium claim.

The price paragraphs are background for understanding the whole project. If Lorenzo presents them, omit those paragraphs from Matthias's recording and use the time for the station/model distinction, conclusions and limitations. The proposed allocation must be agreed by the team; the course fixes the total duration, not who covers each topic.

## AI reflection must be visible and spoken

Include [the checked AI-reflection draft](ai_reflection_for_slides.md) in the main slide sequence, not only in the appendix, and explain it in the video. Name the actual tools, tasks, advantages, disadvantages and a concrete failure/correction. Each student checks the log against their own use. Do not describe generated code as independently written or confuse passing tests with verified data.

The [evidence appendix](assessment_appendix_group_4.pdf) belongs at the end of the combined presentation PDF. It need not all be narrated: use the main slides for the story and appendix pages only where they improve the explanation. The course explicitly discourages unexplained notebook scrolling. The lecturer awards marks; our appendix claims no score.

## Recording steps

1. Use the same final slide file and a 16:9 canvas. Close notifications. Record at 1080p if possible.
2. Record **screen + your microphone**; face camera can be included if the course requires it. Use headphones to avoid echo. Everyone records their own part.
3. Make a 10-second test and play it back. Check speech volume and chart readability before recording five minutes.
4. Keep the slide visible while explaining its meaning. A recording of scrolling through code is useful only when the audience can follow why it matters.
5. Save the three recordings as `01_luca.mp4`, `02_matthias.mp4`, `03_lorenzo.mp4` in a local `recordings` folder. Other source video formats are accepted too.

Do not add a copied support email, token or private browser profile to the recording. The public release notice is enough to describe the new version.

## Assemble the actual recordings

FFmpeg and ffprobe must be installed. In the repository, run:

```bash
python src/assemble_project_video.py \
  recordings/01_luca.mp4 \
  recordings/02_matthias.mp4 \
  recordings/03_lorenzo.mp4 \
  --output submission/video_recording_group_4.mp4
```

The command preserves the original files and makes a 1080p, 25 fps H.264/AAC MP4 with consistent audio settings. The script's default 14–15 minute acceptance range is a technical guard, **not an official tolerance**: the course specifies 15 minutes for three students. Edit or re-record parts as needed; the script does not cut or speed up anybody. Check the resulting duration and use `video_recording_group_4.mp4`.

Play the whole final MP4, including both joins. A successful encoding does not prove correct content, good spoken delivery or that the upload is complete. Listen for missing words, echo or uneven volume; check legible labels and all three contributions. The supplied course excerpt permits splitting an oversized MP4 into numbered parts, e.g. `video_recording_group_4_part_1.mp4`; inspect Moodle's actual size cap first. One student uploads the MP4 (or parts), materials ZIP and combined presentation PDF with the group number. The excerpt supplies no deadline or webcam rule.

## Last scientific checks before recording

- The original CERRA MAE is **48.05 days**, with bias +20.65. Completed V2 winter MAE is **48.85 days**, with bias +21.65. Say “about 49 days” for V2. These are separate version results; a finer value is not proof of better accuracy.
- **+26.17%** is a conditional group-price association. It is not 26% of explained variation. The raw-price country ANOVA's **29.1%** refers to a different quantity and uses 269 rows.
- EUR **11.97** is RMSE for M3 with country. M2 without country is EUR **15.32**. The baseline EUR **19.24** predicts the training mean log-relative price, then converts it back to EUR; it is not simply the same raw mean euro price for everyone.
- Prestige is an imperfect combined proxy, including size and location indicators. Do not say hotel counts prove how rich visitors are or why an operator sets its prices.
- Country snow differences, all-resort risk and a climate-risk price premium remain untested.
