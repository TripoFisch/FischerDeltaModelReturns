# Separating daily and tidal water temperature swings from shared weather

Registered 2026-12-30T17:16:01.248335+00:00.

Can the target thermometer's own daily and lunar tidal cycle predict rapid swings better than the channel average, even if that sensor arrives four hours late?

A point sensor may see the afternoon sun or returning tidal water in a way that a volume-weighted channel cannot. Slow weather changes are coherent across gauges. Fitting only recent, clock-fixed harmonics separates this local cycle from a shared slow adjustment without fitting to any forecast verification.

Use seven pre-issue days. Test fresh data and a network-wide four-hour delay with the same hidden-value check and the earlier admission rule for the delayed donors. Fit one offset, linear trend, sine and cosine at 24 and 12.4206 hours to the local water temperatures with equal weight per occupied hour. Require at least 120 hourly bins, full rank and a finite condition number below 1000. Transfer the median of the other channels' smoothed point increments through local cooling. Replace the fast model residual by changes since the most recent available reading of both fitted harmonics together, daily alone, or tidal alone. In all three, retain the existing decay toward the channel. Test a fourth alternative in which each day's predicted shortwave energy scales the diurnal amplitude relative to the previous week's mean, preserving tidal motion. Fall back to the same donor method with no replacement where inputs are incomplete. Keep latest allowed temperature as the holding comparison and the same channel and unaltered fast signal for controls. The primary candidate is the combined cycle with no delay. Require all shared tests, including 24-hour differences, full fixed-site improvement and at least five dates beating both holding and the channel. Check the same clocks at four hours and compare repeated results with the earlier bridge.

See [shared controls and decision criteria](design.md).
