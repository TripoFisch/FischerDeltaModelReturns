# Should the completed barrier pay its head loss twice?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/zeeland-effective-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The 1991 evaluation calls 17,550 m² an effective opening. Applying it directly reduced the lunar-tide error further, but the continuous storm response became worse.

## Question

Can the historical effective opening account for the remaining entrance delay without changing a channel or fitting a discharge coefficient?

## Method

The 1991 Rijkswaterstaat account Veilig Getij, part I, section 3.1 and figures 3.2 to 3.4, defines the 17,550 m² effective opening as the actual opening times its discharge coefficient. Contrast that reported value used once against the 17,600 m² approximate design opening at the prior 0.82 multiplier. Keep 62 spans at 39.5 m and the +1 m beam. Apply 17,550 m² at reference level, the measured width for level changes and unit coefficient in the comparison. It is a separate convention, not a claim of the exact product at every water level.

Repeat the three pressure solutions on the 100 and 200 m grids at this effective opening, unchanged harmonic amplitude, direction and friction including the original storage-based reference convention. Compare lag, gain, power and complex residual with the earlier pressure runs. Use 880 million m³ for the older reported post-project tidal prism as context only. A 1.4 m sinusoidal response on a 2019 survey cannot reproduce an earlier mean prism by definition.

Run the native time-domain solver for the unchanged axis and the surveyed all-interval eastern channel with that effective opening. Extend the same fixed aperture as a third case for the surveyed branch and storage protocols. Keep both original gates and the 17,600 m² geometry with original 0.82 multiplier in the comparison. Verify unit-coefficient, width and higher-side opening assumptions separately.

Use only the authorized development records. The primary comparisons are the fully forced 10 days 17 hours and 60 hours of Storm Pia, each using exact common ten-minute observations at Roompot Binnen, Stavenisse and Marollegat. The exterior Roompot level is the only measured input. Compare against the same component, the previous physical aperture at unchanged coefficient and copying the exterior to all sites. Repeat the original common-clock calendar as an initialization warning. Propagate unsupported coverage, raw and exact code 00 paired screens and any failures. No measurement-based adjustment of phase, level or magnitudes. Keep the external time series unmodified on the quality subset.

Compare station RMS error, signed and centered error, largest stage and its timing, M2 gain and phase, separate signs of exterior stage change, closure, and integrated volume checks. Require zero operational gate changes except the named tests. Compare at five minutes and halve the step for serious candidates. Use the same three stations throughout, no spin-up relief for storm, and score fixed closure intervals separately.

## Measured

Withhold any new operational selection. To consider one candidate on the fresh dates, require at least 90 percent paired data, at least 1 percent lower mean RMS on each fully supported development period, no more than 5 percent station regression and no mean loss to carrying the exterior. Retain those safeguards at half step and on the 00 panel. Keep the incomplete period visible. Require one closure during Pia, none during ordinary tides, less than 0.01 m³/s leakage when fully sealed, no adverse pressure work worse than 1 W and net storage drift below 0.1 percent of a representative tidal prism. Explain conflicts with the older incomplete comparison if present. Retain all weaknesses, and do not promote any correction on these cases alone.

Require the harmonic solution to pass the previously registered convergence gates. Keep failures visible. The earlier stage scores and the 2D result at the old multiplier are known and these are exploratory tests. Do not use published tidal volumes or measured stage errors to adjust the opening.

## Results

At 100 m spacing the single-frequency error averaged 2.88 cm with that effective area. At the reconstructed physical dimensions with an additional multiplier it was 14.99 cm.

The three-inlet network moved approximately 860 million m³ per scored half cycle using the effective area, compared with 815 million m³ using the physical opening and current coefficient.

With the same trigger, the network improved ordinary stages from 14.00 to 6.16 cm but increased storm error from 30.89 to 34.74 cm. A bank gauge exceeded the allowed regression.

## Physics

An aperture already defined by contraction should not be contracted twice. Translating a historical effective area into a current gate law still requires independent hydraulic evidence.

## Prediction

A large single-frequency gain coincided with worse response to storm closure.

## Decision

Keep the historical definition as a control and reject a blanket enlargement. Separate warning timing from aperture.

## Limitations

The effective opening in the historical report may use different reference gauges and datum conventions. An effective value near the physical width multiplied by the mean depth does not uniquely identify its discharge coefficient.

These are measured-boundary hydrodynamic replays. Full real-time issue support and operational validation are separate questions. A 2019 survey and point gauges can differ in geometry, spatial support and surveyed period.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the historical definition as a control and reject a blanket enlargement. Separate warning timing from aperture.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/zeeland-effective-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/zeeland-effective-20261229.json)
