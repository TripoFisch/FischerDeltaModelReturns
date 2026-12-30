# Can a short thermal history improve on one last reading?

Registered 2026-12-30T18:07:26.134319+00:00.

Do older observations still help the solar and tidal forecast when fitted to an entire tide or a day?

The reported last temperature can reflect an isolated excursion, a tide or partial delivery of the recent observations. The current joint estimate propagates that one residual across the whole forecast. A short local fit to water temperature after removing the physical solar and tidal signals may give a more stable starting average.

Fit the registered joint solar, current and volume response in each historical week. Use the same fresh and four-hour synchronized cutoffs as jointclock, with no future thermometer input. Subtract its fitted fast motion from each eligible local reading and estimate the residual at issue in three ways. Primary uses ordinary least squares over the last day before the thermometer cutoff, with equal total weight per reporting hour, at least 18 occupied hours and predictions clipped to the range over those hours. Compare the median of occupied-hour averages over the preceding semidiurnal tide (12.4206 hours, at least nine hours), and a two-point Theil-Sen median slope over distinct occupied hourly means in the same day, also clipped to that range. If unavailable, retain the single anchor. Add only the resulting starting difference under the original attenuation. Restore jointclock against every original eligible site and both clocks. Test the same 21 locations and matched readings, all, late and daily changes, five launch wins and block uncertainty against the simultaneous baseline and joint method at both delivery clocks. No retiming a flow, solar or observation record.

See [shared controls and decision criteria](design.md).
