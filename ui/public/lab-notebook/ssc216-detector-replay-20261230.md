# Are we still losing when judged in the instrument's own units?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-detector-replay-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Comparing the existing model with raw optical instruments gave the same broad tally as converted concentrations. The Holland discrepancy shrank with historical calibration but holding still did better.

## Question

What would the unchanged channel concentrations imply on the original optical scale at each site, and how much would a historical gauge adjustment change the comparison?

## Method

Map concentrations back through the original regional rule. Separately test the historical ratio with the same minimum training and time constraints. Never change an observation or a last reading.

## Measured

Check both raw optical errors against holding, probe out-of-calibration support, calendar delays and issue precedence.

## Results

At Holland the 90-day historical multiplier was 0.514. It reduced raw root mean square errors from 1.71 to 0.77 FNU, 3.98 to 1.89 and 3.41 to 1.31. Holding achieved 0.50, 1.00 and 0.46 respectively.

The last Turner run gave 2.16 FNU original, 2.12 under the ratio and 0.94 holding. No field method supplies a direct score for the issued channel mass on those dates.

The first script stopped when no optical records were available during the October Old River comparison. That condition now produces an explicit zero support result and is covered by a test.

## Physics

At Turner Cut, 3,450 of 3,904 simulated values on matched quarters lay outside the concentration range of the earlier accepted bottles. A reliable adjustment at that scale has little measurement support.

## Prediction

The original inversion beat holding in 3 of 13 paired station-periods on both errors. Holding won 8, with 2 split. The counts stayed the same under each dated ratio scenario. Two model wins at Mallard and eight losses held through the weekly and single-reading stresses.

## Decision

Keep the raw instrument comparison as a separate diagnostic. Retain the model and the ordinary station relationships and investigate why Turner Cut falls outside the historical range.

## Limitations

Reading a sensor is not a measurement of the whole cross-section. The conditional historical ratio was weaker at Turner Cut and is a sensitivity case only.

The historical ratios do not identify which time-varying optical calibration applies today. A result stable across three specific multipliers may still change over the wider continuous stress ranges tested separately.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 17:27 UTC.
- 2026-12-30 · Closed at 17:29 UTC. Keep the raw instrument comparison as a separate diagnostic. Retain the model and the ordinary station relationships and investigate why Turner Cut falls outside the historical range.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-detector-replay-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-detector-replay-20261230.json)
