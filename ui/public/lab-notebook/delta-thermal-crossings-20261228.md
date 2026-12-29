# Would a better temperature forecast change what we tell people about fish?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-crossings-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Some range flags improved even though temperature predictions became worse.

## Question

How often does each prediction place daily temperature on the wrong side of the model's observed sturgeon ranges?

## Method

Compare daily means on matched hours to the two temperature ranges in fishing.toml. Record predicted inside when observed outside, predicted outside when observed inside, and both correct cases for each group through days 1 to 7, 8 to 14 and day 14. Include all registered methods, no conditioning on a catch or forecast success. Report sensitivity excluding observations within 0.3°C of either boundary.

## Measured

Require lower balanced misclassification for both groups and both species where there are at least 20 days in each class. Report counts and coverage. The test concerns thermal flags only and says nothing about fish presence or safety.

## Results

The weekly learner improved seven interior checks but only three inflow checks. Regional relaxation improved none at the inflows.

The intervals describe temperature alone. Daily means can hide short events and nearby readings can fall across either edge.

## Physics

These intervals have no direct evidence here about abundance or catch.

## Prediction

No candidate passed the joint range and temperature rules.

## Decision

Retain the existing flags and report misses and false alarms separately.

## Limitations

Use Sturgeon 2.1.3 plus bay_thermal_year_20261227/annualheat.json and annualheat.npz and the fixed bay_seasonal_heat_20261228/summer.json control. Historical measurement cutoffs at 08 UTC daily July 1 through November 19, 2026. Only six interior and six inflow series. Require identical eligible dates, at least 18 matched hours per verification day and successful poison and control tests. Weather after issue and protected reserve data are unavailable to the methods. No matching DSM2 temperature series. Operational receipt support is inadequate. No deployment.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the existing flags and report misses and false alarms separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-crossings-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-crossings-20261228.json)
