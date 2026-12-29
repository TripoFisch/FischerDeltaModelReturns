# Where does the Port Chicago estimate beat the strongest controls?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-partition-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Port Chicago mainly needed a better starting level. Moving that correction to every other station caused avoidable losses.

## Question

Does the earlier local astronomical result improve a historical hydraulic reconstruction with its own water-level adjustment and the stronger station estimates?

## Method

Restore the three prelaunch weeks on the earlier regional masks. Reproduce the linked solar and lunar tide with its signed closing shift and the previous five-day and persistent corrections to the historical margin run. Compare the published earlier ramp scores on the same support, with exact target counts, unadjusted baseline and held errors verified. Retain all adverse cases. Include both the 43-gauge screen and the other 35 without the eight previously flagged gauges.

Separate every complete 25-hour block, retaining a shorter final block, into a level and a centered tidal anomaly. Replace one part of the prior five-day estimate at a time with the point estimate. As alternatives, move the predicted physical tide towards the station forecast over five days or gradually return from the station estimate to physics over the same interval. Include an equal mixture. Keep the source of each signal explicit. The local signal uses no post-launch readings. The simulated water has historical forcing.

Recalculate matched DSM2 QUAL scores only from previous public summaries whose counts and measured station errors match. Preserve the stricter five sites, Port Chicago and the November scale sensitivity. Keep one calendar for all station-level results. Record counts, raw and centered RMS, mean errors, observations, case leads, adverse changes larger than five percent and the final day where possible.

## Measured

Require a reduction against the stronger regional control and agreement of the seven and five-station paired comparisons before carrying any change forward. A localized result does not qualify as a network improvement. Check days 1–5, days 8–14 and day 14 alongside whole-window error. Do not compare a missing competitor horizon.

## Results

At Port Chicago the 14-day sensor-only error was 2,004 µS/cm. Keeping the earlier simulated tide and a constant 25-hour level offset gave 1,475. A five-day decay gave 2,200, with 2,877 for the raw reconstruction and 3,772 for holding. The mean within-block tidal error was 1,253 for the constant offset versus 1,623 at the standalone sensor.

Across the 122 station launches with a held reference, a constant correction gave 413 versus 389 for the five-day decay. An equal mixture of the meter and fading predictions reduced this to 365 but made 40 cases more than 5% worse. Outside the eight previously flagged stations the same mixture increased error from 296 to 300.

The equal mixture beat archived DSM2 QUAL 17 of 21 times compared with 18 for the fading correction. It won 11 of the 15 stricter comparisons. The earlier ramp won all 21 but had higher average error at 828 versus 624 for the mixture.

## Physics

Low-frequency concentration and the oscillating tide contribute differently. A correct level can coexist with a poor tide estimate.

## Prediction

A single correction worked better at the mouth and worse on the wider network.

## Decision

Keep the stronger historical controls and test a separate change to tidal phase and range.

## Limitations

This diagnostic separates simulated and observational components at a meter. Its predictions do not conserve transported salt. Prelaunch historical inputs have no operational availability guarantee.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the stronger historical controls and test a separate change to tidal phase and range.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-travel-partition-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-travel-partition-20261229.json)
