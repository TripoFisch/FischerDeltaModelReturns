# Can weather improve a Bay tide forecast for two weeks?

**The weighted pressure forecast cut the average 14-day error from 7.08 to 6.34 cm across seven stations.** The same correction transferred to three other California gauges, where error fell from 6.66 to 5.91 cm. In these 2021 reconstructions the gain was larger in the first few days. A narrower margin remained in week two.

We also recovered 14 actual NOAA Bay-model forecast files. On the first 48 hours, the station replay followed changes in water level more closely at all seven gauges. The comparison measures **shape only**, because the archived NOAA ocean model and the gauges use different height references. The seven-site mean centered error was **4.10 cm for the replay and 7.19 cm for SFBOFS**. This comparison is limited to 14 starts, one year of forecasts and the particular forecasts that were available. We do not know when every observation first became available.

| Reader question | Evidence |
| --- | --- |
| How much does weather help at each gauge and lead day? | [Station and horizon scores](weather.md) |
| What can we compare against NOAA and holding the latest reading? | [Paired forecasts and exact timing](comparison.md) |
| Does the signal follow the coastline? | [Geographic checks and later-year failures](shore.md) |
| Did we predict when the high tide occurred? Could the measuring equipment matter? | [High water, low water and instrument limits](high-water.md) |
| How was the forecast made? | [Computation and controls](methods.md) |
| How can I check the results without retrieving the observations? | [Offline score verification](reproduce.md) |

## The calendar and missing measurements

The astronomical fit uses January 1 through December 27, 2020. The next 14 launches are 21 days apart from January 5 through October 5, 2021 at 09 UTC. None of the target windows overlap. Each target comes from the station at the original hour. We leave flagged measurements out of the primary scores. Typical reported scatter is summarized separately from any assumption about sensor accuracy.

| Gauge | NOAA ID | Unflagged training hours of 8,688 | Unflagged later hours of 7,104 | Median later scatter, cm | Eligible histories |
| --- | --- | ---: | ---: | ---: | ---: |
| Point Reyes | 9415020 | 8,384 | 7,063 | 3.6 | 14 |
| San Francisco | 9414290 | 8,688 | 7,096 | 2.6 | 14 |
| Alameda | 9414750 | 8,688 | 7,104 | 0.4 | 14 |
| Richmond | 9414863 | 8,653 | 6,941 | 0.9 | 13 |
| Redwood City | 9414523 | 8,687 | 7,097 | 0.4 | 14 |
| Martinez | 9415102 | 8,688 | 7,097 | 1.3 | 14 |
| Port Chicago | 9415144 | 8,686 | 7,018 | 0.8 | 14 |
| Arena Cove | 9416841 | 8,688 | 7,097 | 5.9 | 14 |
| Monterey | 9413450 | 8,666 | 7,103 | 4.6 | 14 |
| Port San Luis | 9412110 | 8,687 | 7,097 | 4.5 | 14 |

The later period begins December 28, 2020 and ends October 19, 2021, including the history and gaps between forecasts. The San Francisco barometer and all three separate coastal barometers had usable pressure histories. Every weather launch met the archive time checks. [Raw source identities](sources.json), [station availability](support.json) and [harmonic fit and launch details](fit.json) are retained.

## Research decision

Retain the fixed pressure response for further research. The gain appears in a different year and geographically separate measurements. Extending the pressure samples out to sea helped in 2021, but the return to 2023 and 2024 did not corroborate the size of that gain. More accurate peak heights did not consistently improve peak timing. Treat the proposed direction of coastal transport as unresolved.

These are station reconstructions alongside Sturgeon 2.1.3. The atmospheric files are dated forecasts and SFBOFS files are actual archived model outputs. The reconstructed tide itself was never issued in real time. It supplies no direct evidence about discharge, salinity, navigation or biological performance. No public model, map, scorecard or forecast service changed.

## Registered questions

* [Do earlier coastal archives support a separate weather test?](shelf-origins-plan.md)
* [Does forecast pressure still improve San Francisco Bay in an independent season?](shelf-barometer-plan.md)
* [How far up and down the coast does the pressure result transfer?](shelf-neighbors-plan.md)
* [How much of the apparent tide advantage comes from having a recent observation?](shelf-reference-plan.md)
* [Can an earlier NOAA Bay forecast be compared on its own forecast hours?](shelf-sfbofs-plan.md)
* [Can a wave seen farther south improve the next tide in the Bay?](shelf-incoming-plan.md)
* [Can a pressure disturbance moving up the shelf explain coastal residual error?](shelf-pressure-wave-plan.md)
* [Do the proposed atmospheric and coastal paths actually follow water?](shelf-footprint-plan.md)
* [Do offshore-only pressure cells change the result?](shelf-offshore-plan.md)
* [Could plausible instrument shifts reverse a forecast ranking?](shelf-metrology-plan.md)
* [Does a smaller average error also mean better prediction of high and low tides?](shelf-high-water-plan.md)
* [What was already available when the Bay forecast began?](shelf-cycle-clocks-plan.md)
* [Does the farther offshore weather signal hold in other years?](shelf-return-plan.md)

The [earlier Bay experiments](../bay_strait_20261229/README.md) selected the original pressure response. This 2021 test uses a new annual tide fit from its own earlier year. The later calendar check reuses only the archived observations and forecast inputs identified in the return plan.
