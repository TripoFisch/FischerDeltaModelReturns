# Does the temperature signal arrive by air or by irrigation drains?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-switch-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Surface heat exchange explained most of the temperature change. Switching only the drainage temperature helped slightly, from 1.032 to 1.025°C. The bigger surface change improved average error but hurt Rio Vista.

## Question

When forecast weather changes both the surface heat and drainage inputs, which path matters at thermometers?

## Method

Hold river and marine boundary temperatures, bathymetry and transport fixed. Cross the forecast surface and drainage inputs independently.

## Measured

Paired water temperature errors, interaction, atmospheric and drainage contributions at six sites and seven starts.

## Results

At 50,954 matched readings, equal-station then equal-start root mean square error was 1.032°C for the fallback, 0.870 with both changes, 0.872 with the surface change alone and 1.025 with the drainage change alone. Each alternative improved five starts and remained ahead after removing any one. The surface alternative increased mean Rio Vista error by 5.71% and the full change by 6.52%. The largest drainage-only regression was 0.32% at Beldon Landing.

Averaging both orders of changing the inputs, the absolute contributions were 0.414°C at the surface and 0.019°C through drainage. Mean absolute interaction was 0.00068°C. Surface exchange had a larger influence in both regions on every start. The change reached 362 assigned ports. All other inflows and the initial water temperatures matched.

On September 18 the surface contribution averaged 0.421°C in the west and 0.467°C in the east, against 0.021 and 0.036 through drainage. The opposite changes in accuracy in the two regions cannot be explained by drainage alone.

At 50,345 readings with a previous value, holding scored 0.847°C, the fallback 1.015, both changes 0.871, surface alone 0.871 and drainage alone 1.010. In week two, surface alone beat holding 0.874 to 0.965°C. All control and warmup hashes or arrays matched. All 28 heat budgets closed within 3.7 parts per billion.

## Physics

Forecast air temperature changes the surface flux and the proxy for water returning from fields. In this model the first pathway is much larger at the sampled stations. The smaller drainage response remains physically separate.

## Prediction

The drainage-only change met the fallback screening rules but trailed holding. The larger surface gain exceeded the Rio Vista regression threshold. The week-two gain does not erase weaker performance at shorter leads.

## Decision

Prioritize spatial checks of the surface forcing and test the small drainage effect independently on later dates. Keep the present defaults.

## Limitations

The four comparisons use the same underlying seven historical water histories. Actual drainage temperatures were unavailable. Only the change due to these two weather treatments was isolated.

The gauge sample is incomplete at some starts and the initial thermometers were retrieved later. No result is presented as an archived Sturgeon forecast.

## Reproduction

Rebuild the fallback and the local weekly humidity and cloud forecast from the previous weather trials. Use switch.py to calculate all four combinations, then cross.py with the separate verification database. The audit checks earlier paired errors and the identity between the summed effects and the change in signed error.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Prioritize spatial checks of the surface forcing and test the small drainage effect independently on later dates. Keep the present defaults.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-switch-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-switch-20261230.json)
