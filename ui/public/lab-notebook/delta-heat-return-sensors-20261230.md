# Can existing thermometers measure incoming agricultural returns?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-return-sensors-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

No thermometer in the available archive could be tied to an individual agricultural return before its water mixed with a channel.

## Question

Do any temperature observations belong to a specific receiving drain before mixing?

## Method

Read the model's drainage routing and temperature assignments. Compare the receiving port names with every water-temperature series identifier and check for documented source links. Exclude measurements in the mixed channels.

Sum positive flow at each receiving port every five minutes over each common comparison period and reproduce earlier tracer volumes.

## Measured

The catalog listed 93 temperature series across all its networks, including stations outside the Delta. The model has 362 configured drainage ports. Between 330 and 332 received water on each start.

## Results

Across seven open periods the modeled positive return volume was 347.69 million cubic metres. Zero of that volume had a documented pre-mixing temperature match. There was no valid comparison between a drain thermometer, the daily air approximation and the shallow store.

## Physics

Temperature in the Delta channel combines previous water and new releases. It need not equal the temperature of the incoming drainage.

## Prediction

No direct temperature score can be calculated at these outlets.

## Decision

Seek outlet coordinates, discharge and a thermometer before mixing. Test downstream sensitivity separately.

## Limitations

The catalog has identifiers and units but no complete outlet survey. This result describes the available records only. The modeled volume is neither a measured volume nor an estimate of annual return flow.

## Reproduction

Run review_returns.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Completed the source audit. No station could be verified at an unmixed return.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-return-sensors-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-return-sensors-20261230.json)
