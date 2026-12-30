# How much influence should each water thermometer have?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-influence-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Combining a thermometer's own reading with an estimate from connected stations reduced forecast temperature error by 6.2%. It improved all six station averages even when local readings were withheld. Holding the latest measurement still gave a smaller error overall.

## Question

Can we limit the influence of a temperature sensor using observed variability and modeled water renewal, and carry a useful correction through a full forecast?

## Method

Compare each station with its model channel during the initial 25 hours of warmup. Apply one heat update after those 25 hours, then continue with the original solver. Preserve all flows, geometry, weather, source temperatures and the subsequent forecast clock.

Use the earlier upstream calculation to apply each station's average difference. Also test a version that reduces the correction when the difference is less consistent over the 25 hours. The consistency weight is the squared mean difference divided by the mean squared difference.

For a third estimate, reconstruct each donor using the other stations. Combine the two estimates using the consistency of its own reading and a simple estimate of how much initial water remains after the flow passes. Then reconstruct the upstream state from the revised station estimates.

## Measured

At six thermometers across seven historical starts, compare the final 25 hours before issue and then the measured temperatures through 332 to 334 hours after issue. Give stations equal weight within each start and give each start equal weight overall. Report root mean square temperature error and use identical readings for the holding comparison.

Check the stronger test by excluding one western and one inland station together, then scoring each thermometer only from the replay that omitted its pair. Any failure in the pre-issue or post-issue protection checks prevents promotion.

## Results

Across 50,954 temperature readings after issue, the original model missed by 1.032°C. Using all available measurements in the unrestricted upstream estimate lowered error to 0.938°C. Using only consistency to reduce a thermometer's influence gave 0.939°C. Combining local consistency, water renewal and an estimate from other stations gave 0.969°C.

All three updates improved every station average and all seven starts with the local observations included. All reduced error on day one, days 2–7 and days 8–14. With the combined update, western error fell from 0.762 to 0.691°C and inland error from 1.325 to 1.269°C.

The combined update with all eligible donors reduced day one error from 0.896 to 0.774°C, days 2–7 from 0.888 to 0.811°C and days 8–14 from 1.081 to 1.035°C. Forecasts ended after 332 to 334 hours, leaving part of the last day unscored.

On September 18 at Rio Vista, the original forecast missed by 0.221°C. Both the unrestricted and consistency-only estimates gave 0.233°C, each just above the 5% loss limit. Their errors in the final warmup window were almost 40% higher than the original.

At that restart the local difference suggested cooling by 1.038°C. It was highly consistent, but the other thermometers suggested warming by 0.207°C. Allowing for water replacement gave the local estimate 29.4% weight. The combined update cooled the water by 0.159°C. Rio Vista error rose by 3.0% in the last warmup window and 0.5% after issue, within the limits.

The same rule sometimes sharply reduced the contribution of an inland reading. At Old River the mean direct weight was below 0.5%. With all eligible donors, the combined update lowered overall error by 6.2% versus 9.1% for unrestricted reconstruction.

When pairs of stations were withheld, the combined update reduced full forecast error from 1.032 to 1.000°C. It won on five of seven starts, lowered the average error at every station and improved both regions. Both donor configurations lowered the mean error even after dropping any single start.

In the last 25 hours of warmup the combined update lowered error from 0.922 to 0.773°C with all eligible donors and to 0.859°C with pairs withheld. With Rio Vista and Old River withheld, September 18 Rio Vista error rose only 1.3% at the end of warmup and less than 0.1% after issue.

On the 50,345 readings shared with holding the latest measurement, the original calculation gave 1.015°C, unrestricted reconstruction 0.922°C and the combined update 0.953°C with eligible donors or 0.987°C with pairs withheld. Holding remained better at 0.847°C.

The 49 water calculations reproduced all seven original controls, the earlier unrestricted warmup and the same station clocks. All heat transport and update checks passed.

## Physics

A thermometer can be consistently different from the modeled channel and still have limited value for the water that arrives later. Accounting for renewal reduced an excessive correction at Rio Vista. The same approximation may discard too much information in inland channels.

## Prediction

The unrestricted reconstruction produced the largest average improvement after issue, but it exceeded the September Rio Vista safety limits. The combined method met every predeclared safeguard with local measurements included and withheld. Holding the last measurement was still more accurate overall.

## Decision

Advance the renewal-weighted estimate to independent testing. Check whether it still helps with gauge data as actually published, seasonal changes and an archived weather forecast. Do not deploy it or the unrestricted and consistency-only variants.

## Limitations

The early updates use measurements timestamped no later than the 25-hour restart. They were retrieved afterward. These are historical diagnostics on seven development dates, and their real-time availability is unknown.

The estimate of how much water remains assumes a fully mixed channel and uses the net flow not paired by a reversal at each opening. It does not resolve individual water parcels. A steady but faulty sensor could also receive a high consistency weight. No individual error bars for the instruments were available.

## Reproduction

The guide gives a public comparison check and instructions for the original water and gauge archives. The original and unrestricted upstream controls are verified before estimating any gain.

## Record history

- 2026-12-30 · Registered two ways to limit donor influence, prior controls and a full forecast test before examining outcomes.
- 2026-12-30 · The combined update passed the checks with eligible donors. The stronger average gain from unrestricted reconstruction still exceeded both September Rio Vista safety limits.
- 2026-12-30 · Verified all 49 calculations and all three withheld pairs on every date. The combined estimate met the pre-issue and forecast safeguards with and without local observations. Retained it for independent research only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-influence-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-influence-20261230.json)
