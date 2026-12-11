# Required evidence appendix — Group 4

The course excerpt supplied on 11 December requires an appendix **inside the presentation PDF**, explaining work offered for assessment with screenshots and code snippets. The lecturer decides marks. No per-project-element point weights are supplied, so this appendix does not award or invent points.

Prepared file: **`docs/assessment_appendix_group_4.pdf`**, eight landscape pages. This is an add-on, not a replacement for the actual final presentation. The current final deck has not been supplied or certified. Append these pages after the main slides/references and inspect the combined PDF. Use `presentation_group_4.pdf` for the combined hand-in.

| Page | Work demonstrated | Retained evidence |
| --- | --- | --- |
| A1 | Collection, cleaning and integration | Local CSV-view screenshot; repaired/source-tagged resort features, stable IDs and matching roster coordinates |
| A2 | SQL from Python | Screenshot of actual retained PostgreSQL code/output; JOIN, aggregation and real execution receipt |
| A3 | Graphical/non-graphical EDA and economic context | Saved country boxplot, 269-row price summaries and affordability definition |
| A4 | K-means, regression and prediction checks | Verbatim code excerpts with omissions marked; four-model metrics; whole training-fold procedure |
| A5 | Measured snow change | Real station chart and the exact definition/sample/periods |
| A6 | Model evaluation | Separate complete winter-2025 V1/V2/ERA5 comparison; bias/MAE/RMSE code and limits |
| A7 | Hypothesis test and critical interpretation | Actual 2 x 2 counts, test code, odds ratio and unit/proxy limits |
| A8 | AI reflection and reviewability | Documented tools, tasks, benefits, drawbacks, actual failures and unresolved snow validity |

The source/output snapshots in `docs/evidence/` are labelled **local evidence views**. A1 renders saved CSV rows/audit entries; A2 renders a retained notebook cell and its real saved output. They are images of the retained work, not live website screenshots or new API/database runs. HTML companions expose the same underlying content. The existing scientific plots are retained figures, not AI-generated illustrations.

## Rebuild and verify

```bash
python -m pip install -r requirements.txt
python src/build_assessment_appendix.py
python src/build_final_materials.py
```

The default appendix build makes no network, provider or database calls and uses the verified saved screenshots. `assessment_appendix_20261211.json` identifies all illustrated input/source files and the PDF with SHA-256 hashes. The handover builder rejects a stale/tampered appendix. These checks establish identity/reproducibility, not that an observation is true or a scientific claim is generalisable.

To deliberately recreate the two evidence snapshots, install the optional `PyMuPDF` package, then run `python src/build_assessment_appendix.py --refresh-snapshots`. This renders the retained code/output directly to PNG and writes readable HTML companions. PyMuPDF is only needed to refresh snapshots, not to run the analyses or default PDF rebuild. Local Chromium was unavailable in this executor; no browser capture is claimed. Inspect all eight PDF pages after changing the sources/layout.

The final presentation also needs a **main AI-reflection slide and spoken explanation**. Use `docs/ai_reflection_for_slides.md`; appendix A8 alone is not a substitute for the video reflection. The main PDF must still contain title/full names, introduction, materials/methods, results/discussion and conclusions. Record 15 minutes in total for three students, explaining code only when useful. Deadline, numeric Moodle upload cap and any webcam rule were not included in the supplied excerpt.
