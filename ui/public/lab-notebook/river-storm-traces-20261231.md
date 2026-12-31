# Do upstream storm forecasts warn us when a river will rise again?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-storm-traces-20261231.html) · Forecast verification · 2026-12-31 · completed

Averaging forecast changes helped capture part of the Bend Bridge rise, but hurt another gauge and missed too much of the storm to replace the current forecast.

## Question

Can the spread of archived river forecasts help fill the gap between the last deterministic hour and day fourteen?

## Method

Reuse every case in river-duplicate-columns, the monthly starts from December 2025 through November 2026 and the three starts with a recorded gauge arrival. The December Bend Bridge miss is known. Keep the two cohorts separate and use the same observation mask. Retrieve hourly CNRFC HEFS for the same issue twelve hours before each start. Require a provider modification time between issue and start. Pair by QINE forecast point and UTC timestamp. Require a complete hourly member roster with finite nonnegative flow through at least 24 hours beyond deterministic coverage. Do not infer member years or fill internal gaps. Archive unavailable or ambiguous sites and include the old control there in the network total.

Keep the original daily control through its last deterministic hour. For each intact forecast member compute the change in flow from that time onward and add it to the daily control endpoint, limited below at zero. Test the median and mean of these shifted traces. As an alternative, discard the level correction linearly over 24 hours and use the median of these rejoined traces. Freeze each candidate at its final eligible hour if ensemble coverage ends early. Report the native ensemble mean and median over exactly their own shared and extended hours, and the fraction inside the central 80 percent interval for the native and shifted ensemble. Do not count a held endpoint as agency coverage. Save forecasts and source identities before reading subsequent observations.

Use median station root mean square error and pooled absolute error in cubic metres per second. Require lower error than the unchanged control by both measures over the full fourteen days and after deterministic guidance ends. Also require lower fourteen-day median error than holding the initial reading, gains in most exposed gauges and no full-period station worsening above ten percent. Check the receipt subset separately, report individual storms and track unsupported sites. This retrospective experiment cannot justify a production change without new starts.

## Measured

Hourly river flow at fourteen locations wherever forecasts and measurements overlap.

The daily timing forecast, the initial reading and the published ensemble on common hours.

## Results

Across 90 published files, 66 had 45 flow traces per point and 24 had 44. We used the delivered columns without assigning years. Of 210 possible starts at stations, 22 lacked a deterministic control and the CRDC1 forecast point was absent on all 15 dates. The remaining 173 supported the trial. All 208 earlier control scores reproduced.

On the 12 seasonal starts the mean of shifted traces improved 10 of 13 exposed stations. Over 48,275 hourly readings the fourteen-day median station error fell from 24.823 to 24.718 m³/s and average absolute error fell from 17.541 to 16.980. Holding the initial gauge reading had a lower median of 22.936 but much larger average absolute error of 34.019. At MCC the trial raised error from 2.996 to 3.648. The shifted median helped 11 stations but slightly increased the network median to 24.825. Removing the shift over a day gave 24.902.

At Bend Bridge on December 9, 2025 the largest miss fell from 1,528.61 to 1,481.27 m³/s with the mean. Late error at that start fell from 620.03 to 590.95. Over all starts at Bend Bridge the one-day rejoin had a smaller full-period error of 113.507 than holding at 115.274 or the original 122.498.

On the 13,422 later hours with agency coverage, the published ensemble mean was closer overall than our shifted mean. Median station errors were 47.835 and 48.182 m³/s. The agency central 80 percent range included only 17.03 percent of the readings. Shifting each trace narrowed that band and covered just 15.77 percent. These are uncalibrated ranges.

On the three overlapping starts with early gauge receipts, the shifted median cut fourteen-day median station error from 1.172 to 1.029 m³/s. But average absolute error of 8.059 was still higher than holding at 5.308. The shifted mean raised the late average absolute miss from 4.911 to 8.672.

## Physics

A few forecast traces can anticipate a large upstream rise absent from the median. Keeping each trace's change preserves that possibility, but a tail of rare large releases can add a spurious rise during quieter periods.

## Prediction

The shift by the ensemble mean reduced pooled late absolute error by 5.3 percent and failed the station protection and held-reading criteria. Neither of the alternative shapes passed.

## Decision

Keep the current forecast. Test whether a prediction of high flow survives across upstream stations and independent issues before giving rare high-flow traces greater influence. Do not use the raw spread as a calibrated uncertainty range.

## Limitations

Previously examined seasons, a small overlapping set of starts with confirmed initial gauge arrivals and potentially revised historical observations. Provider timestamps establish archive plausibility, not possession of the file at the time.

## Reproduction

Use the two commands for sealing and verification in README.md with the retained agency hashes. Match the private trace digest before evaluating. See intervals.csv for the observed support of each band.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep the current forecast. Test whether a prediction of high flow survives across upstream stations and independent issues before giving rare high-flow traces greater influence. Do not use the raw spread as a calibrated uncertainty range.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-storm-traces-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-storm-traces-20261231.json)
