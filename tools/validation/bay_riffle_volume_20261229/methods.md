# Which measured water belongs to the starting state?

The reference forecast uses the hatchery temperature and projected change in the operating objective. It assumes that the initial state at the hatchery and downstream thermometer represents contemporaneous water. The tested alternative asks when the water at the downstream location would have left its source. Each forecast retains the existing estimate of local heating and the fraction of inlet temperature change surviving that heat exchange.

## Delay

Compute a single effective volume from 11 hours times the median estimated starting flow measured during the 39 earlier 2024 starts. Each new launch uses that volume divided by the local initial flow in the low-flow channel. Compare to the 0.6 m depth and 350,000 m² surface area used in the [earlier parcel test](../bay_riffle_hours_20261229/methods.md). Alternatives include a fixed eleven hours, an inverse square-root flow dependence, a shift earlier by another 24 hours, half and 1.5 times the inferred storage, or equal weights on those final two paths.

## Initialization

Use the five preceding days of hourly hatchery temperature. Project the latest daily pattern about each [scheduled daily mean](../bay_riffle_target_20261229/methods.md). When a clock comparison withholds the last hour, use the previous day's reading for that hour to initialize the profile, centred about the observed mean. This assumption concerns the projected shape only. All scored observations remain unchanged.

At each forecast hour translate backwards by the assumed delay and interpolate between the two surrounding departure temperatures. Do the same for each hour in the preceding observation day. Take the difference between their daily means. Replace the instantaneous source change with this water-temperature difference, multiplied by the earlier attenuation. Two alternatives separate delaying the incoming measured water from delaying the future operating response. A sign reversal tests the direction of the correction. Check that a constant input is invariant. Require all source readings needed by the translation, a positive flow and a delay no more than 72 hours. A failed check leaves the earlier forecast in place.

## Interpretation

Verify against the original point errors at every launch before comparing forecasts. The source-only check uses the day immediately after issue, the whole fortnight and the fourteenth day. The six-hour screen uses complete days and a repeated prior hourly profile centred at the new mean. The separate ±0.3°C stresses change only the target readings. Seven non-overlapping forecasts give a complementary test of the overlapping daily launches. Seasonal water management and a daily heat cycle could produce apparent timing shifts even if transport were instantaneous.
