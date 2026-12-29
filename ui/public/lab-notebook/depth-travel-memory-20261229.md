# Should a level correction persist when tides dominate the station?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-memory-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Tidal variance helped identify a persistent Port Chicago offset. It gave inconsistent results at surrounding stations.

## Question

A fixed prelaunch level shift was strong at Port Chicago but poor outside the seven comparison sites. Can the prior tide distinguish persistent offsets from migrating fronts?

## Method

Measure the prelaunch weekly variance explained by the tied daily and twice-daily tide without fitting a trend. Adjust the variance denominator for a minimum sensor tolerance of 5 µS/cm or three percent of the mean, whichever is larger. Use this bounded fraction to interpolate from the five-day fading correction toward a persistent correction. Hold the fraction fixed after launch. Controls use either endpoint. Compare stronger and weaker persistence with squared and square-root fractions.

Compare against an independent three-cycle agreement measure. Estimate each previous 25-hour level difference from the simulated opening cycle. Reduce each by the same tolerance and retain only the signed contribution shared by all three. Add the shared part as a persistent shift while allowing the remaining shift to die out. Test this alone and weighted by the tidal fraction.

Keep the historical oscillation alone and separately add half the complex astronomical response correction. For a negative control use the reverse of the prelaunch variance fraction. No site names, measured future observations or skill scores determine the weight. Keep fallbacks, earlier hold and DSM2 pairings as before.

## Measured

Require a decrease from the five-day control in the full screen, the other 35 gauges and both DSM2 subsets, checking wins as well as RMS. Test gains against the prior equal harmonic step. Inspect changes greater than five percent and Port Chicago failures, including measurement scale and lead.

## Results

Allowing an initial offset to persist in proportion to prior tidal variance gave 1,445 µS/cm at Port Chicago and 1,450 with the half-step tide adjustment. The comparison with five-day decay was 2,200.

Across all 122 cases the squared fraction with the tidal adjustment scored 353 versus 363 with the tidal adjustment alone. Outside the eight flagged sites it worsened from 279 to 288. The reverse fraction also reduced the full average to 360, weakening a simple causal interpretation.

The squared fraction beat QUAL on 19 of 21 and 13 of 15 strict cases. Requiring three earlier cycles to agree gave 370 across the network and 34 losses over 5% against the five-day method.

## Physics

A regular tidal signal at a concentrated end member can coexist with a persistent mean difference. Tidal variation alone does not distinguish it from a moving salt front.

## Prediction

Coherence as the sole criterion failed the broader screen.

## Decision

Use measured channel connections to identify the saline end and compare direct propagation against local storage.

## Limitations

A weekly variance fraction conflates the geometry of a front with meter noise and seasonal freshwater change. A high ratio cannot establish a persistent bias. The candidate is conditional on historical hydraulic forecasts.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Use measured channel connections to identify the saline end and compare direct propagation against local storage.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-travel-memory-20261229.json)
