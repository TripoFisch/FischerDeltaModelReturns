# Could tide and river replacement act on separate time scales?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-two-clocks-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Neither pulsed exchange nor mixing away the initial difference cleared the early loss.

## Question

If a single relaxation time fails, do pumping and vertical replacement help when their histories predate issue?

## Method

At the eastern connection compare a northern exchange pulsed only on basin expansion to one pulsed only on contraction. Derive the displacement normalization from existing antecedent water, with no later values. Start at issue on the same guarded restart. Third arm moves water at a constant 25-day scale through the 7-day warm period then homogenizes once at issue, keeping the total initial inventory. Retain the original no-store control and report actual residence uncertainty.

## Measured

Require the two-reference and first-48-hour gates from liberty-past-water, conservative exchange and no other water change. Test solver and scheduled gate sensitivity separately. No new outlet coefficients. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Filling and drainage pulses cut local median RMSE by 5.97% and 5.96%. Both still lost 6.43% in the first 48 August hours.

Mixing once at issue left a 7.71% early loss. It improved early errors over the matching no-store run on just one date.

## Physics

The history experiment distinguishes separate inventories from an initial bulk concentration.

## Prediction

No variant met the registered early and broad criteria.

## Decision

Reject the new exchange schedules.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the new exchange schedules.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-two-clocks-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-two-clocks-20261228.json)
