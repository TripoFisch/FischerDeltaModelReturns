# Can tidal structure predict real upper and lower currents for fourteen days?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-outlook-20261229.html) · Observed tidal shear and flow reversals · 2026-12-29 · completed

Separate tidal curves for the upper and lower halves of the sampled column reduced fourteen-day velocity error at all twelve supported station periods. Some extra reversals went unmatched.

## Question

Do prelaunch vertical structure and separate layer harmonics help a fortnight-ahead current prediction without any observed future depth mean?

## Method

At each site predict the second fortnight from the first. Use signed along-channel currents at identical valid timestamps. Forecast both sampled half-depth velocities from the harmonic projection of their common mean with no shear, a fixed twenty-minute harmonic lead, a local residual shear law estimated in the first fortnight, and separate harmonic predictions for each half. Also include the last observed velocity per half and recurrence of the last two M2 cycles available at launch. Do not use any part of the second fortnight as a predictor.

Fit a fixed harmonic design with an intercept and M2, S2, K1, O1 and M4. Do not fit nodal corrections or a trend. The short training history cannot resolve every nearby astronomical frequency. Check that the independent half predictions reproduce the common harmonic mean. Fit the local linear residual, speed and acceleration only from the corresponding first fortnight. Evaluate the latter using the analytic derivative of the predicted column mean.

Set the USGS vertical selection using only pressure and wet-bin availability in the first fortnight. Use identical fixed bins in both periods. Require 80% coverage in both, keep unsupported rows, and do not treat observations at time of historical sampling as proof of operational availability. Use the first fortnight only to choose the training design and the common support indicators for scoring only.

## Measured

Report signed bias, RMS layer velocity error, opposed flows and direction-specific slack errors plus unmatched events. Compare the model variants on identical times, keep recurrence on matched support where available, and retain separate daily and fortnightly results. Require lower 14-day layer error than the common tide, smaller mean matched slack errors in both directions and no additional missed paired events on each separate May site before retaining an operational research candidate. This is a historical forecast reconstruction, not an issued product.

## Results

Only the preceding fourteen days of measured velocity entered each projection. In the May 2022 temporal test, CM24 layer RMSE fell from 0.2293 to 0.2157 m/s versus a shared curve. CM31 fell from 0.1759 to 0.1598 m/s.

At CM24 the independent layer estimate lost two ebb pairs compared with one for the common curve. At CM31 it lost seven flood pairs compared with three. The local shear alternative also failed the lost-turn condition at both stations.

Across the twelve station periods with full support, every independent-layer estimate improved the velocity metric. Daily scores, the last observation, recurrence and each clock mask are retained. Three initial periods were unsupported.

## Physics

The layer fits retain the same harmonic column mean because they share observations and frequencies. They resolve opposing directions that the common curve cannot represent.

## Prediction

This is an archived as-of-sampling reconstruction. The flood heading came from deployment records. Availability at the historic launch and skill against another published forecast remain unknown.

## Decision

Retain the independent-layer projection as the stronger internal control. Test unrepresented lunar and shallow-water timing before adopting any change.

## Limitations

The NOAA flood heading is deployment metadata prepared with hindsight. No contemporaneous forecast or competitor run is available here. A single current profile samples only part of the channel.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the independent-layer projection as the stronger internal control. Test unrepresented lunar and shallow-water timing before adopting any change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-observed-outlook-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-observed-outlook-20261229.json)
