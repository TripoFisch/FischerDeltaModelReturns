# Should atmospheric moisture follow a forecast front or the previous week?

Registered 2026-12-30T18:02:24.561178+00:00.

Could the missed multiday changes come from carrying the same near-surface moisture into a much warmer or colder air mass?

The frozen calculation forecasts air temperature and wind but repeats a weekly local dew point, capped at the air temperature. This holds nearly the same absolute moisture through an abrupt change. If air arrives from a new source, conserving relative humidity, retaining the recent difference between air and dew point, or directly using the issued moisture trajectory each suggests a different latent and long-wave heat exchange.

Reconstruct the issued air, wind, clock, weekly local clouds and original local dew point on all seven development starts. In the primary run calculate relative humidity from local air and dew temperature at each phase of the preceding seven days, using the same saturation law as the heat module. Preserve each phase mean in the future and invert with the forecast air temperature. In a second retain each phase mean air-minus-dew temperature. In a third use the archived dew forecast already joined at launch as in the full-weather method, keeping local clouds. Cap dew point at air temperature. Never change prelaunch weather or use later observations. Recalculate transport, source water and surface heat with unchanged hydraulic inputs, initial thermal update and atmospheric law. Require relative energy closure below one part per ten million and retained source and issue receipts for every run. Compare channel errors at all 21 eligible locations and illuminations on original support with equal-launch weighting, earlier and additional sets separately. Require both groups improved, five of seven wins against the unmodified channel, lower week-two and daily-change error and no reversal after omitting one station or launch. Report daily changes, lag days and holding separately, plus the losses on the three earlier weak starts. Compare point transfer separately if warranted.

See [shared controls and decision criteria](design.md).
