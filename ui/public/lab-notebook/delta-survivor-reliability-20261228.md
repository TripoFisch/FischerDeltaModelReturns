# Can weighting the evidence once protect a variable point sample?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-survivor-reliability-20261228.html) · Delta salinity · 2026-12-28 · completed

Both conservative corrections lost support when one input was withheld.

## Question

Unweighted parcel averages failed one Mallard input test. Requiring agreement between half tides cost other matched wins.

## Method

Use the original full tidal discrepancy and mean surviving response without a separate half-tide gate. Compare a multiplicative gain of signal squared over signal squared plus prior residual variance, and an additive rule subtracting a further prior residual standard deviation in amplitude after the original dead band. No site exceptions. Require the nominal joint rules of delta-salt-uncertain-footprint. Check each surviving trial first under low437, omit434, low434 and low117. Test the smaller nominal worst-case increase first on ties about eligibility.

## Measured

Apply the unchanged delta-ec-reliability checks over all 170 tests to the first passing probe. Test on the same development data only. Any failed test or incomplete family forbids promotion. Keep the historical control if no candidate qualifies.

## Results

The variance weight reduced mean relative error 0.321%. The uncertainty margin reduced it 0.234%. Their largest increases were 2.93% and 2.10%. Both won 97 comparisons with holding.

Both passed the three negative calibration probes. Omitting channel 434 reduced five-day wins from 14 to 13 for the variance weight. The margin increased the full matched mean RMSE from 853.07905 to 853.08001 µS/cm.

## Physics

Neither mechanism resolves an absent neighboring input. Very small sign changes need independent confirmation.

## Prediction

The second failure is much smaller than credible field resolution. It still missed the registered non-increase rule.

## Decision

Stop before the remaining input perturbations and retain the physical control.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Stop before the remaining input perturbations and retain the physical control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-survivor-reliability-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-survivor-reliability-20261228.json)
