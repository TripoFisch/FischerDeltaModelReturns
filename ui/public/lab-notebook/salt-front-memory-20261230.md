# Should the memory of a salt error travel with the water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-front-memory-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The travel estimate reduced the average Collinsville error and hurt many other sites. Even the more cautious dilution rule failed the five-day test.

## Question

Can we discard a launch correction sooner when a different water mass arrives, while retaining it on slow reaches?

## Method

Use the six recent simulations and the unchanged 43-gauge launch histories from the phase trust trial. First reproduce the continuous correction and its equal combination with station history. Only the raw simulated trajectory can influence subsequent memory. Do not use a site name, observed outcome or any fitted length scale. Change only the decaying level adjustment, preserving the previous pulse adjustment, half blend and nonnegative clipping.

Compute the moving 25-hour simulated mean using the same edge conventions as the continuous pulse calculation. Let the scale be the larger of the initial simulated 90th minus 10th percentile and the absolute initial level correction. If both vanish retain the control. Variant one treats the initial water as a gradually replaced parcel. Multiply the existing level correction by the exponential of minus cumulative absolute changes of moving mean divided by the scale. Second allow the original water to return, using absolute displacement from the initial mean in place of cumulative travel. Third test a different hypothesis. A persistent concentration ratio should shrink the correction during dilution. Multiply by the ratio of the moving to opening mean where smaller, keeping the control at zero initial mean. None can amplify the original correction.

Freeze forecasts and repeat independently before opening verification. Compare five days, full horizons, day one and daily trajectories. Use root mean square and absolute error, changes by date, number of losses above 5 percent, clipping, days 6 to 14, and margins versus holding and QUAL on all 21 and the stricter 15 matches. Highlight Collinsville, Jersey Point, Emmaton and Rio Vista. Require both errors to fall at both main horizons, at least four dates improving, neither a large station loss nor fewer comparator wins, also inspect the earlier and later starts separately. Test synthetic flat, reversing, dilution and near-zero examples.

## Measured

Changes in level memory, error, mean bias, early and late gains and losses and matched benchmark differences.

## Results

Across 210 five-day starts, cumulative travel lowered mean station root mean square error from 283.20 to 281.25 µS/cm and mean absolute error from 234.99 to 233.02. It made 76 starts over 5% worse. Wins against holding fell from 132 to 122. Allowing a returning parcel gave 282.29 with 67 large losses. Dilution gave 282.81 with two large losses on October 18, at TWA and Grant Line Canal.

Over 213 complete windows the control scored 309.12 and the three trials scored 308.30, 308.69 and 308.94. The respective counts of large losses were 45, 35 and zero. All three approaches improved only three of six dates on both main horizons. Travel improved the earlier three-date average from 346.78 to 344.67 and hurt the transfer average from 261.44 to 262.25. Average signed error changed from -46.13 to -42.56. Negative values requiring clipping fell from 218 to 199.

Travel reduced Collinsville from 1,147.69 to 1,135.22 over the full windows. It still lost to QUAL by 508 µS/cm on October 18 and 72 on November 2. Full-window Rio Vista errors rose from 79.65 to 80.99 and Emmaton from 529.54 to 531.08. The five-day Jersey Point average rose from 158.21 to 160.51.

All three combinations retained 17 of 21 five-day and 19 of 21 full-window wins over QUAL. On the 15 less ambiguous positions, travel lowered full-window error from 486.60 to 482.98 against 616.17 for QUAL. Across days 6 to 14 mean error fell from 330.56 to 330.20 with travel, but 41 station starts deteriorated by over 5%.

## Physics

A moving average changes as a front passes but also as the tidal range and freshwater input change. Treating every change as permanent replacement can remove an adjustment even if the same water returns.

## Prediction

A smaller overall error masks many substantial losses. The original dates were reused and the hydraulic paths can include later forcing.

## Decision

Reject all three as replacements. Keep the control and test the independent question of timing across repeated tides.

## Limitations

A changing modeled concentration is a proxy for replacement, not direct evidence of water age. Conditional replays use full modeled paths and previously examined dates. No alteration to the physical solver or issued forecasts.

## Reproduction

Run the included commands with the phase reference. Nine synthetic checks and 45 combined checks passed. Two prediction runs produced identical locks before scoring. The paired scores and daily controls reproduced.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The short synthetic series caught an out-of-range diagnostic. Fixed the reporting index before preparing any archives. All three alternatives used the original procedure.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-front-memory-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-front-memory-20261230.json)
