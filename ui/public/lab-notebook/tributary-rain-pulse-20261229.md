# Can a six-hour travel calculation recover a peak missed by daily runoff?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-pulse-20261229.html) · Weather and runoff · 2026-12-29 · completed

The channel-speed experiments worsened the forecast despite striking day-14 scores.

## Question

The first daily rainfall model and soil reservoir both got the November 18 forecast peak a day late. Can physically grounded routing across six-hour rain pulses correct timing without breaking other days?

## Method

Preserve the primary fitted linear and soil reservoir rainfall-to-excess gain. Use six-hour GEFS accumulation, disaggregated uniformly through each interval, to drive a triangular response whose mean travel time is one-half the traced drainage length divided by five-thirds the pre-2023 measured flood velocity. Fit a second fixed-lag control at 12 hours and a dynamically shortening wave sensitivity using forecast inflow magnitude and the fitted pre-2023 velocity relation. Route delayed releases explicitly beyond the forecast cutoff and close the resulting depth balance. Use the original daily junction downstream. If physical measurements cannot be reconciled keep only the 12-hour version. November 2024 issues on 11, 14, 16, 18, 19, 20, 22 and 25. Challenge issues each Tuesday from January 3 through February 21 of 2023, eight in all. If an archive is unavailable keep its issue as missing. If one or more challenge forecast archives lack HEFS or GEFS, also examine the same January and February day numbers in 2024, separately as further development after locking the tests. Rain messages only on November 11, 18 and 22 and challenge January 3, January 10 and February 21. No late substitution. The fixed limited samples include overlapping storms. None are independent weather realizations.

## Measured

Use all matched daily means. Compare the same issues, station and elapsed verification days with previous-day means and a raw reading held if available. Compare independent forecasts additionally with NOAA mean HEFS and deterministic on exact common coverage and point identity. Also test the HEFS median. Require lower MAE and RMSE over all 14 days and separately week two, no higher day-14 RMSE or 90th percentile absolute error and no gauge over 5% worse than each primary control. Show support counts, timing and total water. Assess 80% interval width and actual coverage where available. Missing data stay missing. Report the real issue support of each baseline. No replacement on exploratory results.

## Results

The fixed 12-hour, mapped and variable-speed linear pulses gave winter RMSE about 175.9, 176.6 and 184.8 m³/s, compared with 159.6 for the simpler daily response.

The mapped version scored 22.9 on day 14 alone, based on only 12 values, while week-two error reached 213.5 against 172.6 for the daily rule. Repeating the timing trials with a soil reservoir worsened the full winter result further.

## Physics

Every modelled storm increment was accounted for before, inside or beyond the window. Outlet-current speed cannot determine hillslope delay and floodplain retention.

## Prediction

A correct incremental water balance and a small last-day error did not translate into better forecasts over time.

## Decision

Reject the tested fast-wave rules. Diagnose distributed storage and rain timing independently.

## Limitations

Sturgeon 2.1.3, Bend Bridge and the contributing rivers. Exploratory flood forecasting. Nov 2024 is the known failure. Fit only pre-2023 USGS approved daily observations. Reserve Jan-Feb 2023 station comparisons until code freeze. Do not consult 2025 or protected records. The 12 UTC forecast day starts at 08 UTC the following morning, a 20-hour allowance to receive the forecasts. Require source updates before launch. Hold observations to 10 UTC of the nominal issue day or earlier. Archived times cannot prove live receipt or historic observation revisions. No operational changes.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_rain.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tributary-rain-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tributary-rain-pulse-20261229.json)
