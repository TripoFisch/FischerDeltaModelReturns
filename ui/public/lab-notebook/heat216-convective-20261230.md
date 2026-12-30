# Can the sign of forecast heat exchange tell when local water will mix?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-convective-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Limiting the local point adjustment to days of net cooling lowered temperature error to 0.729°C on the additional gauges and 0.537°C on the original six. The additional-site estimate still won only four of seven starts.

## Question

When the local atmosphere heats the surface, should a point-scale temperature difference persist longer than during net cooling?

## Method

For water warmer than the temperature of maximum density, surface cooling can promote convective overturning. Heating can isolate a shallow sensor. This suggests an asymmetric test of how rapidly a local point effect should fade. The hypothesis concerns mixing of a point difference. Conduction and radiation occur under either sign of heat exchange.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

On the ten additional gauges, fading the point difference only during cooling quarters gave 0.741°C. Using warming quarters instead gave 0.749°C. Days of net cooling gave 0.729°C and weighting by the cooling energy share gave 0.741°C. Continuous damping gave 0.769°C and holding was 0.983°C.

At six earlier gauges the daily cooling variant gave 0.537°C versus 0.542°C for the previous local point method, 0.816°C for water and 0.847°C holding. It beat water and holding at five of six sites and six of seven starts.

Second-week error with daily attenuation was 0.863°C on additional sites and 0.612°C on the earlier six. The fresh comparison with holding at the additional sites had a whole-launch interval of −0.529 to −0.045°C, yet missed the joint water and holding criterion on 3 September, 18 September and 3 October.

Four-hour delayed inputs gave 0.748°C and 0.545°C on the two groups. With the earlier holding reading the additional group won five starts, but only four against fresh holding. The two complementary quarter-time decay factors reproduced full attenuation within 1e-11.

## Physics

Cooling can mix surface water downward, while heating can maintain a local stratified signal. Both signs improved over continuous damping, so the results could also reflect slower relaxation alone.

## Prediction

The daily estimate beats the prior point mean in both groups. It was a secondary trial on known launches. A change of less than 0.005°C on the earlier six needs uncertainty and outage checks.

## Decision

Keep the daily cooling method in research. Test constant exposure, reordered cooling, missing donors and the previous local point result on identical clocks.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The sign of forecast surface heat exchange is a diagnostic. There are no co-located vertical profiles here that demonstrate local convective mixing.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_convective.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:25:01.158539+00:00.
- 2026-12-30 · Keep the daily cooling method in research. Test constant exposure, reordered cooling, missing donors and the previous local point result on identical clocks. Recorded at 2026-12-30T17:29:21.670683+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-convective-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-convective-20261230.json)
