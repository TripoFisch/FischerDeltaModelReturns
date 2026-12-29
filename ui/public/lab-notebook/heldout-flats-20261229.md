# Can moving storage reproduce three interior tides on two later dates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heldout-flats-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A surveyed moving-flat model brought the mean inner water-level error from roughly half a metre to 11 cm on two newly reserved tests.

## Question

The first survey-led surface test lacked direct measurements at the eastern gauge. Does the identical treatment improve two new periods with all original stations?

## Method

Freeze both candidate configurations without choosing between them. The moving-shoreline treatment uses the original 200 m grid, 3 m momentum cutoff and revised physical gate dimensions. The three-inlet trial uses the existing fully active branch profiles, the same dimensions and the original pressure multiplier. Use the prior exact bisection only to check hydraulic spacing on that profile set. Use the unchanged original native model, the original network with only the physical spans changed, and carrying the measured exterior inland as controls.

Score exact 10-minute pairs with all three interior gauges. Separate the complete RWS adapter panel from explicit quality 00 at both instruments. Require fixed UTC+1 RWS timestamps in cm NAP at the original sites. Drop numeric sentinels rejected by the adapter, never interpolate a target, retain all codes and first-reported positions. Start all hydraulics with measured outside levels. Withhold a test if the exterior has a gap exceeding 30 minutes, either endpoint is absent or the first 48 hours are incomplete. Only those measured exterior levels drive the model. Initialize 48 hours before the 14 scored days. Include the final reading once on day fourteen.

Compare all stations, incoming and outgoing stage changes, each day and the mean of the three station RMS errors without demeaning. Repeat the paired and strict comparisons at 300 and 150 seconds and omit each individual day and three consecutive days in turn. The common clocks and observations remain fixed across all calculations. Record positive storage, gate work, closure count and timing and integrated volume. Report simulated velocity extremes alongside levels. The surface treatment’s prior speed sensitivity remains a separate limitation regardless of the stage results.

## Measured

Both windows must pass both quality panels and both time steps separately, with at least 90 percent site support, at least one percent reduction in the equally weighted three-station RMS versus both native controls, no site more than five percent worse than either and lower aggregate error than carrying the exterior. The two candidate families each face these criteria independently. No fallback dates or proxy stations. Distinguish the main criteria from a sensitivity requiring retention of both native comparisons under every one- and three-day omission.

Require the same closure count and first closed instant as the original model, leakage below 0.01 m³/s while sealed, no negative operator power beyond −1 W, physically positive mobile water or channel sections, and net drift smaller than 0.1 percent of a tidal prism. Step or bisection changes must keep mean RMS within 2 cm and individual RMS within 5 cm. No operational promotion. Current or salinity readiness cannot follow from water levels.

## Results

After 48 hours of initialization, all three stations had 2,017 matched ten-minute levels in both 14-day replays. The mean RMS in May 2023 went from 54.63 cm for the original model to 51.77 cm with physical spans alone and 11.02 cm with the two-dimensional mobile core and flats. In August 2024 the corresponding values were 51.26, 48.45 and 10.81 cm.

Marollegat was the largest original miss. Its 112.03 and 106.31 cm errors fell to 12.02 and 13.02 cm. Both periods passed the code-00 comparison, shorter step and every omitted one- or three-day block.

Neither period closed the barrier. Peak modeled speeds were about 5.05 m/s at 200 m spacing. The earlier high speeds at finer resolution still require diagnosis.

## Physics

Independent observed stage supports the combined geometry, momentum and volume treatment. No matched field current, observed closure or storm surge was tested here.

## Prediction

The measured exterior drives all fourteen days. These are hydraulic replays and cannot establish forecast skill.

## Decision

Retain this candidate for research on water-level propagation. Do not promote its currents, closure behavior or forecast performance.

## Limitations

Known exterior forcing throughout fourteen days tests transmission only. Current extremes, replacement gate laws, floods, dry regimes and operational timing require separate validation. Measurements and the 2019 bed can refer to different conditions.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain this candidate for research on water-level propagation. Do not promote its currents, closure behavior or forecast performance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heldout-flats-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heldout-flats-20261229.json)
