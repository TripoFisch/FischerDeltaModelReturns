# Can the same clocks transport salt skill to Port Chicago?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-port-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

On a separate 2026 test the bounded, level-adjusted two-clock gauge forecast beat the hydraulic replay twice at Port Chicago. October 3 remained a substantial loss.

## Question

Can a gauge predict its own later conductivity at Port Chicago and its neighbors without the historical hydraulic inputs?

## Method

Register the separate 2026 transfer before reading the meter arrays. Check the previous source digests, restore the same 43-station order and preserve the eight-location exclusion. Use the historical start and the prior week at quarter hours only. Reject shorter records under 126 valid hours, absent last three hours or a rank-deficient fit. Disclose fallback stations. Count all 43 sensors, those eligible, the eight omitted locations separately, and matched sites with and without uncertain positions.

Port Chicago lacks a paired vertical velocity issue in this transfer. Estimate local phase from demeaned prelaunch conductance only. Test seven tide bands, computed lunar and solar admittance, locally distorted clocks using the oscillation as a velocity proxy, and their equal average. Compare bounded and unbounded extrapolation, the preceding 25-hour level, an agreement shift and the previous steady baseline. Apply the same rules to all gauges.

Predict without verification observations. Preserve the prelaunch last reading on missing or unstable fits. Measure all supported forecasts over days 1–5, 8–14 and 1–14 at the original target times. Require at least 24 observed pairs. Include the public hydraulic reconstruction and previous matched DSM2 QUAL errors only with matching station names, counts and baseline RMS. Verify the matched mask using prior pairing assertions and complete reference support. Keep Emmaton separate from the seven-station comparison.

## Measured

A Port Chicago candidate must beat the historical control and persistence on all three starts and avoid wider regression. Recalculate the regional tally without the eight uncertain stations. Do not equate transfer with an operational comparison.

## Results

The 14-day errors for October 3, October 18 and November 2 were 3,726, 2,095 and 2,139 µS/cm. The reconstruction gave 2,865, 3,226 and 2,540. The earlier DSM2 QUAL comparison gave 2,864, 3,228 and 2,543 on the same observations. Holding the launch reading gave 3,867, 3,656 and 3,793.

Of 129 possible station launches, 124 had at least 24 observations. Among 122 with both a fitted estimate and a launch hold, this gauge method won 54 against the reconstruction and 47 against holding. Outside the eight flagged stations it won 42 and 36 of 98 respectively. Against QUAL it won nine of 21 and six of the stricter 15.

The first verifier stopped because a launch reading was missing. With the same sealed forecasts, the corrected verifier omitted unavailable hold comparisons. Grant Line Canal East on October 3 and OH4 on November 2 have scored hydraulic results only.

## Physics

A gauge fluctuation can approximate local tidal phase, but concentration does not measure velocity. A week of samples is short for separate tide frequencies.

## Prediction

The paired result is retrospective. These comparisons cannot establish competitive performance on separately published forecasts.

## Decision

Reject the broad transfer. Challenge the first launch with a simpler physical clock.

## Limitations

The 2026 hydraulic benchmark is a reconstruction. The point predictor has only one prior week, assumes immediate availability and sees the gauge that it will predict. Salinity excursions are only a proxy for tidal currents.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the broad transfer. Challenge the first launch with a simpler physical clock.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-port-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-port-20261229.json)
