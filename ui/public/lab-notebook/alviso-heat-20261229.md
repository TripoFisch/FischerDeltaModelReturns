# Can forecast air-temperature changes propagate into the slough through a heat budget?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/alviso-heat-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Anchoring atmospheric change to the first forecast day improved pooled development error while making the second issue worse. No tested first-day response qualified.

## Question

Can atmospheric forcing improve a two-week water-temperature replay after the measured tide and solar cycle have been separated?

## Method

Use only the four NOAA control-member reforecasts in the separate forcing inventory. They were produced later and are matched by historical initialization, not publication time. Use local bilinear surface-air estimates primarily and nearest grid as an alternative. The base water temperature is the registered combination of solar and tidal harmonics with a 48 hour relaxation of the last day’s residual.

Apply a causal thermal reservoir to the forecast air anomaly. For every future time use the preceding 24 hour modeled air temperature, initialized with the first full predicted day and centered on that same forecast day. All leads come from the single reforecast issue. The response obeys τ dT/dt = gain × air anomaly minus T, starting at zero. Compare response times 24, 72 and 120 hours with gains 0.25, 0.5 and 1. These are sensitivity scales for water heat storage and exchange, not measured water depths.

An alternative tests a shallow and a deep component with equal 24 and 120 hour weights. A second mechanism treats the time response as tide-dependent. Modulate 72 hour conductivity to atmospheric forcing by plus or minus half the normalized fitted tidal-temperature component. Include both signs since the rising-temperature phase need not signal shallower water. A control delays the weather by one day. No component gets future observed water temperatures. If no weather is usable the result remains unsupported.

Score the water station temperature metrics and windows in the temperature plan. Retain heating and cooling bias, upper-tail exposure errors and late-interval effects. Use a separate, clearly labeled weather-free forecast support and compare all matched baselines on identical issue masks.

## Measured

Select a weather response only if it reduces 2016 RMSE relative to the base on both issues. Require 5% lower pooled 2017 RMSE versus both the weather-free base and the selected local method, gain at each station and no full 14 day issue worse by more than 0.10°C. Examine whether the pooled gain also survives the nearest grid, clock, data-quality, delayed-observation and exposure checks. A result on retroactive weather alone cannot promote a live model.

## Results

The lowest pooled trial used 24 hours of thermal response and a gain of 0.25. It reduced development error from 0.818 to 0.758°C. Its second issue worsened from 0.533 to 0.690°C. None of the 21 responses improved both launches.

That trial was retained as an explicitly failed contrast. Its later error was 1.083°C versus 0.848°C for the weather-free cycles, a 27.65% increase. It helped both July 15 cases and hurt both July 29 cases.

Equal shallow and deep responses, both signs of tide-dependent response and delayed air did not provide a qualifying alternative.

## Physics

Starting air changes can double count cooling already represented by the initial water offset. The result does not identify the actual rate of heat exchange.

## Prediction

The original air-temperature reference failed the selection gate and the subsequent contrast regressed on the pooled data.

## Decision

Reject this atmospheric reference. Test the alternative predeclared anchors without changing the comparison or temperatures.

## Limitations

The atmospheric response is reduced-order. Solar radiation, ocean inflow, mixing depth, side exchange and cloud and wind fluxes are not explicitly known. This experiment cannot establish the true heat-transfer coefficient.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this atmospheric reference. Test the alternative predeclared anchors without changing the comparison or temperatures.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/alviso-heat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/alviso-heat-20261229.json)
