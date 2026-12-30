# How long does a day's heat stay near the thermometer?

Registered 2026-12-30T17:58:34.094233+00:00.

Could physical storage of the local surface heat cycle improve the swings that remain after the slow rolling estimate?

A bank-level sensor may respond to surface heating with a lag that depends on depth, flow and exchange across the reach. A fixed daily sinusoid cannot represent a specific incoming cloudy day. Use the simulated volume, depth and water speed as geometry. Keep the pre-issue local temperature history as the only fitted input.

Leave the rolling forecast construction and 21-site support intact. Replace the fitted 24-hour component with the response of a mixed thermal column to departures of simulated surface sunlight from its own trailing daily mean. Integrate quarter by quarter with the actual volume to area depth and exponential flushing at the absolute local velocity divided by reach length, using the mapped sensor position and end flows. Add a fixed one-day relaxation for losses from the fluctuating layer. Fit signal magnitude, trend and lunar cycle using only the pre-issue week, bounding extrapolation to the observed feature range. Require nonnegative solar gain, 120 prior occupied hours, full rank and matrix condition below 1000. Fall back to rolling otherwise. Secondary variants isolate one-day column loss with no advection and advection alone. Report error separately in positive and reversed directions and illuminated and dark forecasts and apply the common decision rules. No measured later weather, flow, temperature or salinity is used in a prediction.

See [shared controls and decision criteria](design.md).
