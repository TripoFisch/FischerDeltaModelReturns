# What does Sturgeon add to the river forecast it receives?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-guidance-20261231.html) · Forecast scoring · 2026-12-31 · completed

Sturgeon had smaller flow errors than its incoming CNRFC guidance at 9 of 14 river gauges across completed shared starts. Including partial later forecasts reversed the median advantage.

## Question

How close are published forecasts and their original CNRFC guidance to the same measurements over the shared horizon?

## Method

From 353 archived ZIPs in seven groups, we chose the latest deterministic forecast issued and written before each nominal start. We required the same main gauge and end time as in Sturgeon’s publication record. On 42 recent station starts we could also compare the guidance value at the start and a day later. The duplicate Vernalis columns were excluded before matching. All 51 duplicates were identical, and no matching Vernalis forecast was in this study.

We measured both forecasts at the same exact observed times after publication. We used consecutive hourly guidance values to interpolate to Sturgeon’s quarter-past clock. A nearest-reading check and a reverse comparison at agency hours are separate. We checked that observations were available in every complete shared day before counting a finished start.

## Measured

Root mean square flow error at each station, median across stations, pooled absolute error, mean signed bias, matched sample and distinct observation counts, exact or nearest clocks, and station win counts in m³/s.

## Results

At 14 inland stations over 17 completed daily starts each, the median station flow error was 3.114 m³/s for Sturgeon, 3.136 for guidance and 3.403 for holding the reading available by nominal start. There were 18,071 pairs from 6,728 distinct site and time combinations. Sturgeon beat both references at nine sites each. It still beat guidance at nine using nearest readings and after dropping the worst Sturgeon miss at each site.

Over all elapsed starts the median was 11.45 against 9.19 for guidance. At just the 42 starts with both numeric anchors, Sturgeon beat guidance at 10 of 14 sites, 18.63 against 19.54 on 1,604 pairs. Those starts reached only 64.91 hours. The reverse hourly check ends by 46.66 hours because later Sturgeon ledger samples are sparse. It cannot stand in for the longer test.

At Gridley during completed shared windows the original guidance was low by 7.94 m³/s on average. Sturgeon was low by 6.67. Their root mean squared errors were 7.96 and 7.02, while holding gave 0.68. At Marysville, Sturgeon averaged 0.09 above measured flow and guidance 0.02 above. At Modesto these biases were −0.21 and −0.14.

For 12 completed Sturgeon 14-day starts per station the median was 3.77 against 3.50 for holding. Beyond agency coverage it was 7.46 versus 7.24. Sturgeon beat holding at 10 of the 14 stations in each comparison.

## Physics

At some controlled rivers the incoming forecast already carries a substantial error. The first-day blend reduces it at Gridley, but most of the sustained deficit survives.

## Prediction

The two forecasts are dependent. Sturgeon uses this agency guidance at these stations. The small completed-window advantage measures added value under these starts only. It is not a comparison of independently forced models.

## Decision

Keep the original guidance and published controls visible. Test whether earlier guidance errors can identify a persistent operating offset without suppressing genuine changes in discharge.

## Limitations

The maximum shared sampled lead was 220.85 hours after publication. The complete starts were earlier releases. Publication verification establishes provider point and end time. Only recent starts included numeric anchors. A matching source file time is not a signed availability receipt. We omitted 14 station starts with end-time mismatches. FSB had no configured guidance and lost 27 potential comparisons.

The same observations verify several earlier predictions. Samples are not independent. The reference product uses the same point as an input at each station. The 14-day test contains the actual published horizon, with samples through approximately 335 hours after publication. Neither source is extended to fill missing agency hours.

## Reproduction

Use the repository Python modules, river_memory_20261231 and this directory on the import path. Run pairs.py with the private family.jsonl, original timestamp-preserved CNRFC issues, the Bay publication ledger and a new destination. Run verify.py with that destination, the 31 December 00 UTC station database and a new output folder.

Read receipt.json for explicit exclusions and hashes. Coverage lists each nominal start, actual publication, selected provider times and verified sample counts. The exact shared row is the primary test.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the original guidance and published controls visible. Test whether earlier guidance errors can identify a persistent operating offset without suppressing genuine changes in discharge.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-guidance-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-guidance-20261231.json)
