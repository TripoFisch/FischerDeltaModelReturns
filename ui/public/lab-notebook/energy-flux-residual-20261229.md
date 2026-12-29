# Can a tide turn without adding a sustained current?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-residual-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Restoring the earlier slow current recovered most of the Cape loss. None of the variants beat the joint model there across all 14 days.

## Question

Cape Henlopen lost most accuracy at the scale of daily average velocity. Does the extra turning estimate imply an unrealistic subtidal flow?

## Method

Compute joint, signed and interacting tidal velocities on a continuous forecast grid with 25 hours of predicted padding on either end. Separate the difference from joint with a centred 25-hour running mean applied to predictions alone. Remove this mean from the full depth response, then from only the common component. As an independent constraint also restore the corresponding slow component of a seven-frequency fit instead of joint. All padded series come from the same prior 28-day fit. No target averages enter a forecast.

## Measured

Compare station-mean RMS and day 14 for the same observations against both the joint and signed fits across four groups. Require a gain in each, no station loss above 5% against joint and no Cape Henlopen loss. Also report both directions and false opposition at 2 cm/s. Prefer a method only for development and require a separate confirmatory test.

## Results

At Cape Henlopen replacing the slow common current in the turning forecast with the joint estimate lowered error from 10.26 to 9.89 cm/s. Replacing both slow components gave 9.90. Day 14 fell from 10.86 to 8.53 and 8.57 respectively, compared with the joint model’s 8.62.

Using the daily interaction with both slow components from the seven-period tide gave 9.78 cm/s at the Cape. The joint control was 9.75. This same change raised the latest Bay group from 8.41 to 8.43.

Changing just the common slow current of the turning estimate to joint improved the latest Bay group from 8.55 to 8.50. The earlier six-site group worsened from 7.29 to 7.33 cm/s.

## Physics

The low-frequency part of the two-layer tide fit matters at this site. A slow change in circulation can also be real. Suppressing it everywhere loses some of the signal.

## Prediction

A large recovery at one instrument did not meet the multi-region or 14-day criteria.

## Decision

Reject a universal replacement of slow currents. Examine wind and water-level anomalies independently.

## Limitations

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-residual-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-residual-20261229.json)
