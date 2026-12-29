# Can forecast air-temperature changes propagate into the slough through a heat budget?

Can atmospheric forcing improve a two-week water-temperature replay after the measured tide and solar cycle have been separated?

## Design

Use only the four NOAA control-member reforecasts in the separate forcing inventory. They were produced later and are matched by historical initialization, not publication time. Use local bilinear surface-air estimates primarily and nearest grid as an alternative. The base water temperature is the registered combination of solar and tidal harmonics with a 48 hour relaxation of the last day’s residual.

Apply a causal thermal reservoir to the forecast air anomaly. For every future time use the preceding 24 hour modeled air temperature, initialized with the first full predicted day and centered on that same forecast day. All leads come from the single reforecast issue. The response obeys τ dT/dt = gain × air anomaly minus T, starting at zero. Compare response times 24, 72 and 120 hours with gains 0.25, 0.5 and 1. These are sensitivity scales for water heat storage and exchange, not measured water depths.

An alternative tests a shallow and a deep component with equal 24 and 120 hour weights. A second mechanism treats the time response as tide-dependent. Modulate 72 hour conductivity to atmospheric forcing by plus or minus half the normalized fitted tidal-temperature component. Include both signs since the rising-temperature phase need not signal shallower water. A control delays the weather by one day. No component gets future observed water temperatures. If no weather is usable the result remains unsupported.

Score the water station temperature metrics and windows in the temperature plan. Retain heating and cooling bias, upper-tail exposure errors and late-interval effects. Use a separate, clearly labeled weather-free forecast support and compare all matched baselines on identical issue masks.

## Evidence and decision

Select a weather response only if it reduces 2016 RMSE relative to the base on both issues. Require 5% lower pooled 2017 RMSE versus both the weather-free base and the selected local method, gain at each station and no full 14 day issue worse by more than 0.10°C. Examine whether the pooled gain also survives the nearest grid, clock, data-quality, delayed-observation and exposure checks. A result on retroactive weather alone cannot promote a live model.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

The atmospheric response is reduced-order. Solar radiation, ocean inflow, mixing depth, side exchange and cloud and wind fluxes are not explicitly known. This experiment cannot establish the true heat-transfer coefficient.
