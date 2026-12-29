# Does a vector fit trained at the shoal also benefit from a channel calculation?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-shoal-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The three-day projection that worked at Martinez failed at both measured Southampton Shoal depths.

## Question

Can the unchanged method transfer to the Southampton Shoal meter and both of its supported depths?

## Method

Southampton Shoal at 37.91625° N and 122.42233° W is beside the modeled end of Central Bay. Verify the separation in UTM 10N, the direct segment against the registered water polygons and the solver trace against the existing Martinez replay. Without forwarding any Martinez coefficients, train at s08010 bins 4 and 2 separately on each meter’s prior three days. Use velocity at the downstream section of the first reach, positive toward San Pablo Bay, together with its local time derivative. Test the same gain, asymmetric and area alternatives as at Martinez. Preserve the nominal and depth-eligible subsets separately.

## Measured

Use the 25 previously registered pressure dates with the unforced extended route, 24-hour prelude and 96-hour warm-up. Keep the 10 December dates as a separate 48-hour panel. The inputs are the same 35 DWR histories and historical Point Reyes anomaly estimates used in the hydraulic response experiment. Use only past observations through 1 hour before the simulated launch, then repeat through 5 hours. Require 58 valid sensor readings in the preceding 72 hours. Keep each method on common support, plus a separate calendar requiring the 35-day meter reference. Never interpolate meter values.

Score east and north jointly as root mean squared length of velocity error, mean error length, signed flood bias and wrong direction when absolute observed flood velocity exceeds 0.1 m/s. Use the repository flood axis at each location. Require 70% of hours on each band and four launches per station per year. Compare the whole 14 days, first 48 hours, middle five days, week two and day 14 separately. A gain over the 35-day reference requires at least 1% on the full period and week two, no deterioration during hours 1–48 or day 14 and no increase in full-period direction mistakes for each year. Record what happens if any one full start is removed. For December report only the first 48 hours. Compare with published NOAA harmonic velocities at actual reading times. Limit any depth comparison to later-year samples with a downward beam and bin support under the original depth check.

## Results

The modeled section ended 433 m from the meter across mapped water. Eleven later 14-day starts met all coverage and depth requirements per bin. Neither bin supplied an earlier-year comparison.

Vector errors at bins 4 and 2 were 16.90 and 16.60 cm/s. The longer predictor gave 11.97 and 11.84 cm/s. The published harmonic gave 16.08 and 15.91 cm/s.

Separate ebb and flood gains gave 16.34 and 16.72 cm/s. A changing-area predictor gave 15.77 and 16.27 cm/s. Both alternatives still lost to the earlier predictor.

## Physics

Horizontal proximity across water cannot establish the relationship between a section average and the local velocity at two depths.

## Prediction

The rate fit increased both direction mistakes and overall error compared with the earlier meter fit at the shoal.

## Decision

Reject a uniform transfer of the Martinez method. Preserve the stronger shoal predictor.

## Limitations

A point velocity transfer is a local measurement model. It leaves flow, stage and continuity unchanged. A fit with a short history may favor particular tidal phases or an unusual meter environment.

The shoal lies near the channel end. The instrument samples a range of depth and channel location that is not represented by a section mean. Earlier deployments can lack precise depth evidence.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a uniform transfer of the Martinez method. Preserve the stronger shoal predictor.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-shoal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-shoal-20261229.json)
