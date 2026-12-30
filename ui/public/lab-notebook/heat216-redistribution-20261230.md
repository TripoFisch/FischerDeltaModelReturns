# Does distributing a fixed solar budget across bends beat a uniform water surface?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-redistribution-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Holding the daily solar budget fixed did not fix the inland error. Most of the apparent point improvement from shading and reflection came from changing total energy.

## Question

Can a model preserve the integrated shortwave forcing for each day while resolving higher midday absorption and contrasts in channel exposure?

## Method

Simply subtracting losses cooled the western gauges but increased errors inland. Incoming irradiance is estimated from clouds, not measured over each reach. If its net daily level already includes some average reflection and bank shelter, subtracting those terms again shifts the total. Fixing the total separately identifies differences in timing and exposure. This sensitivity does not estimate local irradiance.

## Measured

Pair exact quarter-hour temperature measurements from six Delta sites on seven historical development starts, August through November 2026. Compare the leading previous point method, the simulated channels and holding on the same observations.

## Results

Registered before comparing these estimates.

Redistribution conserved the reference network total to a relative difference below 5e-16 on every modeled day. The local RMS change in absorbed power was 8.28–21.58 W/m² across the runs despite the same total.

With the network total fixed, channel RMSE rose from 0.81555°C to 0.81899°C. Station RMSE fell slightly from 0.54180°C to 0.54118°C. No launch improved on the direct channel aggregate. Keeping both the daily total and each channel total fixed gave 0.81655°C and 0.54066°C respectively.

Allowing the full two losses to change the budget shifted average absorbed power by −7.87 to +0.21 W/m². The point error fell to 0.52498°C, but channel error rose to 0.82941°C. The western channel error fell by 0.01791°C and inland error rose by 0.05596°C. Holding the temperature gave 0.84688°C overall.

## Physics

This comparison isolates timing and exposure while allowing the implicit gross illumination to vary. The point estimate appears more sensitive to the overall heat level than to the mapped pattern. It cannot distinguish a cloud bias from a bank or optical effect.

## Prediction

The registered redistribution did not beat either comparison at both temperature levels. It missed the shared forecast criteria, including event error and the later channel estimate.

## Decision

Reject this spatial solar adjustment. Measure incoming radiation and temperature in a second season before attributing the point-only sensitivity to a physical cause.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

The fixed-total controls can imply higher local illumination. They test sensitivity to allocation alone. The cloud split and 2 m obstructing height remain scenarios.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_optics.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:04:20.182727+00:00.
- 2026-12-30 · Reject this spatial solar adjustment. Measure incoming radiation and temperature in a second season before attributing the point-only sensitivity to a physical cause. Recorded at 2026-12-30T16:12:40.170162+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-redistribution-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-redistribution-20261230.json)
