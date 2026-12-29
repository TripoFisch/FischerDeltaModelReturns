# How closely do the two Delta outflow accounts track a four-gauge sum?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/outlet-gauges-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Zero approved-only days survived. Every Dutch Slough discharge was labeled provisional, including the nominally clean records.

## Question

Flow at Freeport alone was a poor substitute. The DTO estimate also disagreed with revised Dayflow. Compare both on matched days to a separately filtered sum of four USGS acoustic discharge records.

## Method

Use Sacramento River at Rio Vista 11455420, Threemile Slough near Rio Vista 11337080, San Joaquin River at Jersey Point 11337190 and Dutch Slough below Jersey Island Road 11313433. Add all four with the signs reported by USGS, following the four-station calculation documented in the February 2022 State Water Board report. Confirm verified identifiers, units, UTC quarter-hour alignment, status and matching data hashes. Retain signed reverse flows. Primary input is every approved finite discharge, excluding conflicting duplicates and recording all flags. Repeat excluding any qualifier. Actual Godin-filtered agency releases may differ. No inference of provider mistakes from individual comparisons.

Reconstruct a low-pass exchange estimate with complete 15-minute data using successive equal 24, 24 and 25 hour averages. Apply the exact centred equivalent convolution, preserving the half-sample shift and averaging the resulting quarter-hour estimates per day. Repeat on fixed standard and civil Pacific days. Require all four gauges at every input instant, no interpolation. Also compare an unfiltered daily mean on the same complete dates. Record gaps and how much time after a reporting day the centred estimate requires. Treat the centred filter as an evaluation target only. Check preservation of constants, an impulse and suppression of solar and lunar periods before the field comparison.

Compare both the historical Dayflow and CDEC DTO values on aligned reporting days. Include previous and next DTO labels as sensitivity only with common support. No retiming by fit. Score signed and absolute mean difference, RMS, sign disagreement, relative mean absolute difference, paired wins and loss sizes. Preserve low and high quartiles of the filtered exchange. Compare seven-day and fourteen-day complete rolling averages and nonoverlapping subsets. Keep signed, all-day results and count unavailable panels. Use no revised transfer as a real-time forecast.

## Measured

No averaging-series interchange unless both clocks and both qualifier policies independently supply at least 60 complete daily pairs, with under ten percent discrepancy relative to mean absolute measured exchange and no wrong directions overall and in both flow quartiles. Report any lower-support cases as exploratory. Preserve the three-calendar accounting failure independently.

## Results

USGS station identities, signed discharges, units, all 24 source checksums and the 15-minute clocks were verified. The approved-only archive supplied 21,420 values at Rio Vista, 24,865 at Threemile and 24,855 at Jersey Point before excluding estimates. Dutch Slough supplied none.

The three moving averages give a 290-point symmetric kernel centered at 144.5 intervals. A completed daily target needs observations through 36 hours after that day ends. Constant, impulse, phase and missing-value tests passed.

The reporting step stopped before writing its strict JSON summary because the Dutch Slough mean was unavailable. A separate status audit reproduced the unsupported case and recorded null. There were zero scored four-gauge dates under either qualifier rule or clock.

## Physics

The four signed flows describe a physical section proxy. The archival grade prevents an approved-only test of that quantity.

## Prediction

No forecast tested. An empty comparison supplies no evidence of model error.

## Decision

Preserve the failed primary check. Permit a separately registered provisional sensitivity with equipment and estimate flags exposed.

## Limitations

Each meter infers section discharge from measured velocity and a rating. The sum includes tidal storage and effects omitted by the water accounts. Derived values are a four-gauge proxy and cannot independently validate their own contributing meters. No claim of official NDO reproduction or exact uncertainty.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the failed primary check. Permit a separately registered provisional sensitivity with equipment and estimate flags exposed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/outlet-gauges-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/outlet-gauges-20261229.json)
