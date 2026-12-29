# Can the daily temperature swing indicate the effective mixed depth?

Can a physically constrained estimate of heat storage respond to shallow and deep water without a hand-picked depth at each gauge?

## Design

Use each 14-day lookback to fit the two solar and two tidal frequencies in the prior study. Extract only the 24-hour component amplitude. Compute the first Fourier coefficient of top-of-atmosphere daylight at the latitude in the preceding 14 days, averaged across those days and multiplied by the original absorption factor 0.5. With the same 30 W/m² per K exchange to the air and three-day external renewal, solve the linear forced heat equation's amplitude balance for water column heat capacity. Limit effective mixing depth to 0.5–12 m. A vanishing daily amplitude chooses the large limit. Treat an impossible negative root as the lower limit. Apply this depth to the previous fading external reservoir model.

A separate phase check compares the fitted daily maximum to local solar noon plus the lag predicted by that same slab. Where the 24 h maximum differs by more than three hours, keep the original two-metre value as a distinct conservative alternative. Also compare a fixed survey depth on the full grid when the coordinate is physically wet or the original 2 m setting otherwise. For a second independent alternative use 0.4 and 0.6 absorption in the amplitude inversion alone, leaving the prior net solar input to the temperature calculation unchanged.

Run on known November and March cases first. Freeze the method before any July results and use only location, calendar, forecast weather and preceding instrument data for inference. No temperature error can feed the depth choice. Check the inversion against synthetic amplitudes with known depth and phase.

## Evidence and decision

Require lower pooled error than the original slow exchange at each of the four station groups defined by family and period. Retain all site and lead losses including the prior 0.1°C and thermal exposure checks. Treat sensitivity to the unknown heat fraction or phase as a failed depth inference.

## Calendar and protection

Research-only Sturgeon 2.1.3 tests on the user-designated Proxmox guest, one CPU and 3 GiB. No release or model changes. Use only 2016 and 2017 at the four previously named stations. No 2025, C97, interior protected dates or new USGS calls. The November and March water outcomes and July slough controls were already studied. Score all controls and alternatives from the same archived GEFS retrospective product, never measured future air. Keep any first-use pier measurements for July sealed through script freeze and a prior comparison on both transitional seasons. July pier outcomes may test seasonal transfer, not operational forecast performance.

## Limits

A daily water signal can include local releases, tidal currents or an aliased K1 component. Atmospheric humidity, wind, and optical attenuation remain unmeasured. Inverted depth is an effective response time.
