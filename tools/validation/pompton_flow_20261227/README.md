# Does including both branches improve Passaic flow forecasts?

**The two-branch replay beat holding the last measurement in both
periods, but NOAA was more accurate overall in each.** Adding the
Pompton helped some December forecasts. Assuming that water arrives
six hours later gave too much flow in autumn and too little in
December. We have no case for changing the live river input.

These are three separate tests registered on December 27, 2026 UTC
on `511ae26e598d03b74908300d948636552164c830`. The original [coverage check](../pompton_20261227/README.md)
failed at 48 hours. We set a shorter comparison before looking at
autumn flows. December had already been studied. The upstream inputs
are [archived National Weather Service forecasts](https://mesonet.agron.iastate.edu/request/hml.php).
Only the agency issued these forecasts. The transfers below are
offline calculations. An issue time in the archive cannot tell us
exactly when Sturgeon received each file.

## 1. Test both branches against measured flow

For the [42-hour transfer test](protocol.md) we used forecasts for
[Pine Brook](https://waterdata.usgs.gov/monitoring-location/USGS-01381900/)
and [Pompton Plains](https://waterdata.usgs.gov/monitoring-location/USGS-01388500/)
issued 6–36 hours before the first daily NOAA forecast at
[Little Falls](https://waterdata.usgs.gov/monitoring-location/USGS-01389500/).
Together the two gauges drain 704 of the 762 square miles above
Little Falls. Their sum uses neither a Little Falls forecast nor
a measured flow. The forecast and observation at Little Falls
serve as the competitor and the verification target respectively.

We checked the same seven times per start against USGS measurements,
with no interpolation of the observations. In October and November
we required a reading aged 6–12 hours with source modification time
no later than issue for the held control. In December we used the
[stored pre-issue readings and matched observations](../green_passaic_20261227/later-pairs.json).
The main test assumes six hours of travel on each branch. Of 61 autumn
starts, November 23 failed the forecast series check. Of ten starts
on December 14–23, three lacked suitable earlier inputs.

Errors are in m³/s. The first three error columns give root mean square
error (RMSE). Lower is better. The last two give mean error and the
middle 80% of individual signed errors of the sum, forecast minus
observed. A positive value means too much flow. Hours repeat across
forecasts, so the distinct hour count is smaller than the pair count.
These are historical spreads on the tested dates, not prediction limits.

| 2026 period | Hours ahead | Pairs | Distinct hours | NOAA | Held | Sum | Bias | 10th to 90th |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Oct–Nov | 1–24 | 240 | 236 | 4.87 | 10.40 | 8.44 | +2.85 | −3.00 to +10.02 |
| Oct–Nov | 25–42 | 180 | 178 | 7.39 | 14.83 | 11.58 | +4.14 | −5.69 to +11.72 |
| Oct–Nov | All | 420 | 246 | 6.08 | 12.49 | 9.91 | +3.41 | −3.79 to +10.93 |
| Dec | 1–24 | 28 | 24 | 9.17 | 18.72 | 13.38 | −5.46 | −27.35 to +11.33 |
| Dec | 25–42 | 21 | 19 | 13.37 | 31.20 | 7.89 | −4.03 | −8.98 to +6.51 |
| Dec | All | 49 | 33 | 11.17 | 24.85 | 11.36 | −4.85 | −15.04 to +11.04 |

The sum beat both controls on just 4 of 60 autumn starts and 1 of
7 in December. Per-start RMSE ranged from 0.50 to 30.06 in autumn
(median 4.02) and 5.94 to 18.31 in December (median 7.28). With
12 hours of travel on the Pompton the respective errors were 10.25
and 13.60. Only five December starts then qualified. Lowering the
minimum autumn reading age to two hours did not change the decision.

We also tested adding the forecast *change* since the last reading.
On the 57 autumn starts where we could calculate that change on both
branches, using Pine Brook alone gave 7.60, using both gave 8.27,
and NOAA gave 4.91. The corresponding values on four December starts
were 21.86, 12.97 and 13.98. Four is below the six required, and
the first day still failed. These subsets exclude cases where the
earlier reference falls outside a forecast. [All starts, matched
rows, alternative delays and decisions](comparison.json) are retained.

## 2. Where did the difference arise?

The [error budget](budget.md) uses later USGS readings on the two
branches solely to check frozen predictions. All 469 pairs had both
measurements. The gap between measured incoming flow six hours earlier
and measured outflow includes the remaining 58 square miles, travel
time, storage, diversions and measurement error. It cannot identify
any one of those processes.

| Contribution | Oct–Nov mean | Oct–Nov share | Dec mean | Dec share |
| --- | ---: | ---: | ---: | ---: |
| Pine Brook forecast error | +2.44 | 39.5% | +10.27 | −24.7% |
| Pompton Plains forecast error | −0.10 | 29.3% | −3.89 | 31.6% |
| Gap between measured inflow and outflow | +1.07 | 31.3% | −11.23 | 93.1% |

Each share sums the product of one contribution and total error
and divides by total squared error. In December Pine Brook's
overprediction partly offset the missing water. This explains the
negative share. The RMS size of the gap rose from 5.29 to 15.60.
It dominated December but failed the autumn test even after weighting
each target hour equally. [Neither weighting](budget.json) identified
a single cause to address across both periods.

## 3. Does a temporary adjustment help?

We [registered a fresh replay](adjustment.md) in April through
September. We corrected the sum by the difference at the latest
eligible reading and let that correction shrink exponentially, to
about 37% after 12 hours. We compared this with leaving the entire
correction in place, using no adjustment, holding, and NOAA.

The archive contains all seven target measurements on 76 otherwise
eligible spring starts, but the earlier readings had modification
times in August. We cannot show which values were known at issue.
The other 15 starts failed the official series check. **Zero spring
starts qualify.** Of 91 summer starts, 60 lacked a verified starting
reading, two failed the official series check and one lacked suitable
older inputs. Another four or five lacked a reference within those
inputs. All usable dates fall in September. Neither period has 30
starts or 12 in each half.

| Minimum reading age | Starts | Pairs | Distinct hours | NOAA | Held | Sum | Full correction | Fading correction | Beat both NOAA and held |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 hours | 24 | 168 | 105 | 12.39 | 16.90 | 18.30 | 17.90 | 17.99 | 4 |
| 6 hours | 23 | 161 | 104 | 12.50 | 18.79 | 18.03 | 18.49 | 18.01 | 3 |

With the six-hour delay, fading gave a middle 80% error range of
−3.22 to +6.82 m³/s, but one start had an RMSE of 54.58. A few
large misses matter. [The full checks](correction.json) include both
lead bands and all excluded starts. **Reject this adjustment.**
Archive gaps preclude a seasonal claim, and the eligible starts
missed the required improvement. Nothing here tests later leads,
issued Sturgeon skill, habitat quality or fish catch.

## Reproduction

Run these commands offline in this directory with Python 3.11 or newer.

```sh
python route.py
python components.py
python correction.py
```

The [prior forecast series](../pompton_20261227/upstream.json),
[autumn outlet readings](flow.json), [upstream checks](incoming.json)
and [earlier forecasts and measurements](earlier.json) preserve
the source receipts and data needed for each calculation. To repeat
the extracts, pass each script its corresponding capture folder
with fetch.jsonl and the original named files. New retrievals can
differ. The [regression tests](../../../python/tests/test_pompton_flow.py)
verify issue cutoffs, supported endpoints, error cancellation,
decay and all three archived reports.
