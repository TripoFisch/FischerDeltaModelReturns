# Where does the eastern estuary lose its tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/zeeland-gaps-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The last reach repeated a single profile twelve times. The interior tide arrived over two hours later at Marollegat than at Stavenisse, versus eleven minutes in the observations.

## Question

Which reaches, pools or sensor positions account for a missed tide farther inland when the same exterior measurement drives every case?

## Method

Before any geometry changes, measure hydraulic width, depth, mean wet area, stored water below NAP and tide-exposed area from the actual built sections and connected pools. Check explicitly which sections were copied from an adjacent station and which used a donor estuary. Compare with published total basin context only where definitions match. Screen for an imbalance caused by storing the same water twice or by forcing it through one small cross section.

Compare the first Roompot sill, Stavenisse and Marollegat using the exact development time series. Decompose observed and modeled stages at the 12.4206 h lunar frequency and, as a sensitivity, jointly estimate lunar and 12 h solar constituents with trend and diurnal components. Compare amplitude, timing and propagation relative to the exterior and each upstream station. Compute the same comparison on the previous unbiased geometry-only gate change. Keep storm peaks separate. Do not fit a datum or timing correction from the residuals.

## Measured

Report all modeled cross-section metrics and their original survey support. Test whether the hydraulic lag concentrates in unsurveyed reaches and persists with the physically supported barrier opening. Treat harmonic decomposition over fewer than 15 days as a diagnostic. Do not judge an issued forecast from a measured boundary.

## Results

Eleven of the twelve installed sections copied the profile at 11,981 m. All have 8,743 m² at mean level. No Western Scheldt fallback was used by the instantiated sections.

A side reservoir of 115 km² is attached to the far end. The nominal final-reach wave travel time of 24.8 minutes neglects the reservoir loading, reflections and friction. The simulated principal lunar lag between these gauges was 134 minutes.

Mean-level water area in this component was 326.61 km², against 313.79 km² from the 2019 survey. The much larger mismatch was storage below reference level, 2.033 versus 2.770 billion m³.

## Physics

The repeated sections and misplaced storage are documented. Their individual contributions to timing are unresolved.

## Prediction

This was an inventory and a historical harmonic diagnostic.

## Decision

Separate path reconstruction from cross-section replacement in follow-up tests.

## Limitations

Survey date, wetted area, floodable area, and full historical basin area have different meanings. A section flag is a clue and does not establish a treatment.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Separate path reconstruction from cross-section replacement in follow-up tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/zeeland-gaps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/zeeland-gaps-20261229.json)
