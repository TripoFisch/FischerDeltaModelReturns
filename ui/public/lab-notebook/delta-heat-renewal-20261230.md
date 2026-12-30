# Test the temperature correction with a forecast of the weather

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-renewal-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Starting with better water temperatures helped the weather forecast on six of seven starts. Against holding the last reading it won only three. A large error at Rio Vista and late thermometer receipt prevent adoption.

## Question

Does the earlier temperature correction help once the solver receives an archived weather forecast, and could it have been issued at the time?

## Method

Use the prior seven open starts from August 19 to November 19. Correct stored heat once after 25 hours of a seven-day warmup. Reproduce the archived weather forecast with and without the correction and with three pairs of stations omitted in turn. Verify the full weather control and the earlier warmup histories. Run 35 replays with unchanged flows.

Check weather issue and source release times and the retrieval time of every early thermometer value used. Check availability of other open dates before assessing independence.

## Measured

Six thermometers. Compute root mean square error in °C at each station, average the stations within each start and weight the starts equally. Use 50,954 valid quarters and a second comparison with holding on 50,345 shared measurements. Six forecasts reach 334 hours and the last reaches 332.

## Results

Using the earlier weather fallback, the temperature correction reduced error from 1.032 to 0.969°C. With archived weather, error fell from 0.870 to 0.813°C. With one western and one inland station excluded together, the missing stations improved from 0.870 to 0.844°C. The two tests improved six and five of seven starts respectively and five of six station means each.

On the common samples the new combination scored 0.816°C, holding 0.847°C and the excluded pairs 0.850°C. The full combination lost the first four starts to holding. Day one was 0.746 versus 0.259°C. Days eight onward were 0.837 versus 0.965°C.

On September 18 at Rio Vista the original fallback scored 0.221°C. Archived weather scored 0.510°C alone, 0.509°C corrected and 0.509°C with the paired thermometers excluded. The overall Rio Vista loss versus the original calculation was 9.4% corrected and 10.2% with exclusions. Both exceed the 5% safety limit.

The weather cycles began six or eight hours before issue. All checked source release times preceded issue by at least 50 minutes. All 4,036 early readings were measured by the restart. None had a documented archive retrieval by forecast issue. The largest relative heat budget residual was below 3.7 parts per billion.

## Physics

The correction improved both western and inland averages relative to the same weather calculation. The September miss was already present with archived weather alone and barely changed when the local early reading was excluded.

## Prediction

The average advantage over holding was 0.031°C, concentrated in late autumn. The excluded-pair forecast did not beat holding on average.

## Decision

Keep the calculation for research. Test the surface and source heat inputs at Rio Vista with time-stamped arrivals before any use in forecasts.

## Limitations

The archive records retrieval, which does not establish the first possible publication time. Source weather releases alone cannot prove the forecast service responded in time. A strict receipt rule on this archive would allow no early station updates.

No independent season met the input requirements. Eight earlier monthly candidates lack complete flow support and the necessary starting state. Instrument uncertainty and differences between a point measurement and a whole channel remain unresolved.

## Reproduction

Run audit.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the forecast weather crossover, publication and archive eligibility rules and paired exclusions before measuring new results.
- 2026-12-30 · Completed all 35 replays and checked the original controls, regional and station results, receipt times and exclusions. No default changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-renewal-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-renewal-20261230.json)
