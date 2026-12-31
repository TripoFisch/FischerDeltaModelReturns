# Is the large Ryer Ferry discrepancy a measurement mismatch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/ryer-meter-20261231.html) · Forecast scoring · 2026-12-31 · completed

At Ryer Ferry the simulated tidal current arrives 24 to 40 minutes early. The level is much closer in time. Neither the published location nor the direction explains the error.

## Question

Are the two models and the instrument sampling the same channel, direction, depth and minute?

## Method

Cross-check Reclamation’s current CDEC series with the older USGS station metadata and channel geometry. Retain all original dates, units, signs and clock rules. Estimate the flow-to-velocity ratio on strong currents as an effective area check.

Reproduce the matching paired station errors and stress the two published locations, extreme model endpoints, reversed signs and ±15 and ±60 minutes on a common clock. Compare centered stage and discharge at the main and neighboring sites. Check the dominant semidiurnal timing and 25-hour running error.

## Measured

Station footprint and hydrologic orientation, units, gaps, flags, strong direction conflicts, effective section ratio, signed and centered root mean square errors, semidiurnal amplitude and timing, and 25-hour average versus fluctuation.

## Results

The state and USGS station points were 11.3 m apart. Both projected to channel 398 more than 1.2 km from the next model line. Using the second point changed later Sturgeon discharge error from 567.509 to 567.462 m³/s. Shifting all the way to the upstream end still gave 550.344.

Of 8,032 usable quarters across six starts, 7,764 showed strong velocity and flow with no sign conflicts. Reversing discharge raised errors above 3,100 m³/s on every start. No opposite unit convention was found. These two readings can share a rating.

Against 567.509 m³/s later for Sturgeon, same-file DSM2 scored 567.808. Giving DSM2 the native solver’s time weighting gave 540.255. The model’s twice-daily discharge swing led the measurements by about 24 minutes early in the study and nearly 40 in the final period. Its level ranged from about a minute late to 11 minutes early. The native 25-hour mean error was only 27 to 62 m³/s.

On the later common interior clocks, taking the Sturgeon flow prediction 15 minutes earlier cut the error from 567.5 to 371.3 m³/s. Centered level worsened from 6.59 to 6.94 cm. A one-hour shift worsened that level to 14.53 cm. Other sites did not share a single required offset. Keep the published times.

The modeled section divided by the effective area from flow and velocity had a median of 1.13 to 1.15 across periods. The original level offset was 1.17 to 1.37 m, with the model lower. The old USGS site elevation reference cannot establish the current local stage zero. No depth correction was made.

## Physics

The level and current differ in timing at the same place. That points toward a missing tidal storage response upstream or a station-specific flow transfer or rating issue rather than a common one-hour clock mistake.

## Prediction

These are diagnostics on previously studied pairs. Selecting another clock by error would not demonstrate forecast skill.

## Decision

Preserve the Ryer channel, clock and direction. Establish a current station rating and reference level before treating effective area as surveyed geometry. Test upstream tidal storage independently.

## Limitations

The archived electronic event feed can be provisional. The USGS metadata date from the older monitoring chain. A manual flow transect, current local rating and explicit conversion to NAVD88 were unavailable. A station transfer-function delay is not excluded.

These are conditional model runs, not independent issue-time forecasts. Neighbor support varies across dates. The rolling mean and tidal residual need not be orthogonal. The tables retain their cross term.

## Reproduction

Run ryfer.py PRIVATE/ryer to recover the USGS station metadata and check its digest. Retain the CDEC snapshot and geometry bundle from fork_downstream_20261231.

Run meter.py PRIVATE LAB BASE EXTRACT_ZIP REFERENCE OUT with the same open clocks and frozen reference as prospect_reference_20261231. Run verify_ryer.py against the saved summaries.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Preserve the Ryer channel, clock and direction. Establish a current station rating and reference level before treating effective area as surveyed geometry. Test upstream tidal storage independently.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/ryer-meter-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/ryer-meter-20261231.json)
