# What the original Delta observations restore

An earlier publication can prove that a gauge reading was already in hand. A later download can overwrite the receipt date. Without that earlier evidence we would have discarded half the conductivity stations in this comparison.

The issued Sturgeon forecasts were closer to the measurements than DSM2 at **8 of 22 stations**. At nine stations the gap in error was less than 1% of DSM2's error. A separate tide estimate made using earlier station history was often much better, but lost badly at some locations. **Keep the hydraulic forecasts unchanged.** Test the station estimate prospectively, including sites where it lost.

These results describe 68 historical publications from 3 to 16 December 2026. The labels span ten older releases from 1.2.0 to 1.9.2. They say nothing about the performance of the current release. [See every station](STATIONS.md).

## Reconstructing what the forecast could know

We matched actual publication, nominal issue, point, target, version roles, release, publication token, Delta time and reference run identifier. All 68 publication tokens were distinct. Eight releases listed a Delta time later than nominal issue. Eleven listed a reference run later than nominal issue. All were in the past by actual publication. The stored identifiers do not prove that every boundary and forcing sample was identical or available at nominal issue.

There were 1,496 matched station forecasts at 22 stations. Of 28 station codes in this extract, CLL, GZL, HUN, MAL, MRZ and PCT had no matched issues in the period. Missing coverage cannot establish that a gauge failed.

| History for a local estimate | Station forecasts with enough earlier readings | Stations |
|---|---:|---:|
| Current store, with receipt before issue | 451 | 11 |
| Latest earlier published history | 866 | 22 |
| Union of those two, before issue | 985 | 22 |
| Same-issue capture available by publication | 1,339 | 22 |

The older publication supplied 516 cases missing under the first rule. The store alone supplied 101 missing from the older publication. Combining them recovered another 18 cases beyond those qualifying separately. Only 350 cases qualified under all four rules. The same-issue sensitivity used a later information cutoff.

The predictor fit four tidal frequencies to seven days of prior readings. It estimated how much of the variation was tidal and used that fraction to blend a bounded tide calculation with the most recent reading. It needed 70% of a week's readings and a last reading within six hours. Where the last 25 hours were too sparse, the recent correction dropped out. The archive-only branch did this 22 times. The data did not trigger the out-of-range fallback. This method predicts conductivity at a sensor. It cannot replace the water flow or salt balance calculation.

## Checking the forecasts against the gauges

The registered cutoff was 00:00 UTC on 31 December. We kept measurements strictly after publication and required coverage of all 14 days. Each measurement counted once per station, from the earliest qualifying publication that forecast it. The pooled diagnostic deliberately uses overlapping issues.

| Measurement library | Station forecasts retained | Stations | Unique readings | Sturgeon closer than DSM2 |
|---|---:|---:|---:|---:|
| Current store with receipt cutoff, primary check | 600 | 11 | 6,626 | 4 of 11 |
| Published histories through cutoff | 1,205 | 22 | 12,537 | 8 of 22 |
| Current store allowing later receipts | 1,205 | 22 | 12,537 | 8 of 22 |

Later receipts affected 4,786 observations in this window. All 35,744 measurements common to the published histories and the later store agreed exactly. The two expanded score tables also agreed exactly. The two sources come from the same gauges. Their agreement supports reconstruction of the record, with no independent check on meter calibration.

The full published comparison had a median paired disadvantage of 1.50 µS/cm for Sturgeon. On the 1,106 cases with all filed baselines available, Sturgeon beat holding the filed reading at six stations and DSM2 beat it at seven. The typical site and the typical paired change answer different questions. For example, Sturgeon had the smaller cross-site median error, 102.99 versus 103.48 µS/cm, despite losing at 14 individual sites.

The primary earlier-history test on the current store had 496 eligible station forecasts and 5,491 readings. The bounded estimate beat Sturgeon, DSM2 and holding the earlier reading at nine of eleven sites against each, by median paired reductions of 11.41, 11.17 and 0.46 µS/cm respectively. Requiring exact times left 495 cases at the same eleven sites, with unchanged win counts.

## Does the apparent improvement travel?

The expanded earlier-history test used 665 station forecasts and 10,341 unique measured values. The bounded estimate lowered the median paired error by 10.98 µS/cm against Sturgeon and 9.73 against DSM2. The gain against holding the earlier reading was just 0.46. Against holding the filed reading it won at 16 of 22 sites, with a median paired reduction of 2.25. Even a narrower scope like this can hide serious misses. At MDM the bounded estimate missed by about 62 µS/cm, against about 24 for Sturgeon and 23 for DSM2.

| Verification slice | Readings | Smaller error than Sturgeon | Smaller than DSM2 | Smaller than earlier hold |
|---|---:|---:|---:|---:|
| Full expanded comparison | 10,341 | 17/22 | 18/22 | 17/22 |
| Through 12 December | 3,867 | 17/22 | 17/22 | 19/22 |
| 13–21 December | 4,667 | 17/22 | 16/22 | 17/22 |
| 22–30 December | 1,807 | 13/22 | 13/22 | 15/22 |
| First supported issue per station | 2,032 | 17/22 | 17/22 | 16/22 |
| Fourteenth day only | 1,363 | 14/21 | 14/21 | 15/21 |
| All overlapping pairs | 62,523 | 18/22 | 18/22 | 18/22 |

The later block is weaker. The blocks use separate measured dates, yet some forecasts and tidal conditions overlap. This check cannot substitute for independent seasons. OLD had only 23 usable measurements on day 14 and missed the minimum of 24. Product endpoints ranged from 304.85 to 334.96 hours after publication. Thirteen of the 68 releases offered no target on day 14. These are checks within 14 days, with no score at hour 336.

## Timing and physical clues

The published head-to-head test had 113,272 overlapping pairs. Of those, 58,415 had exact times, 54,804 differed by 15 minutes and 53 differed by 30 minutes. Requiring exact times on the entire issue eliminated the extra eleven sites. Where two hourly predictions bracketed the measured time, linear interpolation shifted one local comparison. On the same 98 readings at Grant Line Canal, nearest-time errors were 140.015 and 140.058 µS/cm for Sturgeon and DSM2. Aligned errors were 138.516 and 138.512. The apparent winner changed by a tiny margin. In the bounded estimate's hourly sensitivity, alignment left its win counts unchanged. We excluded six-hour gaps from interpolation.

Mean bias explained over half of Sturgeon's squared error at ten sites in the expanded earlier-history cohort. It explained about 89% at DLC and 87% at OH4, compared with about 9% at GLC. The first two deserve a test of upstream concentration and long-term storage. At Grant Line Canal, a test of tide-related fluctuations and sensor position is more informative. This decomposition uses later observations solely to diagnose misses.

The archived ledger has no speed and direction pairs for current meters. Discharge and conductivity cannot verify velocity. Keep the separate prospective Bay current receipts and wait for measured vectors. No new job or operational change follows from this audit.

## Reproduction and files

Read [the original plan](PLAN.md), [verification rules](TRUTH.md) and [clock sensitivity](CLOCK.md). The last study was registered after the paired scores. The first salt transfer study used earlier dates ending 2 December, before archived histories were available. It retains its original result.

[Prior history coverage](prior.json), [other input coverage](other.json), [matched results](scores.json) and [clock diagnostics](clock.json) contain only aggregates. Each column in a result vector follows its cohort's methods list. Positive reductions mean smaller forecast errors than the named reference. Differences below a billionth of a µS/cm are treated as computational ties. The first two files include SHA-256 receipts for private prediction vectors. The final two identify the same receipts. The station table and aggregates can be checked from a source checkout with the standard library.

```sh
P=tools/validation/bay_ec_recovery_20261231
python -IB "$P/checks.py"
```

For a fresh replay use the project's numerical Python environment with the native dependencies available. Set LEDGER to the frozen region ledger, DATA to the immutable data root containing store/fdmr.sqlite, and PRIVATE to a new empty output directory. A current rolling store can change the support. The first two steps must finish before starting either scoring script.

```sh
V=tools/validation
export PYTHONPATH="$P:$V/bay_buoyant_exchange_20261231:$V/bay_current_layers_20261231:$V/bay_exchange_20261231:python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -BP "$P/guards.py"
python -BP "$P/prior.py" "$LEDGER" "$PRIVATE"
python -BP "$P/other.py" "$DATA" "$PRIVATE"
python -BP "$P/scores.py" "$DATA" "$PRIVATE" "$LEDGER"
python -BP "$P/clock.py" "$LEDGER" "$PRIVATE"
```

The synthetic guards exercise missing data, future observations, bad receipts, digest failures, ties and repeated targets. The archive-only builder has no store argument. Verification opens the sealed vectors and checks both digests before loading the outcomes. Keep private row-level outputs off the public site.
