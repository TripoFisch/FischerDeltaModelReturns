# Can a moving plume of mixing energy help sediment forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ssc216-mixing-plume-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A tiny negative energy in one cell stopped the comparison before all cases were complete.

## Question

Does allowing turbulent energy to travel downstream and reverse before perturbing the bed prevent the broader losses of an instantaneous model?

## Method

Transport incoming energy with the existing channel flows, carry positive inventories through reversals and debit the energy before applying either erosion or suppressed deposition.

## Measured

Compare storage, advection and decay energy budgets and all earlier matched optical error guards. Stress the time discretization.

## Results

All 20 combinations on 18 October and 19 November completed. Six of ten on 2 November completed. The moving friction-clock erosion case stopped at the second energy substep.

The repeated diagnostic found −5.636 × 10⁻³²⁰ J in one cell despite a total relative error of only 8.85 × 10⁻¹⁷. The local positivity guard caught the problem.

## Physics

Transporting energy with water is physically testable. Dividing a vanishing energy by a large local volume before multiplying back can produce an invalid negative inventory.

## Prediction

No forecast comparison was made from an incomplete matrix.

## Decision

Keep the failed trial and repeat all cases using a single fractional debit to each cell.

## Limitations

No direct estimates of local turbulent energy are available. Neither spectrum nor decay time is measured by an optical gauge.

The arithmetic belongs only to this isolated research scenario. No operational state was altered.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 17:24 UTC.
- 2026-12-30 · Closed at 17:45 UTC. Keep the failed trial and repeat all cases using a single fractional debit to each cell.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ssc216-mixing-plume-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ssc216-mixing-plume-20261230.json)
