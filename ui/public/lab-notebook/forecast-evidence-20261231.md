# What do issued forecasts get right across the nine regions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-evidence-20261231.html) · Forecast scoring · 2026-12-31 · completed

Five of nine regions had at least one station with all 14 days observed. Across the Bay watershed, 63 station and variable combinations had complete forecasts. Salinity was a marked weakness.

## Question

How often do forecasts agree with later readings, how does that change over fourteen days, and where can two models be judged on the same observations?

## Method

Keep published forecasts separate from historical model tests. Use the information captured at issue time. Do not reconstruct missing future inputs from the measurements used to score a forecast.

Count a hit only where a documented tolerance applies to the measured quantity. Show error and coverage where a threshold is unavailable. Keep shorter forecasts separate.

For the public watershed map use the Sturgeon Delta version and the other reaches that the map shows. A comparison with DSM2 covers the Delta only. Test whether conditions at the start, input histories and target times support a fair comparison.

The registered supplement specifies three descriptive distances per quantity before computing scores. Count how often estimates fall within each distance. No model acceptance threshold was introduced.

## Measured

Cutoff 31 December 2026 at 00:00 UTC. The observation report follows the first archived publication in each half of a UTC day at each location. Keep at least one match in each of 14 days after a full 336 hours. Display incomplete histories separately.

For the Delta head-to-head check, use the earlier daily comparison protocol on matched issues, physical check, model target and observation time. Use the later receipt for the lead clock. Compare the last captured observation separately.

Count each reading once per issued forecast and station in the watershed report. Different issues can predict the same reading. The score for a quantity is the median across stations of the root mean square error in physical units.

## Results

Of 101 historical Bay watershed station and variable combinations, 93 had paired evidence and 63 had complete 14-day forecasts. Those full records came from 3 to 16 December, spanning six releases from 1.2.0 through 1.9.2.

Among complete watershed forecasts, flow was within 10 cubic metres per second for 38,631 of 49,721 pairs. Salinity was within 1 PSU for 2,596 of 9,046. Conductivity was within 100 microsiemens per centimetre for 35,520 of 51,890. Temperature was within 1 degree Celsius for 31,044 of 37,392.

The two Delta salinity sites had only 10 of 4,528 pairs within 1 PSU. Native Delta temperature and sediment estimates have partial support. The issued archive lacked Bay water levels.

The separate comparison used 28,209 matched Delta pairs from ten starts across 30 measured series. On day 14 Sturgeon was closer than DSM2 at all five flow sites, one of two salinity sites and seven of 23 conductivity sites. Holding the last reading had lower median error for all three quantities on its separate day-14 cohort.

Other complete records covered six Rhine–Meuse checks, two around New York, one on the Columbia system and one in Puget Sound. Shorter checks covered Mississippi flows, two Bosporus regional proxies and boundary water levels in Venice and Humboldt.

## Physics

This audit evaluates forecast evidence. It changes no governing equation or geometry.

## Prediction

Mixed historical performance. Growth in error with lead time and very weak Delta salinity agreement require attention. Neither the fresh release nor a new model run was evaluated here.

## Decision

Keep the measurement report and the Delta comparison separate. Preserve every forecast through its final target and track the missing coverage. No model fit, promotion or physics change follows from this audit.

## Limitations

Several launches can share observations. This is descriptive evidence with correlated errors. The stated error bands were chosen before scoring to show the spread. They are neither pass criteria nor measurement precision.

Coverage differs by station and release. The shared river, Bay and coastal outputs can use outside sources. The Delta comparison uses the Sturgeon solver with shared HYDRO warm-up inputs. A common reference identifier does not establish identical inputs to every process or an independent operational competitor.

The 0.014 cubic metre per second advantage in median flow error at day 14 could be smaller than measurement uncertainty. The archive cannot establish a win of practical importance.

The nearshore gauges in Venice and Humboldt measure forcing boundaries. The Istanbul gauge had no matched hourly changes. Sediment is inferred from turbidity. The rolling database may contain corrected readings.

## Reproduction

Use the companion scripts with an immutable snapshot of published predictions, publication receipts, gauge records and tidal archives. Only aggregate verification evidence is public. The reproduction guide includes commands and two UTC cutoffs per day.

The public checkers recompute pair totals, daily and pooled errors, wins, ties, missing coverage and complete support from released station rows. Five synthetic checks cover release timing, gaps, duplicate observations, lead boundaries and zero flow.

## Record history

- 2026-12-31 · Registered coverage, issue-time and competition rules before scoring.
- 2026-12-31 · Added descriptive distances and half-day issue selection before evaluating errors.
- 2026-12-31 · Completed prospective-archive scoring, independently checked station summaries and recorded coverage limits.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-evidence-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-evidence-20261231.json)
