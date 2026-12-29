# Can a lower error survive a gauge moving, drifting or losing a day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-censor-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A single excluded launch cannot explain the mean benefit of the variability mixture. The same result fails the individual gauge check.

## Question

A useful point forecast should withstand realistic instrument loss, especially when the site is remote.

## Method

For all selected point products shift the starting readings ±3%, ±15 minutes and omit the latest complete day. Keep exactly the same late scoring dates, show the original reference for each mask and separately exclude each station and each launch. Audit the impact on both week-two error and the number of wins relative to holding. Treat the clock and scale as challenges and preserve failed forecasts.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

Omitting each launch in turn left at least 20.21 µS/cm mean improvement for the mobile predictor. Omitting a whole meter left at least 18.40. The standard mean fell by 26.85, with nominal individual losses above 5% still present.

The earlier −3% and +3% cases gave 412.5 and 403.6, shifting earlier or later gave 407.1 and 405.0. Suppressing the last day gave 406.0. The fixed half blend instead worsened to 442.8 with the outage.

The last-day outage leaves inadequate earlier measurement coverage for a warmup bias correction. Those estimates reverted to the original forecast. The outage stress uses only six available days of the same preceding week.

## Physics

Sensitivity is different for a persistent scale change and a missing recent tidal cycle.

## Prediction

The variability estimate improves most mean comparisons without protecting the tail of the distribution.

## Decision

Retain the missing-day fallback and keep the product out of service.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-censor-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-censor-20261229.json)
