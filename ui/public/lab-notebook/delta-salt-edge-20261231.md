# Can the salt change already passing a gauge improve the next tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-edge-20261231.html) · Forecast verification · 2026-12-31 · completed

The incoming salt signal helped Mossdale but hurt Freeport. The earlier tide comparison improved the median across the original fortnight and made the later one-day forecasts worse. None of the four alternatives passed.

## Question

Does an ongoing shift in salt persist after publication, or will projecting its direction make matters worse?

## Method

Use the complete earlier turnover forecast and its original station history checks. Keep the same issued predictions as fallback when a turnover estimate is absent. Keep the exact forecast from 50 hours after publication onward. Reconstruct the pre-issue hourly record after removing the same fitted tide as in delta-salt-bands. No post-issue history or competitor information is allowed. For each station require at least five hourly medians in each of the four most recent six-hour blocks. Use the center of the latest block to replace the 25-hour median level while retaining the predicted oscillation. Fade back linearly between 25 and 50 hours from the last reading and always by 50 hours from publication.

Separately test motion of this new level. Estimate the most conservative signed change on the last two six-hour steps, taking zero when they disagree. Permit one additional step approaching that amount exponentially over six hours. In another variant require the third earlier step to agree as well. As an alternative to recent drift, estimate level change directly from differences against the same six-hour slice 25 hours earlier. Apply only half the median paired difference because the reference is a 25-hour level. Require five paired hours and the same four recent blocks. No selection by observed outcome.

Freeze all four variants. Compare RMS errors against the previous candidate, issued Sturgeon, DSM2, and holding the last observation when available. Score the same station starts and leads including all unsupported predictions. Show the full period, days 1, 2 and 14 and the two later windows. Also separate exact timing. For conductivity require lower errors at Mossdale and Freeport, a majority of stations improving on the old candidate and lower median error on day one and both later windows. Require no increase at the median on day two or over the full period and exact agreement on day fourteen. Inspect salinity separately. No promotion from this repeated historical sample.

## Measured

Forecast errors in conductivity and salinity units, directional change, matched coverage and wins by station against the original models and simple holding.

## Results

The lock covered 875 station starts. The recent record supported proposals for 782. The forecast at 50 hours and later is unchanged for every start.

Using the previous tidal phase cut median conductivity error from 21.71 to 20.43 µS/cm on day one and from 33.79 to 33.51 over the original fourteen days. Over that full period it improved 14 of 23 stations relative to the earlier trial and remained closer than DSM2 at 23 of 23. These are retrospective comparisons.

The same rule increased the median from 33.21 to 35.42 µS/cm on the latest one-day starts. It beat holding at 14 stations. Simply using the newest six-hour level reduced error at Mossdale by 12.74 µS/cm but raised Freeport error by 3.20 and the median by 4.56.

The one-step motion rule lowered the latest median salinity error at the two marsh stations from 0.52 to 0.45. It increased the original fortnight error from 0.87 to 0.88. Neither additional drift test removed the conflict between the two rivers.

## Physics

A recent shift could be newly arrived water, the local tide or a sensor response. Comparing the same part of the previous tide can reduce mixing of those signals. Six hours can still capture a change that will soon reverse.

## Prediction

Test four short-lived corrections. Require improvement at both river entrances and most conductivity sites without sacrificing later starts or day two.

## Decision

Keep the earlier candidate and live version unchanged. Test whether each site has previously carried these short-term shifts forward before applying one automatically.

## Limitations

The latest dates motivated this test. The method uses station history and cannot identify where a freshwater pulse originated. There is no independent holdout in these repeated historical forecasts.

## Reproduction

Use the original station forecast file and history ledger. Reproduce the edge digest before running the tests and comparisons in README.md.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the earlier candidate and live version unchanged. Test whether each site has previously carried these short-term shifts forward before applying one automatically.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-salt-edge-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-salt-edge-20261231.json)
