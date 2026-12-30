# Does resolving mud exchange within each hydraulic step improve the Delta replay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-finite-bed-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Integrating the settling and erosion equations more closely changed errors by under 0.002 mg/L. The small gains from resolving shear along each cell reversed in the later part of the replay.

## Question

Can simultaneous settling and limited erosion, or resolving the shear threshold along every channel cell, reduce errors without changing hydraulic forcing, mass or material properties?

## Method

Use the prior issue replay and gauge pairs. Compare the current finite bed with simultaneous settling and erosion, two-point spatial integration of erosion capacity, their combination, and smaller reaction steps. Change no site or material constants.

## Measured

Verify a limiting column and mass closure. Score all five stations on equal site weighting, including common hourly and early versus later support.

## Results

All four calculations closed the sediment inventory to relative error below 1.4 × 10⁻⁹. The simultaneous solution produced the same complete channel digest as the independent paired source and bed experiment. Known constant columns conserved mass and exhausted the available bed without negative stocks.

The mean of the five station RMSEs was 4.36622 mg/L for the original, 4.36800 for simultaneous settling and erosion, 4.36781 with ten smaller updates and 4.36703 with both simultaneous and spatial integration. Ten updates moved closer to the exact solution on this metric.

Two spatial samples per cell alone gave 4.36523 mg/L over all pairs. In the later 164 hours they made it slightly worse, from 3.40336 to 3.40358 mg/L. Mean absolute error also grew slightly on hourly pairs. Holding the last readings still did better overall at 3.77403 mg/L.

## Physics

The finite inventory and exact exchange satisfy the column tests. Changing the timing of re-erosion alone does not resolve the large site discrepancies.

## Prediction

None of these variants improved both error measures in the fixed sampling checks.

## Decision

Reject all four replacements for the current bed calculation. Keep the methods as diagnostics.

## Limitations

These trial differences are tiny relative to the unquantified turbidity conversion and sensor uncertainties. This is a single backfilled historical reconstruction. The exact exchange solution assumes a constant shear rate during each step and a uniformly mixed cell. It cannot resolve vertical variation.

## Reproduction

Run finite.py for each mode as specified in the replay instructions. Supply the locally rebuilt hydraulic cache and prior forcing. The scores file contains every station, sampling period and budget.

## Record history

- 2026-12-30 · After the five-gauge audit exposed opposing errors, recorded the alternatives and rejection rules before solving them.
- 2026-12-30 · Recorded all four exchange variants and the loss of the small spatial gain later in the replay.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-finite-bed-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-finite-bed-20261230.json)
