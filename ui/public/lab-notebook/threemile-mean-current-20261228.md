# Can a low-frequency current and a tidal oscillation respond on different clocks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-mean-current-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Separate steady and tidal corrections still traded net transport for short-term accuracy.

## Question

Will the water-volume budget improve if the steady pressure gradient is carried by the tidal average but oscillatory drag uses the instantaneous response?

## Method

Compute effective extra losses by adding mean-velocity head to the quadratic tide-relative head. Compare (1) one-step projection, (2) circulation momentum carried over to the next step and (3) a steady response to the trailing mean of quadratic head integrated dynamically plus a one-step fluctuation response. All averages exclude the current and future steps. No fitted mixing weights. Check each law using the loop-pressure incidence, sign, and broad water and salt controls.

## Measured

Apply threemile-steady-head gates unchanged. Keep both signs and absolute magnitude for the six 14-day signed water deficits. Interpret fixed-storage results as diagnostics. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The dynamic two-scale version lowered discharge RMSE to 184.29 m³/s and won 16 QUAL comparisons and 97 against holding. Signed volume improved on two of six starts.

The one-step version passed the broad conductivity screen but worsened net volume on all six. Treating the steady head independently helped volume on six but lost two QUAL wins.

## Physics

Gross discharge and the signed integral respond to different parts of the water balance.

## Prediction

No alternative passed both volume and skill requirements.

## Decision

Reject these decompositions.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these decompositions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-mean-current-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-mean-current-20261228.json)
