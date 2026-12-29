# Can shallow flats hold only the water they actually contain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/zeeland-wet-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The survey-led moving shoreline reduced ordinary stage error from 54.20 to 11.17 cm and storm error from 49.14 to 31.36 cm in known periods. Interior velocity extremes stayed unresolved.

## Question

Does stage-dependent storage on shallow flats repair a fixed-depth linear tide without losing the observed propagation?

## Method

Keep permanently submerged channel cells as a two-dimensional momentum graph. Take the largest connected component deeper than 3 m and assign each mobile parcel one face flow. Assign the full connected set of beds below +3 m to its nearest submerged owner along surveyed water paths. Keep the same exclusion of pockets as the branch study. Use a cumulative volume curve directly integrated at every 0.10 m level. Account for the sea-level-dependent motion of the shore by updating that volume at every step. Shallow flats store and release water without carrying independent horizontal momentum.

Freeze the exact pressure solver and time integration before looking at scores. Compare the complete-field linear reference and the measured active network with the same fixed monthly-tide drag procedure. Include the same three barrier alternatives. Use current, opening and effective controls, the two exact fully supported calendars and the old incomplete exterior. Test 200 m then 100 m resolution for the serious candidates. Report any negative storage, dried momentum paths, excessive iteration residuals, gate conflicts, or convergence failures. Apply a 4 m core as an independent representation sensitivity. Do not tune the bed elevation cutoff on measured stages.

Use only the authorized development records. The primary comparisons are the fully forced 10 days 17 hours and 60 hours of Storm Pia, each using exact common ten-minute observations at Roompot Binnen, Stavenisse and Marollegat. The exterior Roompot level is the only measured input. Compare against the same component, the previous physical aperture at unchanged coefficient and copying the exterior to all sites. Repeat the original common-clock calendar as an initialization warning. Propagate unsupported coverage, raw and exact code 00 paired screens and any failures. No measurement-based adjustment of phase, level or magnitudes. Keep the external time series unmodified on the quality subset.

Compare station RMS error, signed and centered error, largest stage and its timing, M2 gain and phase, separate signs of exterior stage change, closure, and integrated volume checks. Require zero operational gate changes except the named tests. Compare at five minutes and halve the step for serious candidates. Use the same three stations throughout, no spin-up relief for storm, and score fixed closure intervals separately.

## Measured

Withhold any new operational selection. To consider one candidate on the fresh dates, require at least 90 percent paired data, at least 1 percent lower mean RMS on each fully supported development period, no more than 5 percent station regression and no mean loss to carrying the exterior. Retain those safeguards at half step and on the 00 panel. Keep the incomplete period visible. Require one closure during Pia, none during ordinary tides, less than 0.01 m³/s leakage when fully sealed, no adverse pressure work worse than 1 W and net storage drift below 0.1 percent of a representative tidal prism. Explain conflicts with the older incomplete comparison if present. Retain all weaknesses, and do not promote any correction on these cases alone.

Enforce the independent mesh and selection checks for the full surface series as registered in the earlier surface and route plans. The 3 m model is primary. A 4 m sensitivity is outside selection, even when it fits better. Do not use the reserved windows until the source and candidate are locked.

## Results

The 200 m grid included 5,520 mobile cells deeper than 3 m. Attached flats stored a variable volume. All three gauges remained over the mobile portion. No mobile cell dried in the selected development tests.

The 100 m repeat produced 10.43 and 31.49 cm. Across both time steps the mean changed by at most 0.74 cm and each station by at most 1.04 cm. An alternative 4 m cutoff gave 11.92 and 31.20 cm at 200 m.

During ordinary tides the fastest internal face rose from 5.10 to 10.08 m/s when spacing halved. An effective opening yielding 4.96 cm in ordinary conditions worsened one storm station by 13.91%.

The acceleration check agreed with the independent storage iteration to within 0.000000037 m across stations.

## Physics

The selected water-level calculation meets development volume and mesh criteria. Its current extremes are sensitive to spacing.

## Prediction

Measured exterior stages drove the whole replay. No issued forecast or tracer transfer is demonstrated.

## Decision

Freeze the surveyed opening, existing multiplier and 3 m mobile core at 200 m for the reserved gauge test. Investigate local speeds separately before accepting momentum or tracer transport.

## Limitations

Bed elevations and gate cut lines describe the 2019 survey, with uncertain shallow-cell coverage. Pressure is hydrostatic, static conveyance is a reference-state approximation and unresolved flats exchange instantaneously.

These are measured-boundary hydrodynamic replays. Full real-time issue support and operational validation are separate questions. A 2019 survey and point gauges can differ in geometry, spatial support and surveyed period.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Freeze the surveyed opening, existing multiplier and 3 m mobile core at 200 m for the reserved gauge test. Investigate local speeds separately before accepting momentum or tracer transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/zeeland-wet-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/zeeland-wet-20261229.json)
