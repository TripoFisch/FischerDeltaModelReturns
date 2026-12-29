# Can the water at launch provide a thermal reference without another weather file?

Does anchoring thermal equilibrium to the gauge reduce the summer drift of the earlier heat budget?

## Design

Keep the two-metre water layer, hourly atmospheric and replacement rate constants, quarter-hour heat integration, 168-hour reservoir memory and daily weather inputs. Change only the constant offset in the forecast equilibrium. Set the first forecast day’s equilibrium to the launch estimate, keeping subsequent swings in daily air and solar input. An alternative anchors to the mean of the first three forecast days, reducing sensitivity to one weather day. Another fixes the mean equilibrium over all forecast days at the prelaunch background. All three integrate physical heat and external water exchange separately. Test ordinary and Gate replacement. Include a first-day variant with the incoming source frozen at the initial value.

Freeze all formulas before calculation. Use the 14 days after the 15th and the 29th of November 2016, March 2017 and July 2016 and 2017, UTC. Use every earlier eligible observation from the two Alviso and two pier gauges. The known day-one, fortnight, hold, local relaxation, slow and Gate cases remain separate controls. Require lower pooled RMSE than all three of slow exchange, day-one and fortnight references in each slough and pier family, both seasons and second weeks, with no individual loss over 0.1°C against the day-one control and no additional hot or cold exposure error. Keep results against holding the latest value visible. Include late ties, alternate sensor times, freshness, native cadence, weather sampling, station flags and day exclusions. Count supported cases and raw readings. Preserve solar amplitude, four harmonic frequencies and calendar choices from the previous experiment.

## Evidence and decision

Require heat conservation, exact identity of the earlier controllers and no numerical change after hiding all future temperatures. Retain results on both warm and shoulder seasons and every individual launch.

## Calendar and protection

Use only the historical dates and locations from the prior coastal comparison, all known development windows. No network requests, no launch or future water inputs, no 2025, C97 or reserved field periods. Use the local Proxmox research guest with one CPU and 3 GiB. Keep immutable scores and source identities, including unsupported cases. No change to any release. The historical GEFS fields used for both the current and prior fortnight were reforecast later, so no issued forecast is implied.

## Limits

The air input is a reforecast and 24 hours of approximate equilibrium is an assumption. This is a hindcast comparison on previously inspected windows.
