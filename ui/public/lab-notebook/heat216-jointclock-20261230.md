# Can sensors arrive late without erasing the solar and tide result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-jointclock-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The joint method still helped the ten later thermometers under four hours of missing inputs, but lost its small advantage at the original six.

## Question

If thermometer delivery lags by four hours or another thermal donor stops reporting, how much of the joint result survives?

## Method

Modeled flow and sunlight indicate which water passes the thermometer during a lag. Slow temperature changes also rely on instruments in other channels. Neither effect warrants assuming every thermometer is available on time.

## Measured

Compare temperatures on matching UTC quarters across seven 2026 issue dates. The original six sites contribute 50,345 readings, the ten other sites 18,031. Five more sensors are reported separately with 12,884 readings. Water and forecast weather agree through 334 hours on six starts and 332 hours on the last.

## Results

Registered before comparing these estimates.

With every thermometer delayed by four hours, the new estimate improved on the rolling forecast from 0.742°C to 0.730°C at the ten stations and from 0.523°C to 0.505°C at Bacon Island. At the earlier six the error rose from 0.539°C to 0.548°C.

The ten sites improved with any one donor omitted at either clock. At Bacon Island, a donor omission could reverse the gain on fresh observations. No verification series disappeared. Twelve delayed site and donor combinations lacked three eligible lenders and retained the registered local fallback.

## Physics

When the last trusted reading precedes issue by several hours, the inferred temperature change between then and launch affects the entire forecast. Good results at one clock are insufficient.

## Prediction

The two phase variants do not consistently improve on the prior method across sites, missing data patterns and delivery times.

## Decision

Keep the observations and two delivery clocks fixed and test the sensitivity to starting from a single reading.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The later positions are map projections rather than surveyed sensor depths. Some sites have only one or three usable launches. Hourly observations never receive extra weight by interpolation. These are retrospective estimates of sensor temperatures.

The cutoff applies to the measurement inputs of the point forecast. The underlying retrospective water trajectory is held fixed.

## Reproduction

Run python -IB tools/validation/heat216_tidal_20261230/audit_jointclock.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:01:29.190362+00:00.
- 2026-12-30 · Keep the observations and two delivery clocks fixed and test the sensitivity to starting from a single reading. Recorded at 2026-12-30T18:09:01.676013+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-jointclock-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-jointclock-20261230.json)
