# Can turbulent energy move without creating negative traces?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-plume-precision-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

All 30 energy trials completed after the numerical repair. Transporting mixing energy still worsened regional sediment errors.

## Question

Does transporting a bounded fraction of the inventory prevent a numerical failure at vanishing energy and clear the earlier predictive safeguards?

## Method

Compare the original concentration-first energy flux with a fraction-first update under synthetic subnormal, dry, reversing and ordinary conditions.

## Measured

Demand nonnegative energy, explicit conservation and all preregistered conditions from the moving plume test. Repeat the full matrix on the same five gauges.

## Results

A synthetic 3 × 10⁻³²⁰ J case failed under energy-density-first arithmetic. A single fractional debit passed it. All 26 station series sets completed under both implementations matched exactly.

Across 17,745 optical comparisons in 14 observed site periods, the control root mean square error was 6.261 mg/L. Moving erosion gave 6.268 and moving settling inhibition gave 6.294. Using a friction clock gave 6.274 and 6.326 respectively.

On 17,128 comparisons with a starting observation, holding it gave 4.799 mg/L against 5.609 for the control, 5.620 for moving erosion and 5.645 for moving settling inhibition.

Doubling energy substeps changed aggregate errors by less than 0.1%, but the maximum changes at Holland were 0.154 and 0.057 mg/L. Both exceeded the 0.05 mg/L local safeguard.

## Physics

A bounded transfer kept energy nonnegative and reproduced all available station concentrations from the first experiment. Dissipating energy away from the junction did not resolve local timing sensitivity.

## Prediction

Across the same five optical gauges the control stayed ahead of both moving-energy hypotheses. Holland was worse on all three starts.

## Decision

Keep the fractional arithmetic in research only and reject both sediment adjustments.

## Limitations

A numerical repair alone cannot establish better sediment forecasts.

These exploratory water replays include revisions. The observations are turbidity-derived concentrations. Neither local energy dissipation nor size-specific sediment transport was directly observed.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 17:36 UTC.
- 2026-12-30 · Closed at 17:45 UTC. Keep the fractional arithmetic in research only and reject both sediment adjustments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-plume-precision-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-plume-precision-20261230.json)
