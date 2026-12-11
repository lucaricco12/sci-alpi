# AI reflection for the final slides and video

Prepared 11 December 2026 from the dated `docs/ai_log.md` and repair/validation evidence. Each teammate checks their actual use before recording. Include this in the **main presentation** and explain it aloud; the evidence appendix supplements it.

## Copy-ready slide

**AI helped us write and check code; it did not establish that the data were true.**

- **Tools / tasks:** Claude: design, APIs, SQL and analysis assistance. Gemini Notebook / GitHub Copilot: scraping and spatial features. ChatGPT / Codex: snow workflow, repairs, checks and explanations.
- **Advantages:** quicker routine code, debugging and clearer explanations; help producing reproducible checks.
- **Disadvantages:** believable outputs can hide wrong sources, invented values or unsupported interpretations; verification still takes work.
- **What failed:** wrong Eurostat table; forced country quotas introduced invented rows; a hotel variable was not a real count. We audited sources, removed invented rows, repaired joins and rebuilt hotel counts from OSM tags. Some tests had passed despite bad data.
- **What remains unresolved:** AI did not solve resort-level snow validity. Finer CERRA V2 depths still gave about 49 days of absolute error, so climate-risk pricing remains untested.

## Natural spoken version (about 40–50 seconds; time it yourself)

“We used Claude, Gemini, Copilot and ChatGPT or Codex to help with code, debugging and explanations. That made routine work quicker, but it also showed us why generated output needs checking. An early Eurostat query used the wrong table. Some resort rows had been invented to fill country quotas, and a hotel column was not based on real hotel counts. Those outputs looked plausible, and some tests even passed. We checked the sources, removed invented rows, repaired the joins and rebuilt the counts. AI also did not solve the snow-model accuracy problem. So we report the measured station results and the separate price analysis, and leave the climate-risk price question open.”

Use “we checked” to describe the project's documented checks, not as a claim that every teammate independently inspected every line. The presenter must understand and justify the final data, methods and limitations. Do not claim a percentage of time saved or independently human-written code without evidence.
