# Can the cooling-day estimate survive losing any one donor?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-cooldonors-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Removing one donor can erase the small advantage at the original six. Daily cooling is useful for further study but fails the outage test.

## Question

Does the promising temperature estimate hold against the earlier local forecast under thermometer outages and reporting delays?

## Method

Assigning a point correction only when enough independent sources remain avoids extrapolating one gauge through an entire network. The original input set can be fragile if a known seasonal pattern depends entirely on one thermometer.

## Measured

Pair the fixed seven launch windows and exact UTC readings on separate additional and earlier groups of ten and six Delta gauges. The 18,031 and 50,345 observations cover 40 and 39 station-launch pairs. Each station's temperature root mean square error in °C is averaged within its start, then over the seven starts equally. The same sample support applies to channel, point and holding.

Use the shorter of archived water and meteorological support. This reaches hour 334 at six starts or hour 332 on 19 November. The final day is partial. Test day-to-day changes only between actual readings 24 hours apart.

## Results

Registered before comparing these estimates.

Verified the earlier point estimate against 50,345 measurements on exactly the same clocks, including the first hour, day, days two to seven and the late leads. Daily cooling averaged 0.537°C against 0.542°C for the earlier point reference. Four of seven launch averages were smaller. The launch-resampled difference spanned −0.046 to +0.041°C.

Dropping a donor moved the mean difference at the earlier sites between −0.010 and +0.004°C. Only four of six omissions cleared the joint tests. The four-hour input case gave 0.545°C versus 0.542°C for the earlier fresh reference.

The ten additional sites gave 0.729°C versus 0.789°C for their prior method. Their missing-donor differences were all favorable by 0.051 to 0.064°C. Only two of six omissions passed every release condition. Daily cooling beat the channel and fresh holding together in four of seven windows.

Twelve fallback situations under donor omission retained the local channel change and counted in scoring. The offline calculation reproduced the frozen daily scores and recorded that issue-time thermometer receipts remain unverified.

## Physics

Cooling-constrained response is a hypothesis for a thermometer position. If the upstream evidence is too sparse it is safer to retain an observable local change than to borrow from one or two remaining channels.

## Prediction

The earlier slight advantage is smaller than the observed changes with donor support. This is insufficient to replace the earlier point estimate.

## Decision

Keep the bounded calculation as an offline hypothesis. Do not add it to the model or issue forecasts from these clocks.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The normalized label previous denotes the earlier six-site point method for those sites and the established damped transfer at the additional sites. They are different controls. No actual system outage was observed here.

## Reproduction

Run python -IB tools/validation/heat216_weather_20261230/audit_cooldonors.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T17:27:05.285221+00:00.
- 2026-12-30 · Keep the bounded calculation as an offline hypothesis. Do not add it to the model or issue forecasts from these clocks. Recorded at 2026-12-30T17:31:03.969950+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-cooldonors-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-cooldonors-20261230.json)
