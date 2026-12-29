# Can a tide-dependent mixing fraction carry the earlier salt observations forward?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/channels-port-front-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Replacing the computed tide with a wave learned from recent measurements made the Port Chicago estimate worse on all six starts.

## Question

A shifting front changes the duration of the fresh and salty parts of each tide. A constant correction cannot describe a changing tidal excursion.

## Method

Use the six earlier model hydrographs. Infer a harmonic incoming-water fraction by fitting a bounded logit in pre-launch observations, contrasting linear tide, an empirical tide quantile transport and a two-reservoir relaxation with asymmetric rates on a rising and falling tide. Use the seven days through the issue only, retaining the hydraulic change in slow background as a separate alternative. Include unmodified water, a last-25-hour level and holding as controls. Never feed an estimated meter reading into the river solver.

## Measured

Score all 43 sites on six starts through 336 hours or the available 332. Use the fixed seven windows, first five days and week two, and paired DSM2 at the original seven plus five better matched stations. Show the eight locally informed stations separately. Require lower mean, median, and day-14 error, no increased misses against holding and no >5% individual weekly harm before considering broader checks. Compare to prior ramp score on identical support only. No promotion.

## Results

The reference averaged 433.93 µS/cm over 233 station periods. A fitted linear tide gave 613.26, a bounded mixing fraction 628.34, a duration-based estimate 650.68 and a two-reservoir response 607.10 µS/cm.

Carrying forward the simulated background change gave 585.37 µS/cm. Holding the last 25-hour mean gave 565.61. Neither rescued Port Chicago.

On the 21 paired historical comparisons the reference averaged 853.08 µS/cm against DSM2 QUAL at 859.41, with 14 Sturgeon wins. On the 15 better matched comparisons it won 10. The drift variant won 9 of 21. Across the region the reference beat the last measurement in 96 of 231 comparisons.

## Physics

The shape of the last week’s conductivity cycle did not remain stable as fresh and salty water moved past the gauge.

## Prediction

Some estimates won at many small-error sites while losing heavily at other sites. Every variant increased the regional mean.

## Decision

Reject the replacement tides. Keep the simulated timing for a separate test of the underlying level.

## Limitations

The control is the historical margin calculation. Other experimental hydraulic and gauge estimates averaged 431.81 and 424.57 µS/cm respectively. The paired DSM2 labels include two location uncertainties.

The gauge estimator reads its own history. A missing history triggers an unchanged solver fallback. Past dates already examined. Reconstructed hydraulic forcing can include future measurements. Keep earlier holdouts untouched. Use the 2026 launch digests and fixed station order.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/channels-port-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/channels-port-front-20261229.json)
