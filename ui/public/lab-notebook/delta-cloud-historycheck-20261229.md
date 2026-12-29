# Can yesterday warn us that a station's last reading is misleading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-historycheck-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Scoring the last reading on earlier days improved the mean more than checking a predicted change alone.

## Question

A replay of earlier days may expose a local prediction that only works at a particular phase.

## Method

Within the seven earlier days, omit the last one, two and three days in turn. Predict the following 24 hours with the final reading, the past daily mean and a damped two-harmonic tide. Compare the simple proxies to the held reading on the same times. Use the smallest alternative squared error over their sum as a soft measure of trust in holding. Also try a unanimous sign rule on whole omitted days and a day-by-day coefficient. No future observed flow.

## Measured

Freeze all formulae and eligibility rules before computing paired results. Require at least 126 of 168 preceding hourly slots and a recent reading, then at least 24 paired target readings. Show week two, day 14 and seven original veto periods. For candidate transfer require improved mean and median, no loss in held-reading or standard DSM2 wins and no station-period more than 5% worse. Evaluate the eight omitted gauges separately and only use their own earlier history in a clearly identified point-product comparator.

## Results

Day-specific reliability gave 400.45 µS/cm versus 433.93 originally, with 179 improved starts and 123 wins over holding. The pooled earlier check gave 401.55. Requiring unanimity raised the mean to 434.37.

The day-specific comparison beat DSM2 in 12 of 15 and 18 of 21. The wider mean was 837.19 against 859.41. Twenty-one whole starts still worsened more than 5%. The largest increase was 292 µS/cm.

## Physics

Earlier 24-hour trials reveal whether the station is usually moving. They cannot anticipate every change of regime.

## Prediction

This is a lower average price for treating some gauges incorrectly, not a safe network-wide rule.

## Decision

Withhold the unrestricted blend. Test time limits and outlier protection.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

This predicts what the sensor may read. The water, temperature, salt mass and station-independent maps are untouched. The conditional model uses later field boundary values. The cadence and availability of earlier observations are reconstructed. Seeing the same six cases repeatedly is development, not blind validation.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-historycheck-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-historycheck-20261229.json)
