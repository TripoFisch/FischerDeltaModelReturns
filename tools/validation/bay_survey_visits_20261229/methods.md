# How the field reports are compared

The [original comparison rules](design.md) and the [USGS migration guide](https://api.waterdata.usgs.gov/docs/ogcapi/migration/) distinguish component measurements from a published discharge or gauge height. A station can have several measurements in one field visit. A single measurement can have several channels. The whole-river record can come from the same instrument readings, so an accounting match is evidence about how the water was totaled. It cannot validate a numerical forecast.

## Identity and order

The basic measurement group is station, visit identifier, measurement number and exact time. Link a field discharge and stage separately to each group with station, visit and exact measured time in UTC. Keep missing records, ties and off-clock exclusions. Secondary comparisons extend the tolerance to 15 and 60 minutes only where the nearest association works in both directions. Neither a matching value nor an expected difference is a join key.

The opt-in identifier test keeps a stable source collection and feature identifier across revisions. It preserves distinct components at the same timestamp, blocks uncertain revisions and counts incomplete records separately. An immutable source archive remains necessary. Overlapping pages, reversed arrival, random arrival and full duplication must give identical results. This test makes no change to the application database.

## Arithmetic and uncertainty

Compare the field measurement to the signed sum of measured channels, gross flow, largest magnitude component with sign, mean and the first and last entries. Keep observations in cubic feet per second for the rounding check. Sum the half-widths of the final written digit separately for each component and the field value. Also test a coarser three-significant-digit interval and fixed one and five percent comparisons with a floor of one cubic foot per second for the denominator. None is an estimate of real measurement accuracy.

The reversed component check reports volume and a conditional momentum calculation using reported cross-sectional area and velocity. Opposing velocities can have nearly zero net transport but still contribute momentum. A measured velocity rounded to zero, an unknown orientation, or different cross sections can invalidate the calculation. Do not infer salt exchange from a signed discharge alone.

## Supplied stage and discharge

Fit only surveys through 2022, excluding simultaneous components from the stage test. Hold 2023 and 2024 as separate, previously examined comparisons. The baseline is [Sturgeon's cross-section fit](../../../python/fdmr_plugins/river_routing/channel.py) evaluated at the observed discharge magnitude. The other methods use a median area, a nonnegative linear fit to stage, an integrated linear width relation, or constant width and the median estimated bed elevation. Area and width use SI units throughout these tests. Stage has to come from the same station and exact field time. A survey offset can change which cross section that stage represents.

Fit at least eight different earlier visits and require two later visits for a station to count. Score the square root of the equally weighted mean squared logarithmic area ratio. Give each visit equal weight within a station and each supported station equal weight. Exclude nonpositive predictions from every matched score and retain exclusion counts. Report sensitivity to station omission, known matching survey offsets and extrapolation. An implied bed change can reflect a change of position or reference level. It does not prove erosion or a datum shift.

The separate order comparison fits earlier observations as in the timestamp store and then in reverse order. A third fit omits conflicts. A fourth conditionally combines simultaneous positive channels only when offsets agree and the field total overlaps the signed sum's rounding interval. Summed width and area in that case are a diagnostic of grouping, without deciding that the channels share a physical section. No supplied measurement here establishes prospective flow skill.
