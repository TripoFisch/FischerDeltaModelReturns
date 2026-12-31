# Which water-level gains survive a fixed gauge offset?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-stage-offsets-20261231.html) · Forecast scoring · 2026-12-31 · completed

The linked network reduced water-level variation errors at ten of ten later gauges. Against the unadjusted readings it improved eight. An earlier correction gave gains at all seven eligible gauges, with one loss when the November 19 start was omitted.

## Question

Does a better tidal shape also reduce the unadjusted water-level difference and improve a comparison using only earlier offsets?

## Method

Use only the archived summary tables from six previously studied launches. Check dates, positions, observation counts and the exact original errors. Recover unadjusted mean-square error two ways from the signed residual and centered scores.

At each gauge freeze a correction on the first two complete launches before evaluating the four later ones. Compare applying the original Sturgeon correction to every model with giving each model its own correction. For a separate second-week check, use only the first week of that launch to set the correction.

Retain every earlier convention, repeat with each later date omitted and examine all seven proposed placements at both sloughs. Count each gauge once. Report the hydraulic tests and the conditional river-supply changes separately.

## Measured

Signed model-minus-gauge stage, root mean square error in metres and changes at matched gauges. Report station medians, earlier correction eligibility, sensitivity to timing and position, and station wins and losses.

## Results

Ten gauges supplied 45,015 later water-level pairs. Seven gauges had both earlier launches for training and supplied 34,329 later pairs. At those seven the original median station RMS error was 17.46 cm untouched, 11.01 cm after removing the launch mean and 15.89 cm with the shared earlier correction.

DSM2 gave 17.49, 11.02 and 15.90 cm under the same three conventions. Sturgeon was lower at five, four and three of the seven gauges respectively. The median scores were separated by less than 0.03 cm.

With the shared earlier correction the Prospect split gave 15.31 cm and the linked network 14.26 cm. Both improved all seven later gauges against the two original controls. Omitting November 19 left the split ahead of Sturgeon at all seven and the linked case ahead at six. Freeport then rose from 8.92 to 9.61 cm with the linked network.

The linked case lost unadjusted accuracy at Freeport and Sutter. At all seven proposed Sutter positions the unadjusted error rose by 0.14 to 0.19 cm while the error with the shared earlier correction fell by 1.49 to 1.52 cm. The earlier signed offsets at Freeport and Ryer Ferry were −29.84 and −1.36 metres. Both require vertical reference checks.

Using the first week's control offset on week two gave medians of 12.38 cm for both original models, 10.14 cm for the split and 9.07 cm for the linked network. This requires a mid-forecast update. Each of the three supply changes improved all seven full-launch scores with an earlier offset, then worsened every one when November 19 was omitted.

## Physics

A solver can reproduce the tidal variation better while shifting the entire water surface. A fixed earlier correction preserves later shifts, including changes in the river supply and gauge reference. The full-launch average hides those shifts.

## Prediction

The hydraulic experiments show a real improvement in the scored tidal shape on these development dates. Neither the elevation reference nor the time when these measurements became available is certified. No absolute live forecast result or reliable lead over DSM2 follows.

## Decision

Keep the operation unchanged. Report tidal shape separately from absolute stage and verify the elevation reference before scoring absolute levels. Freeze any correction using independently dated earlier measurements before a new launch. The flow failures still stand.

## Limitations

The source moments retain paired counts and the original observation masks through the underlying study. They cannot prove which readings had arrived at launch or reproduce the exact public display.

The six development windows have already been inspected. Counts differ by site. Multiple positions and quarter-hour readings are dependent. River-supply substitutions do not constitute matched-input tests against DSM2.

## Reproduction

Run verify_offsets.py in the study directory using Python 3.11 or newer. It recovers the stored results and checks 12,180 RMS values independently. The registered inputs and seven scoring rules are described in reproduction.md.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the operation unchanged. Report tidal shape separately from absolute stage and verify the elevation reference before scoring absolute levels. Freeze any correction using independently dated earlier measurements before a new launch. The flow failures still stand.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-stage-offsets-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-stage-offsets-20261231.json)
