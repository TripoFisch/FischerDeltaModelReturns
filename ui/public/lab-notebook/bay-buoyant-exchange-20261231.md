# Can a measured salt gradient separate channel and shoal currents?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-buoyant-exchange-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

A seven-day tidal fit predicted salt better than the last reading at all 13 tested USGS sensors. A bounded version won at 8 of 13 qualifying Delta sensors. The measured salt gradient helped explain current shear, but it left substantial error at Southampton.

## Question

Can gravity acting on measured differences in water density explain current errors at the two northern meters? Can the preceding week of tidal measurements supply that pressure information up to fourteen days ahead?

## Method

Preserve the historical Bay discharge while solving for two layers in the main channel and one or two shallower margins. Compare longitudinal pressure, density fronts, rotation and buoyant overturning against independent USGS and NOAA measurements with the same treatment of both archive sources.

Fit four tidal frequencies to seven earlier days of observations, requiring both measurement and receipt by each simulated issue. Predict the density contrast at two-hour intervals for fourteen days. Separately predict temperature and specific conductance at individual stations without any later water-level or velocity inputs.

Repeat on every eligible subdaily CDEC conductivity channel, then test a bounded estimate that gives less weight to tides where they explain little. Keep the longer historical check separate because earlier data arrived after the relevant issue dates.

## Measured

Report root mean square error in cm/s at the published primary depth or range, direction around reversals and differences between depths. Compare two cross-section widths and both time halves. Check volume transport at every integration step.

Report density contrast in kg/m³, water temperature in °C and specific conductance in µS/cm. For the main sensor comparison, count each target once using the earliest eligible launch covering it. Check each lead day separately.

## Results

At Martinez, pressure from the measured salt and temperature reduced error from 22.117 to 21.970 cm/s over 339 matched times. At Southampton the change was 16.493 to 16.436 over 345. Both widths improved in both halves. Applying the same physics to the uncorrected NOAA archive gave 21.688 and 14.451. The upper-to-lower difference at Southampton improved from 28.735 with uniform velocity to 22.035.

Lateral density exchange with overturning gave 21.786 cm/s at Martinez and 20.450 on the uncorrected source. It hurt Oakland Inner and worsened Martinez around turns. Treating the Southampton shoals as one bank failed the spatial test. Both banks passed separately, but the combined approach worsened both section widths.

When each target counted once, the Alcatraz to Richmond density-difference error was 0.964 kg/m³ with the last readings, 0.953 with a weekly average and 0.668 with the four tides. The gain had little effect on the reconstructed current.

The four tides beat the last reading and weekly mean for all 13 USGS conductance records at eight sites. Median error fell 51.8% against holding. First Mallard dropped from 862 to 705 µS/cm and lower Benicia from 7,340 to 2,086. Temperature improved at nine records against holding.

Of 38 CDEC records, 13 qualified with timely inputs and enough subsequent readings. The four tides beat holding at seven. An estimate bounded between fresh and standard seawater and weighted by the fraction of variation explained by tides won at eight. Its average error was 264 µS/cm versus 515 for holding. The median reduction was only 1.1%.

In the separate seasonal replay with 330 channel starts, the original four tides gave 888 negative forecasts. The bounded mixture beat holding at 26 of 35 channels. Among the 23 channels with six or more qualifying starts it won at 20, with a median reduction of 28.1% and no loss exceeding 5%. Keeping the very last tidal residual won on more channels overall but increased mean error. Selecting by preceding days won at 24 of 35.

## Physics

The measured pressure improved depth contrast at Southampton and gave small primary gains against friction. The front and signed mixing results varied by meter and width. All velocity and anomaly calculations closed within the registered numerical limits.

## Prediction

The astronomical fit is promising for Bay gauges but transfers unevenly to Delta sensors. The short receipt-qualified window and longer retrospective check do not establish year-round forecast skill.

## Decision

Keep the deployed field unchanged. Run a fresh prospective trial of the bounded predictor, verify the pressure gain on independent dates and check downstream salinity before introducing it as a boundary.

## Limitations

Only the input and individual gauge predictions use the simulated issue cutoff. The conditional current calculation uses the historical transport, including centered tidal filtering in the Sturgeon adjustment. The NOAA field is a coarsened depth average. This comparison cannot establish superiority over an operational NOAA forecast or a Delta model.

The Martinez instrument scans horizontally, its shallow margin lacks measured depth coverage, and the southern gradient comes from regional gauges away from the Oakland meters. A local density anomaly is not a salt budget.

The short USGS and CDEC comparisons involve overlapping issues and provisional readings that may have been revised. The longer replay excludes later measurement times but uses measurements received later. Bounded rules were developed after the first failures. Conductance is a salt indicator, and a correct meter prediction alone cannot verify transport through a channel.

## Reproduction

Follow README.md in the attached study with the previous profile input cache and frozen measurement store. The evidence checks need only the reports. A second run in a fresh temporary directory reproduced all eight report hashes.

## Record history

- 2026-12-31 · Registered the density and pressure comparisons before calculating station contrasts or scores.
- 2026-12-31 · Registered the coupled momentum, phase and pressure sensitivity checks after freezing the input gradients.
- 2026-12-31 · Registered transverse density transport and overturning after the independent pressure test.
- 2026-12-31 · Registered the two-bank experiment after the Southampton centroids failed separation at both widths.
- 2026-12-31 · Registered an as-of density forecast component after examining the source receipt dates.
- 2026-12-31 · Registered direct sensor and transfer tests after the pressure-component forecasts.
- 2026-12-31 · Registered the CDEC transfer and seasonal stress test after scoring the eight USGS stations.
- 2026-12-31 · Registered bounded and adaptive methods after the seasonal test exposed negative values and weak transfer.
- 2026-12-31 · Closed the experiment after all eight reports reproduced exactly in a private second run. No public model change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-buoyant-exchange-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-buoyant-exchange-20261231.json)
