# Should the local heat estimate change as the forecast unfolds?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-column-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Letting the estimated water temperature evolve during the forecast did not improve the simpler 0.547°C result. Keeping the extra heat constant beat holding on five starts but beat the older weather disagreement forecast on only two.

## Question

Does a moving estimate of heating as the water changes temperature improve on a single seven-day signal?

## Method

Start a separate water column at the last 25-hour measured mean and the estimated section depth. At each forecast quarter hour use its current temperature and the archived weather to recalculate heat exchange. Use the resulting daily heat balance to update the weighting between the earlier point forecasts.

Compare three assumptions about the extra heat inferred before issue. Keep it constant, reduce it in proportion to the original water remaining or omit it. Check conservation in all three calculations. The separate column changes only the weights used to estimate point temperatures.

## Measured

Use 39 station and start combinations and 50,345 identical measured quarters. Average station root mean square errors for each start, then the seven starts equally. Compare holding and all earlier controls, including the projection at fixed temperature.

## Results

The extra contribution held constant gave 0.575°C. Reducing it as new water arrived gave 0.571°C. Surface heat alone gave 0.561°C. All three were worse than 0.547°C with the simpler fixed-temperature projection.

The constant case improved every site mean relative to the corrected simulation and holding. It beat holding on five of seven starts. The September 3 difference was small, 0.647 versus 0.650°C. It lost in August and on September 18.

Each alternative beat the fixed-temperature projection on only three dates. During the available second week errors were 0.698, 0.692 and 0.679°C respectively, against 0.648°C for the fixed projection. The largest relative energy error in the diagnostic columns was below 1.1 × 10⁻¹⁴.

## Physics

Recalculating exchange as the water warms is physically plausible. Here its effect on the point forecast is mediated through a heating indicator and a second weighting rule. Good heat conservation in the column does not validate that link.

## Prediction

The extra calculation passed the holding comparison only with constant additional heat. No version passed the stronger forecast comparisons.

## Decision

Do not add the evolving column to the forecast. Test the timing and temperature of incoming water independently before extending the estimated extra heat over future days.

## Limitations

These are the same seven retrospective starts and the last day is incomplete. They give no independent or issue-time proof. The column ignores explicit changes in depth and the separate temperature of incoming water. Its computed heat is not an additional heat input to the main model.

## Reproduction

Run verify_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the column, earlier benchmark requirements and residual alternatives before simulating.
- 2026-12-30 · Completed constant, replacement and zero residual assumptions. Verified closure. No candidate passed the earlier forecast tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-column-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-column-20261230.json)
