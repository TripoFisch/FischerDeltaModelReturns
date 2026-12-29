# What the shape of San Francisco Bay tells us about tides

**Changing how the bed resists tidal flow improved water levels at all five gauges across three historical tests.** In the 2024 replay, the average 14-day error fell from 17.07 to 14.15 cm. The direct local tide estimates still did much better at 7.23 cm. The new calculation also failed the complete current tests. Keep it as a physics experiment.

See [results for each gauge, lead and current meter](stations.md), [what reaches the Bay from the Delta](water.md), [the evidence index](sources.json) and [how to replay the tests](reproduce.md).

## Let the tide determine its own resistance

The [previous Bay calculation](../bay_prism_20261229/README.md) used a single representative speed to estimate bottom drag. In reality a broad shallow flat and a narrow connecting strait can have very different current amplitudes. We carried an idea from [the Eastern Scheldt experiments](../bay_zeeland_20261229/wave-design.md) into the same rotating Bay survey without adjusting Manning roughness or targeting individual stations.

![Simulated lunar tide, fixed resistance and eight-constituent resistance on the same measured terrain](stress.png)

At every connection, we simulated the two horizontal components of the velocity through 362 days of a previously fitted San Francisco tide. For each normal flux we used the average of speed times squared normal velocity divided by average squared normal velocity. That sets a linear resistance with the same average power loss as the quadratic law on this history. The model repeats the calculation because changing drag changes velocity.

- **[Eight constituents](trial-2022-compound.json)** supplied the trial history. The median effective speed rose from 0.155 m/s on faces shallower than 2 m to 0.732 m/s beyond 12 m. Replacing both by 0.5 m/s obscured that contrast.
- The 2022 history converged in nine iterations. The relative energy mismatch was 0.0078%. Switching from even to odd prior hours kept the mismatch below 0.003%. All 56 pressure solves met the 10⁻⁷ numerical checks. The main lunar tide alone moved an estimated 1.52 billion m³ through the western cut per flood. This calculation omits the influence of mean freshwater discharge, density, wind and wetting of flats.
- [Normal speed only](trial-2022-normal.json), [two amplitude components](trial-2022-amplitude.json) and [resolved elliptical motion](trial-2022-ellipse.json) used just the principal lunar tide for friction. None passed the full water-level tests. [Halving the interval](trial-2022-compound300.json) in the eight-term method preserved the main gain. A new shoreline or a change in river inputs was unnecessary to produce this signal.

## Compare against the water gauges and instruments

The Bay tide calculation uses a 2020 fit to drive the 2021 check and a 2022 fit to drive the 2023 and 2024 replays. Neither Point Reyes nor San Francisco counts as one of the five interior tests. Each launch has a separately measured earlier offset. The dates, data delays and held readings match [the registered tide test](shoal-tides-plan.md). Scores use root mean square error. Five gauges receive equal weight. In 2024 the large gains were inland. Martinez fell from 25.01 to 19.17 cm and Port Chicago from 28.96 to 22.80 cm. Week-two mean error fell from 17.01 to 14.11 cm and day 14 from 17.10 to 14.26 cm.

The archived NOAA harmonic prediction scored 8.55, 14.67 and 8.23 cm for 2021, 2023 and 2024. The new hydraulic method scored 15.68, 14.03 and 14.15 cm. The hydraulic estimate includes its own recent offset. These tests compare an unadjusted astronomical prediction with a history-assisted reconstruction. They do not show that an issued Sturgeon forecast beat another issued forecast. Years and measurements were previously examined. Results cannot establish unseen release performance.

[Acoustic meter results](shoal-currents-plan.md) tell a different story. Both depths at Oakland Inner Harbor passed against the earlier hydraulic method in both years. Only those four of ten supported meter records passed. At Southampton the principal bin’s vector error decreased in 2024 from 23.57 to 20.03 cm/s, yet wrong directions increased from 786 to 935 out of 21,788 active pairings. Martinez and Oakland Outer Harbor saw larger errors. The separate point estimate using observations beat the new hydraulic prediction in all ten supported comparisons. Four meter records in 2023 lacked sufficient historical support. The meters observe depth bins, while this model computes a depth average.

### What the evidence permits

Use joint friction as a candidate for more detailed spatial tests. Do not replace existing tide or current forecasts. The independent [river-account investigation](water.md) ruled out using Freeport as though it were net Delta outflow. It also rejected four historical trajectory methods for predicting that index. Mixing that issue with the friction result would make the cause of any change hard to establish. Neither experiment alters the running Bay model.
