# Can a single fixed three-inlet survey reproduce both seasons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heldout-channels-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Both independent water-level tests supported the three-inlet profiles. Splitting the same profiles into shorter sections preserved the gain.

## Question

The earlier channel test passed October but lacked a usable April station. Does the same fixed survey survive independent comparisons and perturbations to interval size?

## Method

Freeze both candidate configurations without choosing between them. The moving-shoreline treatment uses the original 200 m grid, 3 m momentum cutoff and revised physical gate dimensions. The three-inlet trial uses the existing fully active branch profiles, the same dimensions and the original pressure multiplier. Use the prior exact bisection only to check hydraulic spacing on that profile set. Use the unchanged original native model, the original network with only the physical spans changed, and carrying the measured exterior inland as controls.

Score exact 10-minute pairs with all three interior gauges. Separate the complete RWS adapter panel from explicit quality 00 at both instruments. Require fixed UTC+1 RWS timestamps in cm NAP at the original sites. Drop numeric sentinels rejected by the adapter, never interpolate a target, retain all codes and first-reported positions. Start all hydraulics with measured outside levels. Withhold a test if the exterior has a gap exceeding 30 minutes, either endpoint is absent or the first 48 hours are incomplete. Only those measured exterior levels drive the model. Initialize 48 hours before the 14 scored days. Include the final reading once on day fourteen.

Compare all stations, incoming and outgoing stage changes, each day and the mean of the three station RMS errors without demeaning. Repeat the paired and strict comparisons at 300 and 150 seconds and omit each individual day and three consecutive days in turn. The common clocks and observations remain fixed across all calculations. Record positive storage, gate work, closure count and timing and integrated volume. Report simulated velocity extremes alongside levels. The surface treatment’s prior speed sensitivity remains a separate limitation regardless of the stage results.

## Measured

Both windows must pass both quality panels and both time steps separately, with at least 90 percent site support, at least one percent reduction in the equally weighted three-station RMS versus both native controls, no site more than five percent worse than either and lower aggregate error than carrying the exterior. The two candidate families each face these criteria independently. No fallback dates or proxy stations. Distinguish the main criteria from a sensitivity requiring retention of both native comparisons under every one- and three-day omission.

Require the same closure count and first closed instant as the original model, leakage below 0.01 m³/s while sealed, no negative operator power beyond −1 W, physically positive mobile water or channel sections, and net drift smaller than 0.1 percent of a tidal prism. Step or bisection changes must keep mean RMS within 2 cm and individual RMS within 5 cm. No operational promotion. Current or salinity readiness cannot follow from water levels.

## Results

Against the unchanged Sturgeon controls, mean station RMS fell from 54.63 to 13.91 cm in May 2023 and 51.26 to 13.02 cm in August 2024. Changing only the opening geometry left 51.77 and 48.45 cm.

At the western inside gauge, the three-channel result reached 9.66 and 9.42 cm. At the eastern station it still missed by 21.13 and 20.20 cm. The moving flats gave 12.02 and 13.02 cm at that station.

Both spatial spacings met the three-gauge criteria at 300 s and 150 s, with direct and strict readings and every one- or three-day omission.

## Physics

The observed improvement supports distributed wave propagation and storage. The evidence cannot determine which cross section is correct in isolation or establish the response to closure.

## Prediction

Both candidate layouts were fixed before reading the gauges. Modeled levels condition on observed water outside the barrier and do not predict that boundary.

## Decision

Preserve the three-inlet profile as an independent research comparator. Leave the operating model unchanged.

## Limitations

Known exterior forcing throughout fourteen days tests transmission only. Current extremes, replacement gate laws, floods, dry regimes and operational timing require separate validation. Measurements and the 2019 bed can refer to different conditions.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the three-inlet profile as an independent research comparator. Leave the operating model unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heldout-channels-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heldout-channels-20261229.json)
