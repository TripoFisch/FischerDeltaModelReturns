# A smaller swing helped at Rio Vista and hurt at Grant Line Canal

The forecast archive has hourly salt values for roughly two days. Most later values are six hours apart. At that spacing, a high reading followed by a low reading can tell us little about when the peak occurred. A twelve-hour sine wave can even go completely unseen.

At Rio Vista we could reduce error by damping the swings without shifting their timing. At Grant Line the same treatment increased error. None of the three alternatives passed the [registered tests](plan.md). We kept the issued model unchanged.

## What we could recover

We used the same pre-existing channel sections and the continuous mixture of travel delay and storage from the [earlier transfer study](../delta_width_transfer_20261231/README.md). We computed the alternatives from each Sturgeon forecast in isolation before matching to DSM2 or gauge readings. The algorithms can use forecasts for future hours from that same publication.

* The seven-day method fits the principal lunar tide over a moving week. The long fit uses the whole available record. Both project out the daily mean, a daily oscillation and the alternating signal that a twelve-hour tide could produce. Both apply the prescribed change to the lunar component.
* Smoothing estimates how far the current forecast differs from its neighbors. The factor accounts for the phase step between samples. This only changes the strength of the signal. At each end we have one neighbor.
* Each change preserves the four-point daily arithmetic mean and keeps concentrations nonnegative. Missing hours stay missing. This gives no guarantee about salt mass or transport with the tide.

We tested recovery on the first two days by comparing each six-hour change with the [hourly change](../delta_tidal_shape_20261231/README.md) at the same four times. The hourly change used all available hourly predictions. Only the four six-hour samples per day were visible to the sparse method. We removed the four-point mean from the reference change and divided the root sum of squared differences by the root sum of squared reference changes. A ratio of 1 is what we get if we change nothing. This tests recovery of a prescribed response. Gauge accuracy is a separate question.

| Method | Grant Line day 1 | Grant Line day 2 | Rio Vista day 1 | Rio Vista day 2 |
| --- | ---: | ---: | ---: | ---: |
| Seven days | 0.42 | 0.29 | 0.40 | 0.32 |
| Fourteen days | 0.33 | 0.33 | 0.91 | 0.78 |
| Smoothing | 0.83 | 0.77 | 0.95 | 0.84 |

Only 16 of the 24 launches had all 56 required points, below the required 20. All 16 came from December 9 through 16 UTC. Results below include the eight earlier launches unchanged. Prisoners Point and Montezuma Slough also kept their original forecasts because we could not confirm the geometry assignment under the same rules as before.

## Comparison with measurements

We reproduced the [original paired report](../delta_halfday_20261231/README.md) at midnight UTC on December 31, 2026. It has 67,679 paired forecasts and measurements. The 23 conductivity records contributed 51,890 matched pairs and the two salinity records another 4,528. We retained all of them. Flow was a control only.

The table gives root mean square error in µS/cm. Every candidate used the same hourly change for the first two days of eligible launches. The three alternatives then used the six-hour change for the remaining days. The two-week error counts every available pair equally, including the more frequent early hours.

| Site and period | Sturgeon issued | Seven days | Fourteen days | Smoothing | DSM2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Grant Line, days 3–14 | 130.04 | 129.91 | 129.41 | 132.19 | 128.39 |
| Grant Line, day 14 | 135.18 | 135.94 | 134.85 | 135.26 | 133.63 |
| Grant Line, all days | 122.18 | 122.28 | 122.01 | 123.50 | 120.94 |
| Rio Vista, days 3–14 | 160.18 | 156.26 | 154.15 | 147.76 | 157.27 |
| Rio Vista, day 14 | 215.41 | 219.46 | 209.52 | 192.96 | 211.70 |
| Rio Vista, all days | 140.75 | 137.42 | 136.22 | 132.61 | 138.13 |

Each site had 2,264 comparisons using 483 distinct readings. Day fourteen had 81 comparisons and 59 readings. Three launches had only one comparison that day. Of the 81 comparisons, 64 qualified for a change. On the 66 comparisons at Rio Vista with a confirmed pre-publication observation, holding it gave 116.95 against 197.74 with smoothing. Across all days at Grant Line the smoothed alternative scored 122.24 against 244.18 for holding over 2,079 comparisons.

Across 23 conductivity sites, smoothing and the early correction lowered the average of station errors from 448.94 to 445.68 and the median from 81.45 to 81.38. Emmaton and Antioch together contributed about 82% of the net decrease. It beat DSM2 at 11 sites, up from seven. It still beat holding at only six sites. Both salinity stations in PSU beat DSM2 and lost to holding under all methods over the whole interval.

## Are the early launches different?

After seeing the support failure we registered a [separate check](supplement.md). Each of the eight earlier launches had 13 complete days. We used only those days to compute additional changes. We retained original forecasts for partial days. Every day-fourteen station score stayed exactly the same. The strict result above still stands.

On the eight added launches, the seven-day response improved whole-period Grant Line error from 137.17 to 135.80 against 136.36 for DSM2. On the original 16 launches this method made whole-period error slightly worse. Reversing which launch dates are included can change the verdict.

With all 24 launches supported for at least 13 days, the seven-day response gave 121.77 at Grant Line, behind DSM2 at 120.94. Smoothing now gave 128.98 at Rio Vista and 123.84 at Grant Line. It beat DSM2 at 12 of 23 conductivity sites. For Rio Vista the smoothing recovery ratio on day one was 1.05 on the eight added launches, worse than doing nothing, even though it improved measured accuracy over all days on those same launches. Recovering an assumed timing change more faithfully did not establish better forecast skill.

Before changing the model we need a separate run retaining the original hourly predictions throughout the fortnight, a direct test of the balance of inflowing and outgoing salt, and additional independent tides. The 24 forecasts overlap and reuse many of the same readings. These results do not describe current production forecasts.

## Reproduce

Use the same frozen forecast ledger and observation database as the paired report. From the repository root set the store path, choose fresh output folders and run the following commands.

```sh
v=tools/validation
q="$v/delta_sparse_tide_20261231"
export PYTHONPATH="python:$v:$q:$v/delta_tidal_shape_20261231:$v/delta_width_transfer_20261231"
python -m pytest -q "$q/test_sparse_wave.py"
python "$q/grade_sparse.py" "$store" strict
python "$q/grade_sparse.py" "$store" partial --partial
```

* clock.csv records each publication and how many forecast points qualified for the sparse fit. Zero means the method abstained.
* recovery.csv records the early timing recovery ratio. Energy and squared error are sums over four-point blocks.
* stations.csv and totals.csv follow the [earlier definitions](../delta_tidal_shape_20261231/README.md). The early rows change only the supported early days. The eligible_late column counts comparisons on days three through fourteen eligible for each trial. The within column removes daily mean errors within each publication. A day with one point therefore contributes zero to that diagnostic.
* screen.csv records each predeclared criterion. A value of one means a pass. The strict minimum launch count applies even to good recovery ratios.
* In partial, added_recovery.csv and added_stations.csv isolate the eight launches added to the sensitivity check. These give the additional contributions directly. Their unchanged fourteenth-day comparisons are included in the scores.
