# Delta salt, tides and flow · December 27, 2026

**Promote `banks`.** Limit each western starting estimate to its branch,
start the connected central and inland channels from the previous tidal
day, and calculate mixing separately along Hunter Cut and the two Mallard
channels. Use the existing junction split and 491 return flow. The new
cross-section experiment in Railroad Cut stays out of production.

## Did we beat DSM2?

For salt, compare root mean square error (RMSE) on the same readings
6–119 hours ahead. Give each series one vote. Count a win using unrounded
values. A small difference can change a vote. Ten series had errors more
than 5% below DSM2 and 21 were within 5%. None lost by more than 5%.
The median ratio of Sturgeon to DSM2 error went from 0.999 to 0.971.

| Starts in December | Paired hours | Previous wins / 31 | New wins / 31 |
|---|---:|---:|---:|
| First runs, 11–14 and 20–25 | 23,192 | 18 | 28 |
| Later runs, same dates | 19,570 | 18 | 29 |
| First runs, 15–19 | 17,595 | 19 | 29 |
| Later runs, 15–19 | 17,585 | 21 | 27 |

The 31 series include 29 conductivity and two salinity records. Eleven
gauges supplied starting data when usable. The First Mallard salinity
record shares a location with a conductivity input. At the other 19
series we won 16 of the primary comparisons. Observations after issue
are used only in scoring. The control is [the previous public solver](../twentyseventh/).
Both models share inputs. These are replays with overlapping periods on
dates used in multiple experiments. Verify on new issued forecasts
before generalizing. Holding the last reading constant beat the new
calculation in 18 of the 24 series with complete starting readings.

The worst deterioration against the control in any of four lead windows
and four groups was 3.88% at Hunter Cut on day two of the later starts.
The earlier western trial with 30 wins failed at Montezuma Slough.
The [branch limits](junctions.md) protect the slough by stopping each
western update before the branches merge. The three remaining primary
losses are Grizzly Bay (2,264.51 vs 2,248.52 µS/cm), Port Chicago
(3,313.11 vs 3,313.05) and Martinez (3,863.07 vs 3,862.49).

## Salt transport

* Both Mallard gauges together at 48–119 hours improved from 1.137 to
  1.031 PSU. First Mallard fell from 1.085 to 0.911 and Second Mallard
  from 1.186 to 1.137. DSM2 scored 3.117 together. The last reading
  scored 0.728. There is still a fresh bias of 0.707 PSU. Counting
  hours after both publications gives 1.049 vs 3.135 for DSM2.
* At Middle River in the first 6–23 hours, the typical conductivity
  range was 55.50 µS/cm at the meter, 14.84 for Sturgeon and 6.30 for
  DSM2. The [two-stream trial](pulse.md) gave 26.39, improving mean
  absolute peak error from 27.58 to 20.60 but worsening the low from
  10.08 to 11.76. RMSE fell from 14.21 to 13.18 early but rose from
  16.53 to 21.93 at 48–119 hours, with another 9% loss at Victoria
  Canal. Stop at the primary test. The selected regional change scored
  16.33 at Middle River in this longer window. The pulse is unresolved.
* For the promoted settings, water hashes match the control. Every
  update books its own conductivity times volume. In the 30 starts
  the largest unexplained residual after independent junction accounting
  was below 1.6e-12 of starting inventory. The accounting checks the
  transported quantity. It does not establish that conductivity is a
  linear measure of salt mass.

The [wet-volume trial](shoals.md) worsened primary Grizzly Bay error to
2,277.34 µS/cm, despite its development gains. Keep the original broad
bay dispersion. The different results across dates make a fresh test
important.

## Water

The water comparison is a separate map check against the paired
20261227T0215Z.r2 archive. Use common quarter-hour samples in the
preceding week. For levels use matched channel IDs within 1 km and
remove each series mean. Exclude four locations served by the Bay.
For discharge use the six configured channel checks. The two solutions
are within 5% at all 26 gauges. Sturgeon has lower unrounded RMSE
at 9/20 for level and 4/6 for discharge. Water is unchanged by this
promotion. Run `python water.py` to score the matched records.

In isolated solver trials on Dec 5–10, allowing strips of different
depth to carry water in parallel worsened the largest northern and
southern station errors by 29% and 38% respectively. Additional drag
at northern bends worsened Georgiana Slough flow by 11%. Using the
southern bends alone raised the number of water level wins from 9
to 16 on Dec 15–25 in the channel-end replay. It also lowered flow
wins from two to one and raised median relative discharge error 0.58%.
Do not promote. This experiment uses the mean of the two ends,
a different period and inputs from the map comparison.

## Reproduction

Run `python decisions.py` here with the standard library. This verifies
the archived comparison, tests every promotion condition and prints
each station. See [the protocol](protocol.md), [marsh](marsh.md),
[regional](regional.md), [follow-up](follow-up.md) and [shoal](shoals.md)
choices. The large paired file contains each model on each common hour.
`pulse-matched.csv.gz` covers only the primary starts. The inventory
files contain the checksums, the starting increments, the recorded
skips and the transport budgets.

To recalculate on Linux, use the private input cases and observation
ledger described in [the original replay](../twentyfourth/). Set
`PYTHONPATH` to the repository's `python` directory. Run
`python run_trials.py REGION CASE LEDGER NEW_WORK` once per case and
`python pair.py WORK_DEC02 WORK_DEC20` in a disposable checkout. Use
trusted local work directories only. The archive is sufficient for
rescoring without the private inputs.
