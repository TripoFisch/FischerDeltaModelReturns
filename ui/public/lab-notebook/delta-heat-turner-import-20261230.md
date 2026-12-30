# Do observed currents bring the expected river temperature changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-import-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Replacing some Turner water with the simultaneous river temperature was worse than holding the local reading in every period.

## Question

Do inflowing currents at Turner precede a change toward the measured temperature at Rough and Ready Island?

## Method

Use the reported and modeled Turner discharge separately. When water enters from the river, estimate replacement over one hour from that discharge and channel volume. Compare the predicted temperature change with the next observed value.

Check the sign association away from small velocities, retaining only agreeing velocity and discharge signs in that subset. Subtract warming at Holland Cut as a separate retrospective comparison.

## Measured

Use nonoverlapping hourly starts in each of seven open histories with identical valid Turner and Rough and Ready Island readings. Keep overlapping quarter-hour comparisons separate.

## Results

Mean one-hour root mean square error was 0.28934°C using measured discharge, 0.35365°C using modeled discharge and 0.10469°C holding. Neither replacement estimate beat holding on any start.

In the October rise there were 69 nonoverlapping verified hours. The corresponding errors were 0.121, 0.225 and 0.061°C.

## Physics

The Turner branch points toward its junction with the San Joaquin. Negative discharge could bring main-river water into the cut. Rough and Ready Island is a river proxy, not a thermometer at the junction.

## Prediction

Holding was better under the tested conditions.

## Decision

Reject direct thermal replacement. Test whether returning parcels or departures from recent local temperatures are more informative.

## Limitations

Rough and Ready Island is a main river proxy. Neither its temperature nor the modeled channel volume establishes the heat entering at the mouth. These are historical comparisons.

## Reproduction

Run review_velocity.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Direct thermal replacement failed even when supplied with the reported current.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-import-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-import-20261230.json)
