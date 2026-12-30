# Can a different year test the temperature method without borrowing later weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearinputs-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

An older weather archive supports a separate year of comparisons on 142 launches. It contains air forecasts at three times per day.

## Question

Do the open 2024 temperature and weather data support a separate test outside the seven hydrodynamic windows?

## Method

The earlier annual reconstruction used a seasonal point model rather than the seven later moving-water calculations. An independent-year comparison can check the shared changes and local cycle assumptions but needs an authentic estimate of weather availability and must preserve the earlier reference.

## Measured

Compare 533,569 historical hourly readings on 22,471 site-days across 142 July to November 2024 launches at six interior gauges and six river or boundary gauges. Daily errors refer to means over identical observed hours.

## Results

Registered before comparing these estimates.

All 6,390 archived air fields passed source, issue-cycle, lead and archive-clock checks. The smallest margin between file modification and forecast launch was 48,273 seconds. No contemporary retrieval receipt was established.

The original daily forecasts and score support were recovered. Of 1,612 enabled site and launch combinations, the direct-air adjustment was active on 1,359.

## Physics

The three weather samples can support the earlier daily air calculation. They cannot reproduce a complete surface energy balance or the later hydraulic model.

## Prediction

The historical controls agree with the earlier reference to within 0.00000001°C. This check concerns timing, support and reproducibility.

## Decision

Use the archived year as a test of temperature mechanisms only. Preserve all historical sites and the earlier fitted coefficients.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

Many starts share the same weather, river events and instrument readings. Atmospheric guidance uses three issued air samples per day. The 2024 statistical water model cannot establish skill of the 2026 hydraulic forecast.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_yearinputs.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:45:29.027259+00:00.
- 2026-12-30 · Use the archived year as a test of temperature mechanisms only. Preserve all historical sites and the earlier fitted coefficients. Recorded at 2026-12-30T17:58:09.983084+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-yearinputs-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-yearinputs-20261230.json)
