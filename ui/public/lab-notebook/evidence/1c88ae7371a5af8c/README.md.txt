# How old was the last reading we could prove was there?

An old snapshot is useful even after another download overwrites the receipt time of a measurement. The experiment accepts a specific archived value only if its fetch time is no later than the nominal forecast start. Earlier histories must also have been stored by that start. This does not use the new CDEC writer to alter any past record.

## Reproduce

Use the frozen 31 December coast and Delta observation archive at 00 UTC. Include the model python directory and the delta_tide_age, river_memory, salt_vintage and salt_provenance experiment directories ending in _20261231 on PYTHONPATH. Keep the matching report under delta_halfday_20261231. From this directory, using a new folder, run

```
python -m pytest -q test_salinit.py
python lock_salt.py STORE/ledger/sf-bay-delta.sqlite NEW_FOLDER
python score_salt.py STORE NEW_FOLDER
```

The first command after the tests opens only historical forecast and baseline information. It uses the existing 24 publication times and station list. No archived score enters a fit. For the additional periods it chooses the first eligible paired launch in each UTC half day before opening the verifying store. The final command checks the seal and reproduces the measured errors for both issued forecasts in every primary station-day cell before evaluating proposals.

## Reading the tables

Each row uses either conductivity in µS/cm or marsh salinity in PSU. Never combine these units. Regional RMSE is the median of station root mean square errors. MAE pools absolute errors over all matched points. Each station has its own issue count. The network starts and supported columns sum those station counts.

* The **all** view always includes unmodified issued values wherever the method could not run. The **eligible** view uses only starts with a usable fit and an earlier initial reading no older than 12.4206012 hours. The **older** subset requires that reading to be over six hours old. On that subset the six-hour method always falls back to the issued forecast. The **fresh** subset requires age at most six hours.
* **issued** and **DSM2** are the original pair. **hold** uses the latest proved pre-issue reading on the eligible population. It can differ from a baseline captured closer to publication.
* **six** and **period** estimate a tide with four constituents and add the slow change from the actual forecast. The starting level is the median of the past 25 hours after subtracting the fitted tide. The maximum change is limited to the recent 10th-to-90th percentile concentration range by scaling the trajectory. The only difference between these two trials is the allowable age.
* **damped** reduces that change by the ratio of residual variance to observed variance in the past seven days, capped at one. **tide** omits the change entirely. **logarithmic** computes both terms in log concentration, with a return to the original forecast where a log is undefined.
* **full** is the whole fortnight. The d01 through d14 groups are its individual days. **late** gives three days on the December 24–27 starts. **latest** gives one day on December 28–29 starts. Exact groups keep only readings with identical target and observation times.

We verified the three summary and error checks separately in checks.csv for each method and quantity. The safe column means no single station's error rose by more than 10% against the actual forecast. The hold test uses only the matched earlier-input group. Both median station error and pooled absolute error must improve. The real methods changed during the month, and overlapping pairs are not independent. This comparison concerns forecasts at stations. It does not update the mass of salt carried through a channel.

The public coverage.json is a JSON array of the 875 records in the original line-delimited receipt. For the exact coverage digest in seal.json, remove the enclosing brackets and the commas between lines, leaving one final line break. The private forecast digest is unchanged.
