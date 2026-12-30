# Does travel change the solar input relevant to a thermometer?

Use the seven previously opened dates only. Preserve the [fixed projection](../delta_heat_change_20261230/projection.md) observations, weather, time support, residual heat and estimate adjustment rule. Freeze all direct observations at issue. No calibration by location or date.

Replay four positive tracers over the first seven forecast days. Use identical channel flow and geometry, passive storage, no tracer entering with new water, no tracer initially present. At each five-minute step add the following rates in wet channels. A is exposed cell surface area, V is cell volume, S is absorbed empirical sunlight computed from the archived CL weather, and D is the local pre-issue equivalent depth.

* Solar dose at S A/V.
* Unit-power dose at A/V.
* Daily-mean solar dose using the same surface factor, with S replaced by the full 24-hour mean S of that forecast day.
* Channel residence under a unit rate per volume, so time in channel water accumulates and time in inactive storage does not.

Use conservative budgets below 1e-7 and exact daily clocks. Record nonzero unit and channel dose, surface-equivalent travel time D times unit dose, and final channel hours. Treat the ratios as approximate because the transport limiter may respond differently to nonproportional tracers. Stop scoring if any target denominator is zero at a required endpoint.

Primary. At each day end subtract the daily-mean dose from the solar dose and divide by unit dose. Add that change in W/m² to the seven earlier daily projected powers before computing the same forecast weight. This isolates the exposure to different times of day. Alternative one includes day-to-day differences by comparing solar dose divided by unit dose with the mean observed by a stationary column since issue using forecast sunlight only. Alternative two uses D times the first dose difference divided by channel residence seconds instead of dividing by unit dose. This approximates the strength in a mixed column of local depth. These are point diagnostics. They do not add actual heat to the water forecast.

Require all earlier projection tests, including holding and the earlier forecast discount at identical times, plus five date wins and lower means after omitting any date against the fixed depth residual estimate. Inspect September 18 Rio Vista and week-two error separately. Do not replace a field model from these repeated development cases.
