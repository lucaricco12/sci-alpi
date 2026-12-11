# Matthias's snow work: the simple version

**The newer checkpoint work is in [this short group explanation](matthias_group_update.md)**, with a map, regressions, station checks and database handover. Open `notebooks/03.3_matthias_checkpoints.ipynb` for that complete saved-data workflow.

**Our question:** do ski areas have fewer days with enough natural snow now than before? We define enough snow as at least 30 cm, and compare winters ending in 1986–1995 with those ending in 2016–2025.

There are two sources of snow information: **measurements taken on the ground**, and **estimates from a computer weather model**. We checked whether those estimates agree with the measurements before using them for all the resorts.

## What the real measurements show

| Selected Swiss stations | Average days before | Average days recently | Fewer days |
| --- | ---: | ---: | ---: |
| Below 1,500 m (11 stations) | 55.3 | 33.1 | 22.3 |
| At least 1,500 m (9 stations) | 106.5 | 99.5 | 7.0 |

Across all 20 stations, the average fell from 78.3 to 63.0 days per winter: **15.4 fewer days**. Lower stations in this sample lost more days on average.

![Real measurements before and after](figures/snow_measured_before_after.png)

## Why the computer estimates need more work

The model counts much more snow than the stations measure, and it shows little of their change between the two periods. Choosing the closest model point did not improve our small follow-up test. Entering an altitude also does not automatically give snow depth at that exact height.

**We have a useful result:** the actual station records show fewer snow days in this sample, and the model check reveals an important data-quality limitation. These findings can be presented to the group.

## What comes next

The original project covers four countries. The repaired resort coordinates are ready, while scope and cross-border rules still need group agreement. Ordinary CERRA and CDS CERRA-Land are different products. Both original and explicit-Version-2 CERRA-Land winter handovers are now complete. The original mean absolute count error is 48.05 days; V2 has finer depths but MAE 48.85, so accuracy did not improve in this selected winter. See [the completed review](cerra_v2_winter_review_20261210.md). No further snow download is assigned for the current final scope, and resort snow risk remains unvalidated. The current measured result covers **20 selected Swiss stations above 1,000 m**, not all Alpine resorts. Station-history changes remain a limitation; these are not certified homogenised climate records.

The code, tables and charts are prepared. Open `notebooks/03.2_snow_analysis.ipynb` on the main branch and choose Run All to view the saved results. The details and source links are in [the method check](snow_method_check.md) and [the full validation](matthias_next_steps.md).
