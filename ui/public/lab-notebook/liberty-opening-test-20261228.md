# Do real water paths work once the solver is consistent?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-opening-test-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The eastern route helped Liberty on most dates and missed the first two August days.

## Question

Does opening the mapped directions improve transport at Cache Slough with the numerical control held fixed?

## Method

Use the minimum-residual solver for all arms. On the identical three-port layout compare both shut against east alone, north alone or both at unchanged coefficients from liberty-fixed-openings. Repeat with the 25-day northern store. Compare every physical trial to the shut control and the original guarded benchmark. Verify original one-way constraints. Record true opening volumes and retain all registered failures.

## Measured

Require the shut control against the single aperture on every date, exact gate histories for the control pair and no additional adaptive retries. Apply all original Liberty local gates including week two and MAE against the shut control, no losses of matched QUAL wins and all broad checks against both references. No live change. Reject even a local win that depends on a new one-way fault. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Median whole-period error dropped 5.39% with the eastern route and 5.97% with a slow store. The latter won five dates and lowered second-week median error by about 6.46%.

That combination lost 6.43% on the August opening two days. Adding both routes together lost 13.11% there. Northern routing alone reduced median whole error only 0.74%.

## Physics

The identified outlet direction is plausible, while actual opening geometry and conductance remain unverified.

## Prediction

The early losses and small adverse network median failed the rules despite local improvements.

## Decision

Reject for adoption. Give the slow store a separate pre-issue history.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject for adoption. Give the slow store a separate pre-issue history.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-opening-test-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-opening-test-20261228.json)
