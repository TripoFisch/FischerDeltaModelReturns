# Will salt estimates made from older readings help after noon?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-outlook-20261231.html) · Forecast verification · 2026-12-31 · running

Earlier snapshots supplied all 25 gauge histories. We locked 2,225 future targets before noon on December 31. The first partial day and the following 13 days still need actual measurements.

## Question

Can the changing-tide correction use earlier gauge histories and predict new, still unseen Delta measurements?

## Method

This is a new forecast made several hours after the models were published. It cannot be used to claim a complete new 14-day forecast or rescue delta-salt-forward-20261231. The 04:45 UTC nominal run was published at 06:37:35 with both numerical forecasts. It contains no new station snapshots. Take only the archived time series of those paired forecasts and the last four available earlier histories from the three days preceding 04:45. Exclude any input time, recorded time or acquisition after nominal start for those histories. Require compatible units, element and field. Never use a measurement of December 31 after nominal start for a fit.

Use the 25 Delta salt records in this issue. Match the two model trajectories in field, location, time, reference and publication. Apply the fixed rules from delta-tide-trust-20261231 including its previous measurements no older than 12.4206012 hours, supported harmonic fit, trend and amplitude tests. Designate combined as primary and retain the envelope, trust, amplitude, previously damped curve, local tide, unmodified issued pair and holding as controls. Keep missing starts and reasons visible. Freeze every eligible target before 12 UTC with no access to a verifying store. Retain the original private files and a public receipt with hashes. Publish neither measurements nor model trajectories.

Score after the measurement time and target have both passed noon UTC. Use the same original publication-relative day for both forecasts, stopping at day 14 after publication. Match within 30 minutes, use each measurement once per station, and resolve a tie by earlier time. Only use reported units. Do not fill holes in the observation record. Tabulate all matched observations, every lead day, the first partial day, days 2–14, exact times and all stations, with conductivity and salinity separate. Report missing gauge days and support. A result for a partial period does not qualify as a complete-period score.

For the primary candidate require a strict reduction in both median station root mean square error and pooled absolute error against the issued and DSM2 forecasts, the earlier damped method and holding over days 2–14 and on day 14. Require a majority of stations closer than DSM2, no station over 10% worse than the issued model and no increase in median error on exact matches. Assess each quantity separately. Require all eligible stations observed on every complete day and at least 80% of each original station group represented, including both marsh gauges for salinity. Only a later completed UTC half-day cutoff after the entire window may qualify. Even a pass recommends additional seasons, never an operational change from one start.

## Measured

Strictly future target count, earlier history support and a digest of immutable forecasts

Publication-relative daily predicted minus measured error on identical station times

Separate missed readings, exact times and all completed post-lock days

## Results

The first registration still has no same-run histories. This separate test recovered the 23 conductivity and two salinity histories from older snapshots at the same assigned locations. The last available readings were 3.5 to 5.5 hours old at the nominal start.

On December 31 the 04:45 UTC forecast was published at 06:37:35. The station estimates were locked at 10:30:32 UTC, before any admissible observation. Each gauge has 89 potential targets after noon. No future outcomes were used.

Four synthetic checks passed for rejection of late locks, clock boundaries, duplicate observations and incomplete station days.

## Physics

A slower concentration change can be distinguished from the recurring salt tide at a gauge. These estimates are local. They leave the water and salt exchanged through the surrounding channels unchanged.

## Prediction

Await observations after noon UTC. A complete decision on days 2 through 14 first becomes possible at 12 UTC on January 14, 2027. The launch contains no example older than six hours.

## Decision

Keep the early snapshot study unchanged. Preserve these forecasts for a separate test on future measurements. No change to the model or scorecard.

## Limitations

This is an additional partial-issue test started later in the morning. Numerical forcing can include information through the original publication. Only the station history is restricted to the earlier nominal clock.

New verification data will be required when the forecast matures. The tests use a single weather event. Gauge values cannot determine mass balance.

## Reproduction

Verify the clock, private forecast digest and study source hashes in lock.json. Use score_outlook.py against the archived predictions and a consistent verification snapshot after the cutoff in README.md. Do not replace the locked file.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the early snapshot study unchanged. Preserve these forecasts for a separate test on future measurements. No change to the model or scorecard.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tide-outlook-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tide-outlook-20261231.json)
