# Can local hydraulics predict the weak half-cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-mechanism-20261229.html) · Grant Line Canal operations and flow direction · 2026-12-29 · completed

The timing of the nearby tide mattered more than its flow direction.

## Question

Does the tide at the canal look like the nearby tide passed through a one-way opening or like a smooth attenuated wave?

## Method

Compare constant plus linear neighbor discharge with separate slopes on each side of the reference mean, smooth quadratic response and a delayed signed response. Anchor time shifts to training data only. Use the same signed canals, exact overlapping dates and masked gaps. Freeze the fit before the test segment in each available regime. Concurrent reference discharge is withheld from model fitting in the test period but supplied in reconstruction. This cannot establish forecast skill.

## Measured

Use first 14 and last 14 full days within fixed July and November regimes, as available. Require at least 80% paired training and scoring coverage, lower root mean squared error and no additional false or missed turns than the linear response in both regimes and at both reference gauges, plus a second matching year for a transfer claim. Also show an alternative ±15-minute clock and a pure time-harmonic rival. With no verified pump log these mechanisms remain hypotheses.

## Results

Across 12 month scores the mean Bacon Island reconstruction error fell from 62.74 to 38.14 m³/s with a training-only lag. Split slopes alone gave 62.01. Middle River gave 53.25, 38.00 and 52.40 respectively. Each delayed reference reduced error in all 12 months but passed the combined error and turn criteria in nine.

At Bacon Island the selected delay was 60 minutes in July and 75 minutes in November 2026. July error fell from 48.9 to 38.2 m³/s, misses from 57 to 52 and false turns from seven to two. November error fell from 79.6 to 57.5, misses from 26 to 18 and false turns from 21 to 12. Pure tidal harmonics gave 45.0 and 59.0 m³/s.

Leaving one month out gave average gains of 21.86–26.49 m³/s for the Bacon Island delay. Shifting its clock by 15 minutes either way retained the direction. No second year has both July and November.

## Physics

The observed phase difference is consistent with propagation or common forcing. An empirical delay cannot identify the physical travel time.

## Prediction

The point reconstruction improved. Its reference was measured during the test, so this cannot establish forecast accuracy.

## Decision

Retain lagged reference flows for a separate comparison with true advance notice.

## Limitations

The previous Grant Line Canal trial on channel 213 missed 210 of 515 observed reversals. Keep every original signed turn. No production changes, no 2025 or protected periods, no new gauge requests by this study. Use prior public agency documents and existing local archived discharge only. Public references are checked at study time for provenance. Historical dates of actual operations cannot drive a forecast unless the instruction was recorded before issue.

The source time may precede the original delivery time. Revisions and incomplete observations limit interpretation. Exact gate records were unavailable. These are archived diagnostics with no date-matched issued competitor.

## Reproduction

See reproduce.md and the source hashes. The numerical checks used preserved USGS responses. Run report.py on the saved tables for the monthly contrasts.

## Record history

- 2026-12-29 · Registered the question and criteria before inspecting the new results.
- 2026-12-29 · Recorded the historical evidence, comparisons and decision. No production setting changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grant-followup-mechanism-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grant-followup-mechanism-20261229.json)
