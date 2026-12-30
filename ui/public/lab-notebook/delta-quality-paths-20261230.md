# What reaches a temperature or mud sensor inside a long channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-quality-paths-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Moving the comparison to the gauge explained very little of the error. Sediment estimates improved slightly. Temperature did not.

## Question

Can the representation of a sensor or forcing account for discrepancies between Delta measurements and the two experimental layers?

## Method

Hold water, input vectors and transport constant. Compare the time-aligned volume average with the finite-volume cell containing each station and linear interpolation between neighboring cell centers. Use the published distance along the channel, respecting flow orientation. Do not extrapolate beyond endpoint cells.

## Measured

Reproduce the local 2.1.4 research checkpoint at the November 19 origin. Retain hydrographic identifiers, receipts and water digests. Report paired errors separately by quantity, station and period against matched observations, with persistence where supported.

## Results

The November 19 control reproduced all original channel and storage values at the published times. We compared the channel average, the finite-volume cell containing the gauge and an interpolation between cell centres.

For 4,624 turbidity measurements, the mean of the five station root mean square errors fell from 4.366 to 4.346 mg/L with interpolation. The first seven days went from 4.578 to 4.561 and the remaining hours from 3.403 to 3.381. The largest late loss was 0.24% at Old River.

Across 6,571 thermometer matches the channel average scored 2.047 °C, the containing cell 2.055 °C and interpolation 2.055 °C. The containing cell was worse by 9.3% at Rio Vista in the second interval.

## Physics

Point measurements and volume averages represent different water. Resolving distance along a channel does not resolve lateral or vertical gradients.

## Prediction

The small sediment gain passed the first split. Neither temperature location improved the first interval over the control.

## Decision

Keep temperature and the comparison history on channel means. Verify the sediment point calculation at more origins before using it in scores.

## Limitations

Station coordinates and configured channel distances are uncertain. Sediment concentrations here come from converting turbidity.

Retrospective hydraulic inputs and later measurement retrievals limit this to development testing. No reserved forecast period was opened.

## Reproduction

Start with the development bundle and the separate verification archive. The attached replay instructions specify the commands, origin times, filters and summary files.

## Record history

- 2026-12-30 · Registered before comparing predictions with station observations.
- 2026-12-30 · Completed the registered comparison and recorded the results. Keep temperature and the comparison history on channel means. Verify the sediment point calculation at more origins before using it in scores.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-quality-paths-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-quality-paths-20261230.json)
