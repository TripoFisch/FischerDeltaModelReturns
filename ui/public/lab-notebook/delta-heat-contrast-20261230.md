# Does a thermometer see a short-lived parcel or a lasting local temperature difference?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-contrast-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

An offset that decays as the channel loses its initial heat reduced error from 0.816 to 0.602°C, improving all seven dates. It still lost to holding on the three earliest starts and missed a stronger prior comparison.

## Question

Can the measured difference between a point and its channel survive replacement of the initial water and improve temperature forecasts?

## Method

Measure each thermometer's difference from its model channel over the 25 hours ending at issue. Require 80 of 100 exact quarter hours and one measurement in the final hour. Blend the last reading into each adjusted prediction over the next 25 hours.

Apply the average offset in proportion to remaining temperature sensitivity from earlier warm and cold perturbations. Compare a constant offset, a repeating daily and tidal offset and the transition alone. Separate squared systematic errors from errors in changing conditions.

## Measured

Use 50,345 measurements at 39 station and date combinations from six Delta thermometers. Average station root mean square errors within each start and give the seven starts equal weight. Check the same observations against holding and an earlier method that gives less weight to predicted changes when two forecasts disagree.

## Results

Mean offsets accounted for 71.8% of the unadjusted mean squared error when each station and date combination counted equally. That share fell to 53.1% after the decaying correction. Squared mean offsets fell from 0.614 to 0.260°C² while the remaining variation fell from 0.241 to 0.229°C².

The corrected weather simulation alone scored 0.816°C. Fading from the last reading scored 0.795°C. A constant offset scored 0.703°C and repeating daily and tidal offsets scored 0.709°C. The decaying offset scored 0.602°C against 0.847°C for holding and 0.580°C for the earlier disagreement method.

The decaying correction improved day one from 0.746 to 0.212°C and days eight onward from 0.837 to 0.735°C. It won all seven starts against the raw simulation and four each against holding and the earlier adjustment. It worsened the September 18 Rio Vista error against the raw simulation by 13.9%.

All 39 scored station histories met the coverage rule. Of 3,875 valid recent measurements, none had documented retrieval by issue.

## Physics

A diminishing offset described these observations better than a fixed local offset or repeated daily and tidal differences. Temperature sensitivity is a useful proxy for how long a discrepancy lasts, with no unique attribution to flow, heat exchange or sensor position.

## Prediction

The weather simulation improved on every start, yet most of the gain over holding came from autumn. The Rio Vista safeguard failed.

## Decision

Keep the decaying estimate for comparison only. Test local heat loss separately from the arrival of new water.

## Limitations

These are archived development starts. Pre-issue measurements were retrieved later. Changing an estimate at a point does not change the energy in a channel.

The sensitivity estimates come from earlier perturbations with different weather. A channel-wide thermal perturbation cannot identify the cause of a local discrepancy. The point sensor may differ from a channel average.

## Reproduction

Run audit.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered initial thermal memory, fixed and cyclic contrasts and references before calculating them.
- 2026-12-30 · Completed both alternative offsets, the transition control and comparisons against holding and prior estimates. Retained research status.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-contrast-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-contrast-20261230.json)
