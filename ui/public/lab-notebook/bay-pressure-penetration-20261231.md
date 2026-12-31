# Can wind and stratification direct heat to the right depth?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-penetration-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Spreading the original heat according to wind and water density helped the eastern temperature profile. It improved the upper group of the deep San Pablo corridor but worsened the bottom group.

## Question

Can a depth-aware heat calculation retain gains in shallow water and avoid increasing the discrepancy in the deep San Pablo channel?

## Method

Start each run with the original four temperature and salt groups. Calculate their densities and the wind at the first forecast time. Compare a wind-driven entrainment estimate with the energy needed to mix successively deeper parts of the column.

Preserve the heat input under both distributions. Test a separate source that changes as water moves and its surface temperature changes. Check every method with and without an estimated solar input. Compare each layer with the same depth in the source forecast.

## Measured

Temperature differences for each column, its upper and lower groups and its complete profile, together with conserved heat and salt.

## Results

After twelve hours, wind-driven entrainment reduced the deep San Pablo upper-group discrepancy from 0.179 to 0.124°C. Its bottom-group discrepancy rose from 0.147 to 0.201°C. The mean starting density difference was just 0.011 kg/m³. In these weakly stratified conditions the wind methods deposited nearly equal amounts in all four groups.

The eastern survey corridor had a modeled density difference of 0.763 kg/m³. Entrainment reduced the temperature discrepancy through the profile from 0.097 to 0.062°C. A surface-only source improved the eastern depth mean while worsening its profile.

Allowing thermal losses to respond to the moving water reduced the shallow San Pablo depth-mean discrepancy from 0.425 to 0.115°C. In the deep core the discrepancy grew from 0.124 to 0.145°C.

Adding estimated sunlight improved the twelve-hour deep-core entrainment result, but worsened the shallow result. In the last four hours the thermal response with estimated solar heat lost to unheated transfer in every tested mask.

The original unheated and salt controls were unchanged. Two runs matched byte for byte. Eleven small tests and checks on the six controls passed.

## Physics

A depth mean can improve while the lower layer loses accuracy. Wind-based distribution alone did not protect the weakly stratified deep core.

## Prediction

No independent forecasts or gauges were scored.

## Decision

Retain the existing forecast. Seek time-resolved forcing and vertical measurements through the channel and flats before considering a depth-dependent correction.

## Limitations

The original forecast provided currents, initial wind and thermal reference fields. Wind height was unavailable. We used a 10 m proxy. These results do not establish accuracy against observed depth profiles.

Only the first forecast heat and wind were available. Vertical water transfer, exterior water and turbulent exchange remain uncertain.

## Reproduction

Use the files and commands in the study guide and both earlier numerical controls. The offline verifier checks the profile and heat budgets.

## Record history

- 2026-12-31 · Registered wind-driven penetration and a separate thermal feedback test at 2026-12-31T11:52:39+00:00.
- 2026-12-31 · Completed the depth and heat-response tests at 2026-12-31T11:58:48+00:00. Preserved the deep losses and source assumptions. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-penetration-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-pressure-penetration-20261231.json)
