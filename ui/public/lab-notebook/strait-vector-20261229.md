# Can three days at Martinez recover the cross-channel motion too?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-vector-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The Martinez improvement survived a test of both horizontal components of current.

## Question

Does the signed velocity gain at Martinez survive when the target is the complete velocity vector?

## Method

Use the same 60° flood axis for direction checks at s06010 bin 16. The beam points sideways. Compare root mean square vector error against the previously tested 35-day mixed velocity predictor. Project both east and north components on the extended hydraulic route’s section velocity and its derivative. Require the same 72-hour histories as for the signed component, with exactly the same scaling, frequency and condition limits. Compare independent regressions with a gain alone, separate flood and ebb gains, and an extra velocity times stage term. Repeat the fitted signed component against the original 72-hour projection as a software check.

## Measured

Use the 25 previously registered pressure dates with the unforced extended route, 24-hour prelude and 96-hour warm-up. Keep the 10 December dates as a separate 48-hour panel. The inputs are the same 35 DWR histories and historical Point Reyes anomaly estimates used in the hydraulic response experiment. Use only past observations through 1 hour before the simulated launch, then repeat through 5 hours. Require 58 valid sensor readings in the preceding 72 hours. Keep each method on common support, plus a separate calendar requiring the 35-day meter reference. Never interpolate meter values.

Score east and north jointly as root mean squared length of velocity error, mean error length, signed flood bias and wrong direction when absolute observed flood velocity exceeds 0.1 m/s. Use the repository flood axis at each location. Require 70% of hours on each band and four launches per station per year. Compare the whole 14 days, first 48 hours, middle five days, week two and day 14 separately. A gain over the 35-day reference requires at least 1% on the full period and week two, no deterioration during hours 1–48 or day 14 and no increase in full-period direction mistakes for each year. Record what happens if any one full start is removed. For December report only the first 48 hours. Compare with published NOAA harmonic velocities at actual reading times. Limit any depth comparison to later-year samples with a downward beam and bin support under the original depth check.

## Results

With four earlier starts the 14-day vector error decreased from 13.77 to 12.05 cm/s. With nine later starts it decreased from 14.17 to 13.05 cm/s. The comparison uses the previous 35-day meter predictor as its reference.

Week two improved by 8.38% and 8.90%. Five-hour input delays retained the gain. Omitting any single full start still left at least 0.78 cm/s improvement.

On the ten short December starts the two-day errors were 15.08 and 14.12 cm/s. Projecting the new vector back onto the flood axis recovered the earlier signed component within 10⁻¹¹ m/s.

## Physics

The channel velocity and its derivative encode different phases of motion. The fit uses the meter’s own recent response to both phases.

## Prediction

The full-vector result passes at Martinez on these starts. The side-facing beam still gives no depth-aligned competitor comparison.

## Decision

Retain the local candidate for another season and preserve the 35-day comparison across sites.

## Limitations

A point velocity transfer is a local measurement model. It leaves flow, stage and continuity unchanged. A fit with a short history may favor particular tidal phases or an unusual meter environment.

No aligned beam depth or observed section discharge is available at Martinez.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the local candidate for another season and preserve the 35-day comparison across sites.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-vector-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-vector-20261229.json)
