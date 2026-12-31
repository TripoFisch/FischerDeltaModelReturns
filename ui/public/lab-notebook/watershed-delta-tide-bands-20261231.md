# Do the daily and twice-daily tides need different travel times?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-bands-20261231.html) · Astronomical boundary and shallow-channel transfer · 2026-12-31 · completed

Martinez improved 3.2% with a signed-rate correction, but all three other gauges got worse. Splitting the tide or adding an overtide also missed the transfer test.

## Question

Does one common astronomical lag and scale leave repeatable phase or amplitude errors across the Delta entrance and other Bay gauges?

## Method

Retain the original seven-day fractional shift, common scale, offset and 24-hour level blend at Martinez. Use local NOAA astronomical predictions and verified CDEC MRZ event levels. Repeat independently at NOAA Port Chicago, Richmond and San Francisco using signed levels. Keep the control floor only at Martinez. No weather, future measured series or changes to flow and salt in this diagnostic.

Use the existing sixteen 2026 January–August issues at fourteen-day intervals and the six later challenge cases as development only. For an independent check freeze twelve nonoverlapping 14-day forecasts at noon UTC on the first day of each month of 2024. Do not use the operational pressure dates or its 12 UTC future targets. Keep the calibration rules fixed across both sets and seal each forecast before acquiring its 2024 verification. Reject flagged, missing, duplicated or stale inputs and 12-hour stuck sequences as in the earlier tide comparison.

Use only known astronomy to split the shifted tide near each point. The daily signal is half the departure from the mean of the two adjacent 12-hour neighbors. The second signal is the remaining departure from the centered 24-hour mean. Fit a gain and a rate term for each signal with ordinary least squares on paired six-hour changes of earlier observed-minus-control levels. Center the new signal over the same calibration instants. Never correct fitted offset a second time. Start the same blend at the actual observation. For the overlapping derivative stencil restrict the first fit to prior points with known astronomy.

Try two distinct alternatives on the identical earlier differences. A shallow tide can add a second harmonic. Regress on squared tidal departure and its time derivative, normalized by the earlier RMS. Alternatively, set the loss proportional to signed rate times absolute rate, normalized by its earlier RMS, to test stronger friction on rapidly changing tides. Keep all three separate. Reject insufficient support, condition number above 20, effectively flat predictors, or calibration corrections above 25 percent of tide RMS. Revert exactly to the unchanged control. No station constants or tuning after scoring.

At least 80 percent of prior and target hours and valid cutoff stage are required. Require paired six-hour differences over at least 80 percent of eligible intervals. Match unmodified 15-minute CDEC or coincident half-hour NOAA measurements. Report duration, RMS, mean-removed RMS, signed bias, M2 amplitude and peak timing, first day, both weeks, high and low points and fast-tide errors. Compare the same supported periods, including exact fallbacks.

A screen requires at least nine complete independent starts at each gauge, lower full and centred mean error on a majority of Martinez starts and lower average full and centred error at Martinez and two of three companion stations. Reject more than 5 percent first-day harm or worsened mean absolute lunar semidiurnal timing at Martinez. A new operational candidate also needs downstream evidence and future receipt verification. No retrospective transfer is a public forecast win.

## Measured

Earlier-level support, transfer gains, frequency-specific phase and amplitude, tide-shape error, absolute and centred stage error, control fallbacks.

## Results

Across 12 independently sealed 2024 starts at Martinez, 15,872 paired readings gave mean level RMS 9.169 cm for the original tide, 9.047 for split bands, 9.212 for the squared tide and 8.877 for signed rate times its magnitude. Both total and mean-removed RMS improved on five, two and ten starts respectively.

With the signed-rate term, mean absolute Martinez M2 timing error fell from 7.110 to 3.487 minutes. Error at fast tidal changes fell from 8.841 to 8.004 cm. The first day changed from 7.696 to 7.605 cm. Earlier development starts gave 9.165 to 8.765 cm and the later challenge starts 9.969 to 9.868 cm.

The signed-rate arm worsened level RMS at Port Chicago from 9.245 to 9.257 cm, at Richmond from 9.299 to 9.360 and at San Francisco from 4.759 to 4.871. The alternatives also failed transfer. San Francisco lacked sufficient verified observations for the original nine-start minimum.

The rate coefficient usually advanced the tide at Martinez. The existing two one-sided correlation calls can each leave zero at the edge of the search. Small delays may be lost. Confirm with a separate clock test before drawing any hydraulic conclusions.

## Physics

Flow resistance, storage and basin shape can alter the lag and amplitude of different tidal frequencies. A nonlinear wave can also alter highs and lows differently or lose more energy on strong rising and falling limbs. Seven days of prior relative level changes constrain the corrections without fitting a separate weather forecast.

## Prediction

If the transfer depends on frequency, separate corrections for the daily and twice-daily bands should reduce centred level and timing error without increasing absolute error. If shallow-channel distortion matters more, a quadratic tide or nonlinear-rate term should help at high water or fast tidal change.

## Decision

Retain the existing tide boundary. Investigate whether small delays can be resolved across the zero-lag seam and whether measurement timing explains the rate signal. Do not interpret the correction as measured bottom stress.

## Limitations

This is a boundary-only screen. The 2026 cases have been inspected previously and are not blind. The 2024 gauge inputs are retrieved after the period and may reflect later corrections.

## Reproduction

See the tide study, test scripts and immutable blind and development receipts. Full paired errors and thresholds are included. Only 332 hours were available for the 19 November challenge, so that comparison stopped at its recorded end.

## Record history

- 2026-12-31 · Registered three distinct tide corrections, causal fit, support checks and 2024 holdouts before either the development fit or the validation pull.
- 2026-12-31 · Reproduced 86 previous controls, sealed the 40 supported fresh starts before acquiring later levels and scored the 39 with eligible outcomes. Retained the missing cutoffs and identified a zero-lag question after scoring.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-bands-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-tide-bands-20261231.json)
