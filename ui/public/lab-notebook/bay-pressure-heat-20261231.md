# How much can surface heat explain in the shallows?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-heat-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

Keeping the forecast’s first nighttime cooling rate greatly reduced the temperature discrepancy in shallow San Pablo water. The deep core lost a little. Morning sunlight changed the picture across reaches.

## Question

Does using an earlier heat rate reduce the temperature bias in shallow San Pablo water and eastern channels?

## Method

Use the original water transfers and the initial 07:00 UTC surface heat forecast. Compare the signs of the flux, applying it to the surface or across depth, and adding the C30 estimate of incoming sunlight.

Estimate one heat rate from the last completed four-hour interval in three interior areas. Test that rate in the following interval, including transfers between the eastern and San Pablo reaches. Never use a future concentration in a forecast.

## Measured

Temperature discrepancies, estimated heat rates, source coverage and conserved thermal contributions.

## Results

With four depth groups the twelve-hour temperature discrepancy from the original model forecast fell from 0.134 to 0.104°C over the supported water. The same signed cooling lowered the eastern survey corridor discrepancy from 0.089 to 0.060°C.

In shallow San Pablo the root mean square difference went from 0.425 to 0.188°C with surface cooling and 0.171°C with cooling spread through all groups. Holding the starting field gave 0.274°C. In the deep core the surface calculation lost ground from 0.124 to 0.130°C.

An earlier eastern heat estimate helped the San Pablo shallows over both later intervals. The reverse transfer helped only once. The solar estimate hurt the shallow results and improved some deeper and eastern results.

The numeric time in the source was less than a microsecond early. We replaced truncation with an exact check against the supplied text time and a microsecond numeric tolerance. The two complete reproductions matched and ten small tests passed.

## Physics

The initial heat budget accounts for much of the common warm shift. Its persistence and depth distribution are unresolved.

## Prediction

No observation-based forecast claim.

## Decision

Test wind-driven depth penetration and changing heat exchange before any use. Keep the forecast as issued.

## Limitations

These are transfer discrepancies against one source forecast. There were no observed temperatures or independent competitor scores.

The archived ranges only retained the first heat-flux profile. The elapsed hours, changing cloud cover, wind and composition of unresolved water remain important uncertainties.

## Reproduction

Use the original forecast receipts, the fixed water calculations and the commands in the study guide. Both reports have offline checks.

## Record history

- 2026-12-31 · Registered archived surface heating, solar and previous-interval transfer at 2026-12-31T11:46:31+00:00 after the storage test left a shallow warm shift.
- 2026-12-31 · Closed the heat experiment at 2026-12-31T11:53:37+00:00. Paired archived and model clocks at full precision. Both runs repeated. No public change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bay-pressure-heat-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bay-pressure-heat-20261231.json)
