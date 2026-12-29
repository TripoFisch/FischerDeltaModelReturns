# How much of a week was in the temperature range?

One case is one station and one seven-day period from a particular forecast. We require seven daily means with at least 18 thermometer readings per day. The prediction always uses the full 24 hours. A day outside the range is an excursion in this report. These are project temperature indicators. They say nothing directly about fish abundance, safe conditions or a likely catch.

The 426 starts supply up to 10,224 station-weeks. Complete observations and predictions support 9,111. Of those, 6,873 also have enough prior weeks to estimate the forecast error distribution at the same lead. A new start can share up to six days with the previous start. Nearby stations see much of the same weather.

## How far off was the number of days?

The first table uses every complete week. Mean absolute count error is in days. The probability score is the average squared difference between the predicted chance of at least one excursion and whether it happened. Smaller is better. A deterministic answer gives a chance of either zero or one.

Indicator | Period | Weeks | Measured days inside | Hold error | Solar error | Seasonal error | Weather error | Seasonal probability score | Weather probability score
---|---|---:|---:|---:|---:|---:|---:|---:|---:
White · 9.0–24.0°C | Week 1 | 4,575 | 5.663 | 0.3370 | 0.3322 | 0.3084 | 0.2824 | 0.0444 | 0.0411
White · 9.0–24.0°C | Week 2 | 4,536 | 5.812 | 0.5170 | 0.4777 | 0.4083 | 0.3977 | 0.0600 | 0.0573
Green · 11.9–21.9°C | Week 1 | 4,575 | 4.007 | 0.6162 | 0.5705 | 0.5515 | 0.4868 | 0.0824 | 0.0741
Green · 11.9–21.9°C | Week 2 | 4,536 | 4.125 | 1.1325 | 0.9835 | 0.9008 | 0.8761 | 0.1451 | 0.1407

## Does it help to keep whole spells together?

We used the last 56 possible weeks with the same lead whose targets had finished strictly before each forecast. We required at least 20 local and 60 pooled weeks. For reflection, we use both the original errors and their negatives, changing the sign of the whole sequence together. The independent alternative uses the identical daily probabilities but assumes each day is unrelated to the others. An equal mixture gives half the weight to the local history and half to the full regional history.

These comparisons use the same eligible station-weeks in each row. A smaller probability error can accompany a larger count error. The last column counts gains over a local baseline that uses the earlier frequency of at least one excursion. A forecast should also be compared with the deterministic weather prediction.

Indicator | Estimate | Expected count error | Probability score | Gains vs local frequency
---|---|---:|---:|---:
White | Previous local frequency | — | 0.1349 | 0/12
White | Weather alone | 0.2318 | 0.0364 | 12/12
White | Regional whole weeks | 0.3188 | 0.0298 | 12/12
White | Independent days | 0.3188 | 0.0572 | 12/12
White | Local whole weeks | 0.3196 | 0.0310 | 12/12
White | Regional and local mixture | 0.3187 | 0.0299 | 12/12
White | Regional without reflection | 0.3032 | 0.0312 | 12/12
Green | Previous local frequency | — | 0.2512 | 0/12
Green | Weather alone | 0.6405 | 0.1088 | 12/12
Green | Regional whole weeks | 0.7594 | 0.0798 | 12/12
Green | Independent days | 0.7594 | 0.1126 | 12/12
Green | Local whole weeks | 0.7455 | 0.0781 | 12/12
Green | Regional and local mixture | 0.7515 | 0.0781 | 12/12
Green | Regional without reflection | 0.7512 | 0.0823 | 12/12

Using whole regional weeks improved probability error over independence in 22 of 24 comparisons. The gain also appeared on every one of the fourteen possible offsets for nonoverlapping starts in both temperature ranges. Daily errors often persist. Treating the days independently can overstate the chance of at least one excursion.

The median of the regional duration distribution matched or improved both count metrics in 15 of 24 comparisons. Neither it nor any other test passed across the board. We keep the weather method for water research and leave the fish indicators unchanged.

[Coverage, bias and rates by group](weekly-exposure.json) · [Probability bins and offsets](weekly-decisions.json) · [Paired temperatures](weather.md)
