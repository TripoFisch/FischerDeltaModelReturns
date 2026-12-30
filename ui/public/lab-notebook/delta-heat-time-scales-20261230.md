# Did incoming heat change daily averages or faster temperature swings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-time-scales-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Almost all the improvement at Rio Vista came from getting the average temperature closer over a day. At three other sites the incoming heat pushed the average farther from the observations. The faster swings changed little.

## Question

Do the gains at Rio Vista and losses elsewhere lie in the slow component of temperature error?

## Method

Use the same direct replays with later Freeport observations. Break each channel's paired temperatures into 25-hour windows. Keep only complete windows with at least 80 of 100 readings. Split the squared error into the square of the average error and the mean squared variation around it. Verify that the parts add back exactly within numerical tolerance.

Repeat using 24 and 48 hours. Require the mean component to explain at least 80 percent of the sum of the absolute component changes for all three window lengths. Also require the same overall direction across lengths and on dropping each start from the 25-hour comparison.

## Measured

The 25-hour comparison retained 47,588 of 50,345 paired observations. Partial windows and gaps excluded 2,757 quarters. At 24 and 48 hours, 45,928 and 42,140 remained. Mean square error is measured in degrees Celsius squared. Changes smaller than 0.00001°C in root mean square error count as ties.

## Results

At Rio Vista 97.7 percent of the combined station estimate's gain was in the window means. Its mean square fell from 0.2210 to 0.1684°C². Five starts improved and two tied. The solver alone improved on four with two ties and one loss. The mean component accounted for 97.5 percent of its change.

At HOL, OH4 and TRN the combined estimate worsened. The mean component accounted for 98.5, 99.7 and 96.0 percent of the change, respectively. All four sites met the robustness tests. Neither BDL nor MAL met them.

The replay that kept the variation within each day produced the same pattern of robust sites. It did not resolve the mismatch between Rio Vista and the other branches.

## Physics

The incoming daily heat appears to influence the slow background temperature in the wrong direction in several branches. Faster thermal oscillations account for little of that effect.

## Prediction

The decomposition diagnoses the measured-input replays only.

## Decision

Check the mixture of source waters and the daily heat entering other branches before adjusting short-period temperature cycles.

## Limitations

This follow-up was designed after the direct-replay totals were known. The calculations use later measured water temperature, so none is a new forecast. Changing window length also changes which observations qualify.

The calculation isolates changes in the average. It cannot establish whether transport, upstream release, heat exchange, lateral storage or instrument placement caused them.

## Reproduction

Run review_intervals.py to recheck component sums, support, site averages and the sensitivity to leaving out each start. README.md gives the full private replay steps.

## Record history

- 2026-12-30 · Registered a follow-up on the timescales of error after seeing direct-replay totals and before measuring its components.
- 2026-12-30 · Four sites showed a robust response dominated by mean temperatures. Only Rio Vista benefited.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-time-scales-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-time-scales-20261230.json)
