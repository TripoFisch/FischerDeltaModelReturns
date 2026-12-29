# Does weather help away from the April pressure swing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-repeat-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A second weather calendar confirmed a smaller average improvement and another final-day loss at Richmond.

## Question

Can a pressure forecast improve both weeks on a calendar with every launch shifted, while preserving accuracy on individual shores?

## Method

The original six-station improvement in 2024 depended on the April 2 start. Preserve it in the first test and repeat on the following unsampled launches of the original calendar. Shift all six dates 18 days forward in each year to April 20, May 26, July 1, August 6, September 11 and October 17. Add November 22, 2024 alone as the next 36-day step. These dates have no forecast-hour overlap with the original pressure study. They have been used in the astronomical tide analysis, so this is a mechanism check.

Follow the original GEFS field, UTC cutoff, interpolation, support and water-level plan for pressure. Use only the shelf grid pressure and the Bay grid pressure on the recorded 00 UTC forecast, at 12-hour spacing through hour 348. Retain the 24-hour response initialized from measured barometric pressure and the immediate response.

Two separate physical alternatives start the pressure anomaly at zero and subtract model pressure at launch, relaxing for 24 hours from a zero pressure difference. This tests reliance on absolute pressure and weather-station height. The second alternative keeps the actual measured pressure anchor, adds a local atmospheric head slope by blending pressure linearly from the shelf to the Bay according to station distance from Point Reyes, and uses the same 24-hour response. The pressure field spans only two points. Cap the linear weight at 1 at and beyond the distance between them.

## Measured

First check the complete six-station overlap and the original seven-gauge requirement. Also report every independently available site with four eligible starts. Apply all earlier weather thresholds separately to the new dates and to both calendars together. For the primary 24-hour method report 14-day, daily, subperiod and per-shore errors, with each launch removed in turn. Never replace an absent launch. Report the raw NOAA harmonic prediction on precisely the same measurement times. No selection from this analysis.

Check whether pressure level or slope differs between the observing post and forecast support. Record coastal and Bay pressure at the meteorological initialization time 00 UTC against the preceding six-minute hourly mean, and the modeled 00–08 UTC change against measured change. This test admits no observed pressure after 08 UTC. Any future operational test needs source-vintage proof.

## Results

Thirteen shifted starts supplied their own 14-day weather forecasts. Across available stations the tide error went from 7.60 to 6.32 cm in 2023 and from 6.67 to 6.33 cm in 2024.

On the later calendar, Richmond’s last day went from 7.11 to 7.62 cm. Using the pressure model’s own starting value or adding a spatial pressure gradient gave 6.36 and 6.38 cm overall and did not clear all guards.

## Physics

The choice of pressure reference matters. The shifted starts separate target hours, while the sites and seasons remain related.

## Prediction

Deleting a single shifted start no longer undoes the aggregate gain. The final day remains a concern.

## Decision

Test a decreasing dependence on weather at distant leads.

## Limitations

An inverse barometer approximation neglects shelf waves, wind and local runup. A shifted seasonal sample has no value as a test on unseen gauge errors. No protected period is opened.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test a decreasing dependence on weather at distant leads.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-pressure-repeat-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-pressure-repeat-20261229.json)
