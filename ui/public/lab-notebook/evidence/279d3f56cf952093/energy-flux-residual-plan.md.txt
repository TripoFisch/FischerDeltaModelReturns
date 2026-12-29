# Can a tide turn without adding a sustained current?

Registered December 29, 2026 UTC before evaluation.

Cape Henlopen lost most accuracy at the scale of daily average velocity. Does the extra turning estimate imply an unrealistic subtidal flow?

Compute joint, signed and interacting tidal velocities on a continuous forecast grid with 25 hours of predicted padding on either end. Separate the difference from joint with a centred 25-hour running mean applied to predictions alone. Remove this mean from the full depth response, then from only the common component. As an independent constraint also restore the corresponding slow component of a seven-frequency fit instead of joint. All padded series come from the same prior 28-day fit. No target averages enter a forecast.

Compare station-mean RMS and day 14 for the same observations against both the joint and signed fits across four groups. Require a gain in each, no station loss above 5% against joint and no Cape Henlopen loss. Also report both directions and false opposition at 2 cm/s. Prefer a method only for development and require a separate confirmatory test.

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.
