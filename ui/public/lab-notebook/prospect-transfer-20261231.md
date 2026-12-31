# Does the Prospect Island result survive two more later river conditions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/prospect-transfer-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

The center taper improved measured flows at both Sutter and Miner in two additional later cases. Across four later cases it beat the existing run by 26% at Sutter and 64% at Miner. Two neighboring flow checks failed.

## Question

Will the frozen storage and passage calculations improve Miner and Sutter on the other two available dates after the September change?

## Method

Add only the open August 19, October 18 and November 19 development cases. Check archived water and tidal file clocks, units and channel order, including 18 previous reference channels on October 3 and 14 on the shorter November 19 record. Freeze hydraulic trajectories before grading new measurements.

Use CDEC quarter-hour records and unchanged sign and support rules. Compare every branch over identical times. Score centered level and signed discharge separately. Pool only starts with at least 1,008 paired readings, retaining thin records as diagnostics. Compare October and November separately and together. Use August and September as earlier controls.

## Measured

Root mean squared error in m³/s and centered level error in cm over identical public measurements for each method, pooled by matching rows within each station. Strong sign disagreements use matching discharge and index current at Sutter and Steamboat. Separate earlier, October, November, additional-later and all-later periods.

## Results

On October 18 Sutter flow error fell from 49.58 to 33.10 m³/s and Miner from 86.37 to 35.35. On November 19 Sutter fell from 52.25 to 47.19 and Miner from 119.52 to 41.71. Across these two additional starts Sutter reached 40.72 against DSM2 at 48.33 and Miner reached 38.51 against 104.16.

Across four later starts Sutter fell from 48.02 to 35.39 m³/s over 5,266 readings, against 44.70 for DSM2. Of 5,178 strong measured directions, disagreements fell from 955 to 674, compared with 887 for DSM2. Miner fell from 98.73 to 35.77 over 5,244 samples, against 99.79. Ryer fell from 567.51 to 490.83, against 554.03.

All ten supported station pools improved in centered level. Steamboat discharge worsened from 41.55 to 42.70 m³/s compared with DSM2 at 43.44. Shag worsened from 94.95 to 95.12 compared with 94.88. Sacramento above the Cross Channel rose from 73.00 to 76.44 compared with 86.72.

Without the interior taper, the connected finite passage gave 35.20 m³/s at Sutter but 85.42 at Miner. With the taper on the two earlier cases Miner deteriorated from 24.55 to 110.49. The old geometry fits earlier conditions much better.

## Physics

This reversal across dates is consistent with added tidal storage and changed connectivity. The proposed geometry explains a large part of the changed tidal current but cannot establish the actual opening date or the depth of the channels.

## Prediction

The additional open starts confirm a conditional improvement on the main branches. They also reveal the cost at Steamboat and other sites. No candidate cleared all measured checks.

## Decision

Do not alter the live network. Verify actual opening and interior elevations and test nonlinear coupling to the upstream network. Keep the older geometry for pre-project studies.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected. This also applies to the August 19 and October 18 starts. November 19 used the same archive.

Only open development replays were used. These are conditional comparisons with matching historical reference rows. There is no new prospective forecast here. The September 18 model and all sealed cases remained excluded.

Steamboat’s later pool covers October 3 and November 19 only. The Cross Channel discharge pool covers only October 18. Station coverage and flags differ. There is no as-built survey or confirmed commissioning clock.

## Reproduction

Use the archived sources from fork_downstream_20261231 and fork_inflow_20261231. On top of their original paths, add fork_heads_20261231, fork_downstream_20261231 and prospect_storage_20261231 to PYTHONPATH. DOWN contains sealed fork_downstream projections and DOWN_SRC its six public pages. PUBLIC is the earlier six-page upstream source folder. Use a fresh OUT.

Add prospect_passage_20261231, prospect_taper_20261231 and prospect_transfer_20261231 to PYTHONPATH. Run get_transfer.py SOURCE, freeze_transfer.py TIDE_FIRST TIDE_NOV OUT, transfer_sources.py OUT SOURCE METER DOWN_SRC PUBLIC and grade_transfer.py OUT SOURCE. Retain the exact source hashes and unmodified open archives.

Under the private salinity archive the tide files are frozen-20261204/run/output/hist_fc_mss.h5 and nov19-frozen/20261119T1200Z-asof/output/hist_fc_mss.h5. Keep both five-minute clocks. The last issue stops after 3,984 steps, four hours short of 14 days.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Do not alter the live network. Verify actual opening and interior elevations and test nonlinear coupling to the upstream network. Keep the older geometry for pre-project studies.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/prospect-transfer-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/prospect-transfer-20261231.json)
