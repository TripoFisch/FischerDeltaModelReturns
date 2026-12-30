# Could small sensor offsets reverse the cooling-window result?

Registered 2026-12-30T17:32:57.003442+00:00.

Does the small forecast advantage over earlier temperature guidance survive plausible independent thermometer offsets, including the donor instruments?

Shifting initialization alone confuses a possible persistent sensor calibration offset with a physical heating event. A fixed bias changes the measured series before and after issue together. It also alters the control point forecast and any peer contribution from that thermometer.

Stress-test the earlier ±0.1°C offset assumption. This is a sensitivity, not a statement about instrument accuracy. Keep all archived physical water, long warm-up state, weather, station assignments and historical signal screening fixed. Shift only the point guidance histories, latest anchors and verification temperatures. Give each of the six routine sites a fixed sign for all seven launches, enumerate all 64 sign assignments, and recompute all donors, earlier original point estimates and the rolling daily and tidal estimate. At additional sites test both local offsets independently, holding each site's sign fixed across dates and maximizing each paired difference with the same donor pattern across all sites. Verify the unshifted control first and require identical observation support. Compare full and late-window RMSE differences from the earlier matched point reference, channel and holding. A reversal under any pattern blocks a robustness claim. Hold time-varying drift, spatial offsets and potential changes to the hydraulic restart outside this conditional point test. Do not select a preferred calibration or revise observations.

See [shared controls and decision criteria](design.md).
