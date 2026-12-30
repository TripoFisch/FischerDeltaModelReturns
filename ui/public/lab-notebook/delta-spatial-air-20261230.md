# Does mapping weather across the Delta improve water temperatures?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-spatial-air-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Using the weather stations closest to each channel helped explain why water temperatures behaved differently across the Delta. With distance weighting, the error fell from 0.772 to 0.742 °C on the seven starts with recent observations. The gain persisted when we withheld the target water thermometers. Large errors remained in the western Delta.

## Question

Can channel locations account for the opposite effects of western and inland air without choosing a weather station by water temperature error?

## Method

Use the earlier travel and archived weather control on the same seven dates. For each clock hour compare the local station pattern with the regional average over the seven days through issue. Give each station a weight proportional to one divided by its squared distance to the channel midpoint. Repeat with ordinary inverse distance and with only the nearest reporting station.

Use National Weather Service airport locations, the Rush Ranch weather station and the state historical channel map. Measure distances in meters in the map projection. Only stations reporting each weather variable can contribute to that field. Keep the regional control on the two Cosumnes extensions outside the state map.

Preserve the original river and drainage temperatures, water movement, wind, pressure and solar geometry. Apply local weather only to heat exchange at the surface. Repeat the inverse-square calculation with the target thermometer and its partner removed from the starting water calculation. Use identical atmospheric forcing for those repeats.

## Measured

Score matched quarter-hour water temperatures on the six earlier starts and separately on September 18. Compare results with and without local water readings for initialization, while checking the earlier local error limit and the heat balance.

Compute root mean square error in °C, giving each station equal weight within each start, then each start equal weight. Compare holding only where a recent water reading supports that comparison. The earlier weather reaches 334 hours, or 332 hours where the final water archive ends.

## Results

The state map located 551 of 553 model channels. When only the three airports reported weather, Travis accounted for 60% of the estimated contrast at Rio Vista and Stockton for 66% at Old River near Highway 4. These weights came entirely from the map.

On the six earlier starts, surface weather weighted by inverse squared distance lowered error from 0.759 to 0.728 °C across 43,000 measurements. Every lead group improved, including days eight onward from 0.841 to 0.807 °C. On September 18 all six stations improved, taking error from 0.850 to 0.816 °C across 7,954 measurements. Holding on that date was closer at 0.425 °C.

For context, on the 50,345 readings also available for holding, the seven-start mean fell from 0.772 to 0.742 °C. With pairs of thermometers excluded from initialization it fell from 0.849 to 0.816 °C. Holding scored 0.847 °C. Ordinary inverse distance scored 0.754 °C. The nearest station scored 0.726 °C, with larger individual misses. These last two alternatives used all eligible thermometers.

On September 18, the error at Rio Vista fell from 0.523 to 0.503 °C with inverse-square weighting and to 0.483 °C with the nearest station alone. With the thermometer pair withheld, spatial weather lowered error from 0.512 to 0.493 °C. All remained more than twice the original fallback error of 0.221 °C and exceeded the 5% limit.

After scoring, we checked the individual starts. The main method improved 32 of 40 station and start comparisons. Five worsened by more than 5%, all at Beldon Landing or Mallard Island. Beldon Landing on September 3 rose from 0.499 to 0.703 °C. Withholding pairs yielded 33 improvements and three losses above 5%. Using the nearest station had seven such losses, including a rise at Mallard Island from 0.335 to 0.592 °C on September 3.

August 19 supplied 71.5% of the net improvement across the seven starts when all measured temperatures were included. Leaving out that one start for a sensitivity check still reduced the mean from 0.747 to 0.736 °C. The regional averages worsened on September 3 and October 18. All original records remain in the main comparison.

## Physics

The weather field affected only exchange at the water surface. The original source temperatures and movement stayed fixed. All 42 spatial runs reproduced the required starting heat. The largest relative discrepancy in the heat and restart checks was below 4.4 parts per billion. The result supports a geographic difference in surface heating, but sparse stations cannot identify its cause.

## Prediction

The gain survived paired thermometer exclusions and appeared in all three lead groups. At Rio Vista on September 18, water was still 0.405 °C too warm on average. Across the six earlier periods the pooled cold bias increased from 0.146 to 0.169 °C. Regional improvement can conceal individual losses.

## Decision

Keep spatial weather as a research candidate. Leave the operational solver unchanged. Test movement of the marine air boundary and the duration of the station contrasts on independent starts before considering adoption.

## Limitations

These seven dates have already been used for model development. Retrieved weather and water reports may not have been available when the forecast would have been issued.

Three airports reported clouds. Rush Ranch has no cloud sensor in this archive. A sparse repeated daily contrast cannot represent all moving marine fronts. Each mapped channel has one atmospheric forcing point, even if long or winding.

The paired trial withholds the local water observations from initialization. Stations with real-time thermometers have information that would be missing in that trial. Holding uses the target reading whenever available.

## Reproduction

Run the independent comparison check against the earlier water and weather records. Rebuilding the model cases requires private archives and the matching channel shape file. The guide gives the input receipts and commands.

## Record history

- 2026-12-30 · Registered the spatial weather test, paired checks and safeguards.
- 2026-12-30 · Completed the seven starts with all three spatial weather methods and the paired inverse-square runs. No method met the September Rio Vista safeguard.
- 2026-12-30 · After scoring, checked individual station losses and the influence of each start. This supplemental analysis changed no acceptance criterion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-spatial-air-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-spatial-air-20261230.json)
