# Are the four-hour results stable when different gauges report late?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-clockgrid-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The apparent five-start success after a four-hour delay fell back to four when compared to holding the latest available reading. Local thermometer timing mattered much more than nearby donor timing.

## Question

Do the daily and tidal estimates keep their apparent advantage when only the donor or only the target is delayed, when one donor goes offline, and when holding gets a fresh reading?

## Method

A temperature estimate should never benefit from judging itself against a deliberately degraded benchmark. Compare the cases separately to identify whether the apparent improvement is caused by the source, the phase of the last sensor value, or simply a weaker delayed reference.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

On the ten additional sites, synchronized delays from zero to four hours gave 0.769, 0.768, 0.779, 0.787 and 0.792°C. With only donor readings late, error was 0.770°C. With only the target late it was 0.793°C.

At four hours, beating water and delayed holding on five dates became four against water and fresh holding. All other synchronized cutoffs won on four dates. With one donor removed the mean stayed in the range 0.765 to 0.796°C across the two endpoint clocks.

Resampling whole launches, the central 95% range for fresh prediction minus channel error was −0.315 to −0.115°C. Against fresh holding it was −0.545 to +0.020°C. The four-hour comparison against delayed holding also crossed zero at −0.654 to +0.016°C.

The corresponding fresh ranges for comparison with the prior damped method crossed zero. At the original six stations neither endpoint improved on the earlier local point result. Twelve omitted-donor fallbacks occurred on 2 November across the two groups.

## Physics

An old anchor shifts the local measured water signal. Losing four hours at the other thermometers barely changed the estimated slow tendency. The fifth apparent win came from comparison to an older reading.

## Prediction

Across seven dates the advantage over the water model is more consistent than the advantage over holding. The delayed pass is sensitive to the comparison clock.

## Decision

Reject an intentional delay policy and keep the most recent available eligible observations. Compare future candidates against both fresh and delayed holding explicitly.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Seven launches do not resolve uncertainty across seasons. The exact resampling ranges describe the available launches. They do not estimate independent instrument or forecast error bounds.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_clockgrid.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:17:19.041908+00:00.
- 2026-12-30 · Reject an intentional delay policy and keep the most recent available eligible observations. Compare future candidates against both fresh and delayed holding explicitly. Recorded at 2026-12-30T17:23:32.059201+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-clockgrid-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-clockgrid-20261230.json)
