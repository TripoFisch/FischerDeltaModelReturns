# Did Rio Vista water temperature anticipate the September gate opening?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-rio-temperature-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The 2026 permit required continued summer operation after day 60 until Rio Vista cooled or October ended. Three public temperature feeds crossed the daily threshold on September 8, the same date that the gates changed. A September 3 forecast based only on earlier readings anticipated September 7.

## Question

Did a temperature provision in the 2026 permit explain a transition missing from the simulation, and could we have anticipated it using only earlier readings?

## Method

Check the 2026 permit amendment against logged operation. Use completed three-day temperatures at two Rio Vista instruments, then test persistence, a damped trend and a three-day front forecast at both summer starts.

## Measured

Gate-regime disagreement at five-minute intervals, time from crossing to the logged opening, temperature support and sensitivity to gauge and clock choice.

## Results

The July 2 amendment specifies a three-day mean below 20 °C after a 60-day minimum. The primary observed mean was 19.84 °C at midnight on September 8. The gate log places the transition 15 hours and 5 minutes later. Fixed standard and local civil days give the same calendar date. Updating every quarter hour instead of at midnight crossed about 32 hours before the log under standard time.

The RVB event feed had 4,129 usable observations. Both hourly streams had 1,033. Perturbing the event feed by ±0.2 °C moved the observed crossing to September 7 or 9. The records do not identify which thermometer or clock the operator actually used.

Over the August and September runs the recorded simulation missed the seasonal regime on 4,356 of 8,064 five-minute steps. Holding the initial regime missed 2,412. A seven-day cooling trend and a three-day front each missed 469. Neither anticipated the equipment outages, which are counted separately.

The trend and front did worse at forecasting daily temperature itself. For the September 3 start, their daily RMSEs were 0.895 and 0.701 °C against 0.454 holding the previous day. Each nonconstant method predicted a switch during that issue and none during August 19. The RIV hourly front called the switch one day earlier than RVB.

The summer provision says nothing about the later seasonal changes. Holding the regime at issue missed 1,607 steps on October 18 versus 550 in the archived simulation, and removed all 3,337 regime errors on November 2. Both schedules missed 2,200 steps on November 19.

## Physics

A documented environmental condition and the measured temperature are consistent with the operating date. That does not establish the operator’s reason or the actual radial opening at each tide.

## Prediction

This is one previously known transition with reconstructed delivery times. Every forecast crossing was reproduced with the input truncated before issue. The better timing has yet to be tested against hydraulic and salinity observations.

## Decision

Test the temperature rule in a separate hydraulic comparison. Keep the 2026 provision specific to its applicable summer action and retain the existing operational model.

## Limitations

The temperature provision sets a minimum obligation. Other actions, instrument reporting time and operating decisions can alter how the gates behave. The log was known in advance.

## Reproduction

See rio-temperature.md. Recreate the source hashes, event and daily comparisons and independent hard cutoff test.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Verified the 2026 permit timing separately from the operator log. Reconstructed the summer transition using three feeds and confirmed all issue-only decisions under hard truncation.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-rio-temperature-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-rio-temperature-20261229.json)
