# San Francisco Bay–Delta research, December 28, 2026

These experiments cover the rivers and interior Delta, the westward salt front and the marshes. The most useful improvement was in forecasting **water temperature**. Our **salt transport** still misses important features of the observed tide and freshwater supply. We kept the same hydraulic and salt defaults. The new predictors are optional local research tools. No live forecast, warning or public model was changed.

## How close did we come to the measurements?

Each error below is a root mean square error (RMSE). Large misses count more. For salt we average the RMSE of each location and start, giving each comparison one vote. For water temperature we pool the squared errors of the daily means before taking the root. Lower is better throughout.

Question | Result | Interpretation
---|---|---
Against DSM2 QUAL at five closely matched locations | 607.94 vs 616.17 µS/cm | Sturgeon won 10 of 15 historical comparisons. The typical win was 12.36 and the typical loss was 5.00 µS/cm.
Including two doubtful location matches | 853.08 vs 859.41 µS/cm | Sturgeon won 14 of 21. Port Chicago and Prisoners Point deserve separate treatment.
Against repeating the last measured conductivity | 436.12 vs 601.71 µS/cm | The current calculation won just 96 of 231. A few large benefits outweighed many losses. A separate point estimate improved this to 434.74 and 97 wins.
River temperature from July to November | 0.953°C vs 1.028°C seasonal and 1.404°C holding | At day 14 alone the figures are 1.196, 1.236 and 1.946°C.
Interior Delta temperature on the same starts | 0.821°C vs 0.904°C seasonal and 1.202°C holding | At day 14 the figures are 1.085, 1.145 and 1.751°C.

Conductivity is a salt indicator. See [matched stations](matched.md), [observed errors at each station](magnitudes.md), [day by day](days.md) and [why holding won](holding.md). We used the same observed times. The competitor comparison spans three starts with reconstructed boundary conditions and different starting analyses. It measures historical performance only. The broader comparison covers 43 stations and six starts with gaps and one shortened ending. Station placement, a single bad reading and calibration drift can all matter. Sensitivity tests do not diagnose a faulty instrument.

## Which experiments helped?

* **Weather and heat storage.** [Daily weather results](long-weather.md) use an archived [NOAA GEFS control](https://registry.opendata.aws/noaa-gefs/) and water history through each issue time. The study has 426 overlapping starts in 2023, 2024 and 2026. The [seasonal method](thermal.md) had a frozen 2023 check before weather extensions reused those dates. We have no same-clock outside water-temperature forecast or original gauge delivery archive. In 22 additional spring starts, smoothing the late air forecasts reduced average error, but the river day-14 and upper-tail tests failed. The [earlier spring tests](may.md) covered 6,746 station-days. Discounting still lost to seasonal timing in 2023. A second heat lag improved averages in those springs. It lost to smoothing in four of six [summer and autumn groups](buffer.md).
* **Biology.** [Weekly exposure](weeks.md) measures how often the water left a temperature range. Accounting for several consecutive days of a shared error helped estimate whether a week contained an excursion. [Ranges](ranges.md) and [weather uncertainty](weather-risk.md) show why we cannot infer fish presence or reliable warning rates from the average temperature gains. Many thermal misses occur together.
* **Tidal hydraulics.** At Threemile a [finer channel calculation](water.md) reduced median flow error from 220.30 to 167.25 m³/s and reversal error from 5.52 to 4.20 minutes. Its worst relative conductivity loss was 113.2%. We rejected it. A separate valve experiment eliminated reverse leakage in the research solver. That numerical correction still needs a better regional salt result.
* **Marshes and salt.** Compare the [reach geometry](reach_field.md), [western waterways](west_field.md), [initial salt changes](salt.md) and [sensitivity to upstream gauges](western.md). The promising spreadtwice restart failed three input checks. Other apparent wins depended on small margins. The [channel water estimate](../notebook_source_snapshots/76d12591d9eebb80/channel_memory.py.txt) follows the surviving volume at a gauge. It never changes the transported salt. It matched all 346,064 simulated readings in its implementation check and left the eight excluded sites alone.

## Evidence and reuse

[Reproduction instructions](reproduce.md) describe the frozen selections, software and source archives. [Receipts](receipts.json) identify the files and the separate local replay cache. The 177 associated [notebook records](../../../docs/lab-notebook/entries/) each link their starting plan, evidence and disposition. We kept negative results. The earlier [slough experiments](../bay_slough_physics_20261228/README.md) provide the baseline. Subsequent trials on inspected targets are exploratory, even with new methods.

