# Does the tide-driven current translate to the pier after observing only three days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-pier-velocity-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Using three days of meter readings and the rate of change of section velocity improved the predicted current along the Martinez flood axis.

## Question

Does the tide-driven current translate to the pier after observing only three days?

## Method

The channel-mean velocity is weak relative to the beam at Martinez. Test a local projection onto the measured 60° flood axis, preserving the unmodified area and discharge. Pair earlier scalar flow with the measured current on actual native meter clocks over 72 hours ending at least one hour before issue and require 58 paired points. Repeat using only inputs available five hours earlier. No shift of target timestamps.

The primary fit includes an intercept, modeled velocity and its time derivative. The derivative permits a small phase difference. Compare a level and gain alone, and separate ebb and flood gains with the derivative as an alternative. A third nonlinear test includes the product of velocity and modeled level to represent a change of active area at the pier. Use the three unmodified hydraulic routes of the deeper-division experiment, with and without pressure when available, and preserve baseline current errors when the sensor is unsupported.

## Measured

Compare with each plain hydraulic parent on common 14-day launches and record the incremental effect over a simple linear gain. Keep the earlier 35-day mixed current fit on its own support. For December score 48 hours only. No depth-matched NOAA current comparison is available. The short history cannot verify spatial projections at another site.

Use hourly subsamples at their actual meter clock from the side-looking Martinez profiler, s06010 bin 16. Compute the signed component on the repository’s 60° flood axis. The meter is at the southern pier, about 1.15 km from the fixed model section. Its beam range does not establish a depth. Report velocity errors against that component as a diagnostic, without a model win or a whole-section observation claim.

Use the same 25 water-level dates, including the separate shifted set. Require at least 70% of observed hours and at least four supported starts per year. Score point-projected RMSE, signed bias, MAE and wrong direction when the observed speed on the flood axis exceeds 0.1 m/s. Use a delayed measurement start only for methods consuming recent point velocities, and compare those methods on separately matched starts. The primary trial concerns a hydraulic current calculated without current observations. Report all outages and explicitly withhold support for incomplete arms. Require 1% or more whole-run and second-week improvement in both years, no first-48-hour or last-day increase and no increase in wrong direction over the full period.

## Results

At four earlier starts the 35-day meter predictor scored 13.18 cm/s and the three-day channel projection 11.38 cm/s. At nine later starts the scores were 13.66 and 12.47 cm/s. Wrong directions in the later sample fell from 1.59% to 1.41% above 10 cm/s.

The gain survived an extra four hours of input delay and deleting each start individually. On 10 shorter December starts, the 48-hour errors were 14.63 and 13.62 cm/s.

A gain alone gave 20.89 cm/s in 2024. Separate ebb and flood responses gave 12.64 cm/s and an active-area response 12.41 cm/s. Applying the same rate fit to the deeper mapped route failed the later direction test.

## Physics

Section velocity and its derivative can encode a local timing difference at the side beam. The fitted relation is specific to the instrument and imposes no new model flow.

## Prediction

The earlier route with a three-day rate fit passed the signed component checks. It needs independent vector and station comparisons before generalization.

## Decision

Test both components and a different gauge and depth. Preserve raw model outputs and the previous 35-day comparison.

## Limitations

A local pier can see a jet or eddy far from the section center. The barotropic solver has no vertical coordinate at a current meter. A three-day observation operator cannot remove limitations of the physical network.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test both components and a different gauge and depth. Preserve raw model outputs and the previous 35-day comparison.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-pier-velocity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-pier-velocity-20261229.json)
