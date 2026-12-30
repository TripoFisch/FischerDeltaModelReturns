# How far ahead does the shared temperature signal help?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-thermal-horizons-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Nearby temperatures helped for one hour. Repeating yesterday's change was more useful at three, six and twelve hours. Holding was better at a day.

## Question

Does the one-hour thermometer-only gain survive longer leads, stale neighbors or exclusion of the discovery pair?

## Method

Repeat the seven historical starts at one, three, six, twelve and twenty-four hours. Compare the full peer set, removing the two original stations, and delaying other readings one hour.

Keep the target out of its peer median. Score hourly launches and nonoverlapping windows separately. Use the same five transfer sites and compare holding with adding yesterday's change over the same hours.

## Measured

There were 9,195 one-hour pairs. At six hours there were 9,030 pairs from hourly launches and 1,518 nonoverlapping windows. The original one-hour comparisons reproduced exactly.

## Results

At one hour the full peer estimate scored 0.10602°C, removing Turner and Rough and Ready Island scored 0.10636°C and delaying neighbors scored 0.10843°C. All beat 0.10973°C holding.

At six hours the peer estimate scored 0.27631°C and holding 0.29869°C, but yesterday's change scored 0.19064°C. That simple daily comparison also led at three and twelve hours under both launch schedules.

At twenty-four hours the full peer estimate lost to holding on every start, averaging 0.29722°C against 0.26449°C.

## Physics

A difference in local rates of thermal response may be useful for a few hours while long-range cycles and weather require other inputs.

## Prediction

The shared response has short-term promise. The longer comparisons favor retaining a strong daily-cycle baseline.

## Decision

Do not extend the same peer response through a day. Compare short-lived peer information with daily heating and archived weather on future issue-time records.

## Limitations

The same seven periods are reused. Hourly launches overlap at longer horizons. A fixed launch interval can sample different parts of a daily cycle. No archived publication clock confirms timely receipt.

## Reproduction

Run review_velocity.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Extended the promising one-hour test. Retained longer failures and the stronger daily control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-turner-thermal-horizons-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-turner-thermal-horizons-20261230.json)
