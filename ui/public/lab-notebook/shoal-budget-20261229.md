# Which missing waterways and withdrawals explain Freeport’s sign change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/shoal-budget-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

On low-outflow days, omitting channel depletion left a 51% discrepancy even after adding the other major rivers and subtracting exports.

## Question

Freeport tracks Dayflow’s Sacramento input, but overstates net outflow on the low-flow days and understates it during high flows. Which components change that balance?

## Method

Follow the historical Freeport mismatch without changing the original findings. Keep exactly its two clocks, pairing dates, quality requirements and common quartile screens. Compare mean daily Freeport alone, adding the same-day Dayflow SJR term, adding Yolo as well, then using all non-Sacramento inflow (TOT − SAC). Subtract exports and then reported channel depletion from that last alternative. Record budget and flow signs independently. Do not add subtotals twice or assume a residual term is a physical gauge.

Separate inflow, export and depletion contributions on low and high days. Preserve original DWR and USGS units through conversion. Check direct TOT minus exports minus CD against OUT within 2 ft³/s and reconstruct the flow error from the signed terms to rounding. Report raw means, root mean squared error and mean absolute difference relative to the mean of the absolute daily outflow index. On identical dates repeat using only the previous complete calendar day’s non-Freeport terms. The latter is a test of sensitivity to delayed components, without claiming that a revised annual product was available.

Do not inspect additional years, tables or agencies. Use only the previously queried public Dayflow records and six approved 2024 discharge extracts.

## Measured

Retain a partial component set as a research proxy only with less than ten percent relative mean absolute discrepancy overall and in each flow quartile tested, no wrong flow direction, both clocks and both component ages. Treat the complete same-day accounting result as a deliberate identity check. Preserve failures by component and clock.

## Results

Over the lowest 65 daily outflows, exports consumed 274 m³/s and channel depletion 107 m³/s on average. Over the highest 65, Yolo plus the San Joaquin supplied 465 m³/s.

The same-day full balance left 0.43% mean discrepancy overall and 1.56% on low days. Holding the other components one day older left 7.46% on low days. No partial set passed both clocks, ages and all groups.

## Physics

The sign change follows the contributions of other inflows, exports and depletion. A complete same-day balance is an identity check with one replaced gauge.

## Prediction

This is a retrospective decomposition. Delaying revised values cannot recover their actual availability.

## Decision

Keep all accounting terms as a control. Reject shortcuts that replace net freshwater input with an upstream partial sum.

## Limitations

This is a diagnosis of outflow accounting against a historical water balance. It cannot establish physical propagation delay, the accuracy of the Dayflow index in tidal waters or an operational river forecast.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep all accounting terms as a control. Reject shortcuts that replace net freshwater input with an upstream partial sum.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/shoal-budget-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/shoal-budget-20261229.json)
