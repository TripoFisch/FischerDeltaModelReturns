# Does the frozen salt-front estimate work on three other historical starts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-test-transfer-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The depth correction won more station comparisons but raised the average error. The largest loss was a salt excess at Port Chicago on November 19.

## Question

Can the depth-based correction beat its previous five-day adjustment and a held reading when each prelaunch history and target period changes?

## Method

Freeze the preceding depth-travel internal_head rule before joining any additional station observations. Use the original immutable code or an exact fit to the existing clock lengths with no padding of the shorter November 19 case. Require the original three development results and published reference errors to reproduce. Apply the identical estimator, conditions and fractional station locations once to the three transfer starts. No tuning, no selecting by station and no recycling transfer results to choose a winner.

Compare with the prior raw simulated margin, the five-day correction, its persistent counterpart, the earlier ramp where already published, the previous gauge-only tied prediction, a last reading and the explicitly registered half harmonic, end-only and interior-only component checks. Retain the previous variance-threshold variant as a frozen alternate, not a new choice. Retain every station with at least 24 valid targets per band. Report masks for support, the eight flagged sites, the 35 others, the nominal seven, the five better aligned sites, Port Chicago and Collinsville. Reuse published DSM2 QUAL summaries only on the matching October and November 2 development cases. Never invent a new competitor issue.

Compare 14 days or all available hours, first five days, second week and day 14. Include lead-by-day RMS, mean biases, absolute changes, wins, losses and changes beyond five percent against the five-day baseline, strict clock overlap and earlier held references. Separate the all-station reconstruction mask from the common historical held-reference mask. Report exact shorter hours. Check dates against each other for reused training and verification rows.

Keep the forecast step isolated from target storage. Validate every separately staged input, forecast receipt and observed archive digest. Stop on mismatched clocks, reused verification timestamps across issues, source drift or evidence of label leakage.

## Measured

Primary evidence is paired station and issue RMS averaged on the common historical hold mask. Require improvement over the original and the five-day corrections on all transfer starts and across the other 35 gauges, plus no hidden loss at individual sites or in later leads before a production recommendation. Keep the historical and causal results separate.

## Results

On 132,021 quarter-hour readings across 109 station periods, average station RMS rose from 404.47 to 409.70 µS/cm. Seventy-five improved, 33 worsened and one tied. Forty-one improved by more than 5% and 19 worsened by more than 5%. The original water calculation averaged 447.38 and holding the last reading averaged 556.89. Only 49 of 109 beat that hold.

August 19 changed from 294.14 to 288.13 and September 3 from 362.13 to 360.72 over 42 sites apiece. The November 19 replay had 25 sites and stopped four hours early. It went from 660.94 to 696.22. At Port Chicago, 796 readings gave 2,542 with fading, 2,662 after also adjusting the tide and 3,379 with the longer offset. The signed error with the longer offset was +2,404.

The other 35 station locations contributed 85 comparisons, averaging 317.41 before and 316.22 after. Error at the eight flagged sites rose from 712.81 to 740.78. For the entire transfer set, first-five-day RMS rose from 298.41 to 309.06. Second-week error fell from 467.08 to 459.15 and day 14 from 457.24 to 445.58 on 96 supported station periods.

The earlier 21 of 21 full-window wins against DSM2 QUAL reproduced on their original development dates. No matched QUAL result was available for the three additional starts. The simpler half-tide control averaged 391.71 on the transfer starts but also lost to the five-day adjustment in November.

## Physics

A larger tidal range at the salty end does not ensure a persistent difference in salt supply. At Port Chicago on November 19 the uncorrected simulation was slightly too fresh overall. Carrying the correction forward made the station much too salty. The point estimate does not change regional water or salt transport.

## Prediction

This is a historical reconstruction. The gain on earlier dates did not carry over to all three tests. Missing support and several losses at the stations with large salt swings matter to the result.

## Decision

Reject promotion. Preserve the component results without selecting a replacement from these three tests. Seek independent information on changing salt supply before another trial.

## Limitations

The previous Bay area studies already saw these calendar periods in different work. The transport field is an offline reconstruction and may use forcing learned later. Only the local tide predictor is meter-history-only. Revised records cannot establish availability on a historical publication date.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject promotion. Preserve the component results without selecting a replacement from these three tests. Seek independent information on changing salt supply before another trial.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-test-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-test-transfer-20261229.json)
