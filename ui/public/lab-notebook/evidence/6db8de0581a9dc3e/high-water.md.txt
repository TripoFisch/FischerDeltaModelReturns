# When the tide reaches its daily extremes

The 2021 pressure forecast helped predict **how high** the daily high would be. It did not consistently help predict **when** that high would arrive. These are separate measurements. A model can favor the wrong one of two similar highs within a forecast day.

## High and low water

Require all 24 readings in a forecast day. Select the observed and forecast high and low independently, using the first hour in a tie. No peak is moved across a day boundary. The level errors are equal-station averages of each station's RMSE. Clock errors are mean absolute distances between selected hours. The averages in this table combine integer-hour errors across many days. They do not imply sub-hour resolution.

| Panel and extreme | Window | Tide, cm | Weather, cm | Tide, h | Weather, h | Weather shifts over 6 h |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Bay high | Week 1 | 7.05 | 5.79 | 0.626 | 0.644 | 23 |
| Bay high | Week 2 | 6.24 | 5.90 | 0.841 | 0.818 | 32 |
| Bay high | 14 days | 6.66 | 5.85 | 0.732 | 0.730 | 55 |
| Bay low | Week 1 | 7.67 | 6.73 | 0.179 | 0.216 | 4 |
| Bay low | Week 2 | 7.13 | 6.81 | 0.286 | 0.321 | 8 |
| Bay low | 14 days | 7.41 | 6.77 | 0.232 | 0.268 | 12 |
| Other coast high | Week 1 | 6.75 | 5.43 | 0.369 | 0.372 | 5 |
| Other coast high | Week 2 | 6.72 | 6.33 | 0.373 | 0.498 | 7 |
| Other coast high | 14 days | 6.76 | 5.92 | 0.371 | 0.434 | 12 |
| Other coast low | Week 1 | 6.88 | 5.80 | 0.378 | 0.458 | 7 |
| Other coast low | Week 2 | 6.46 | 6.16 | 0.355 | 0.355 | 4 |
| Other coast low | 14 days | 6.68 | 5.99 | 0.367 | 0.406 | 11 |

In the Bay, week-one high-water timing worsened from 0.626 to 0.644 hours and improved in week two. The three neighboring sites had worse high-water timing in both weeks. Keep the gain in predicted heights separate from the failed timing criterion.

As a separate diagnostic we counted hours above the 95th percentile or below the 5th percentile of unflagged 2020 readings at each station. The thresholds describe the training year and have no flood-warning meaning. The counts below use the same complete-day requirement.

| Panel | Tail | Forecast | Hits | Misses | False alerts | RMSE on observed events, cm |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Bay | high | Tide | 1186 | 241 | 271 | 6.28 |
| Bay | high | Weather | 1236 | 191 | 259 | 5.32 |
| Bay | low | Tide | 1421 | 278 | 264 | 7.62 |
| Bay | low | Weather | 1426 | 273 | 205 | 6.92 |
| Other coast | high | Tide | 528 | 101 | 103 | 6.66 |
| Other coast | high | Weather | 556 | 73 | 107 | 5.62 |
| Other coast | low | Tide | 662 | 105 | 99 | 6.57 |
| Other coast | low | Weather | 659 | 108 | 60 | 5.80 |

A smaller number of misses at the other coastal gauges coincided with more false high alerts. Keep that tradeoff visible. [Per-site extrema and threshold checks](high-water.json) include complete days, full pressure, published tides and the earlier measurement cutoff. [The registered decision](shelf-high-water-plan.md) requires both improved high-water level and no worse timing.

## What if the instrument is off?

We changed the earlier barometer readings by a constant plus and minus 0.5 hPa, independently of the weather forecast. This affects the initial pressure and the mean reference together. The largest induced forecast-level shift is 3.23 mm. The seven-site error moves from 6.34 cm to 6.37 or 6.32 cm. With an additional hour of measurement delay, the original weather predictor still improves the Bay's average from 7.09 to 6.35 cm.

For the targets we compared squared errors with and without the weather correction. Suppose each reading is shifted by a bounded amount. For two fixed forecasts a and b at a shared reading y, changing y by e changes the difference of squared errors by 2e(a − b) when subtracting the loss of a from that of b. The worst case changes signs to oppose the measured advantage. Divide the summed advantage by the sum of absolute weights to get the minimum bound needed to erase the advantage. For one common error per launch, sum weights within a launch before taking absolute values. For a single offset, sum over all hours first.

| Site | Paired readings | Every hour can shift, cm | One shift per launch, cm | One shift for all, cm | Drop most influential point flips winner |
| --- | ---: | ---: | ---: | ---: | --- |
| Point Reyes | 4673 | 4.36 | 6.78 | 14.06 | No |
| San Francisco | 4697 | 4.02 | 6.29 | 13.06 | No |
| Alameda | 4704 | 4.09 | 6.40 | 13.28 | No |
| Richmond | 4329 | 4.33 | 6.63 | 13.90 | No |
| Redwood City | 4697 | 3.73 | 5.84 | 12.12 | No |
| Martinez | 4697 | 4.34 | 6.79 | 14.10 | No |
| Port Chicago | 4637 | 4.30 | 6.71 | 13.52 | No |
| Arena Cove | 4697 | 5.82 | 7.97 | 21.27 | No |
| Monterey | 4703 | 3.27 | 4.35 | 6.70 | No |
| Port San Luis | 4697 | 2.59 | 3.19 | 4.47 | No |

All ten margins for the weighted pressure comparison against the unadjusted local control exceed the hypothetical 2 cm stress, even with independent changes at every hour. Smaller differences between otherwise similar forecasts need much more caution. The calculation does not establish the true error of any instrument. It does not account for errors in the annual training observations or changes shared by forecast and measurement sources.

[Metrology plan](shelf-metrology-plan.md) · [Per-station margins against other tides](metrology.json) · [Indicator scales and timing](methods.md)
