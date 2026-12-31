# Did the northern inflow supply too much water to the Delta?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-forcing-20261231.html) · Forecast scoring · 2026-12-31 · completed

The large November miss appears in the water entering the network. During week two the source averaged 595.96 m³/s against 295.46 at Freeport. Even before interpreting tides, the upstream difference accounts for most of the downstream bias.

## Question

How much of the November Freeport excess is already present in the upstream input, and could clock, unit or averaging errors account for it?

## Method

Trace the original Sacramento input to node 330, check the DSS settings and recover the applied transport rates. Keep the 15-minute source schedule, five-minute hydraulic steps and measured 15-minute target times distinct.

Test the whole reach and a shorter control starting at node 330. Preserve the original fractional failure at the upstream dead end. Check a one-litre absolute limit there and the unchanged 0.001 relative bound at every active section.

At Freeport compare four historical models. Test the original midpoint, calibration location, sign, units, time shifts, extra smoothing and three source continuations. Report instantaneous discharge, complete 25-hour means and departures on common clocks.

## Measured

Signed flow, RMS error, standard deviation, matched timing, storage, numerical balance, plateaus and centered stage at the original and alternative support.

## Results

Sturgeon RMS flow error was 10.65 against DSM2 at 10.68 m³/s on 2,672 earlier pairs, and 120.37 against 120.42 on 5,207 later pairs. The linked experiment gave 12.04 and 116.04. These are reconstructed controls.

On November 19, week one had 597 pairs and Sturgeon bias of −10.16 m³/s. Week two had 653 pairs. Its modeled mean was 589.49 m³/s. The +294.03 bias comprised +300.50 from incoming water less measured flow, −0.48 from other sources, −5.99 from storage and negligible remainder. Both solvers gave 304.55 RMS error. These counts differ from the four-gauge balance, which requires simultaneous readings.

The last 79.5 hours repeated the same upstream rate. On 455 complete week-two windows, the observed 25-hour means varied over 44.50 m³/s and modeled means over 191.44. Departures from those means were too weak, with standard deviation 68.07 against 100.37.

No missing boundary setting appeared and the last recorded value matched the instantaneous hydraulic input within 0.000142 m³/s. Every active section passed. The six Sturgeon failures of the original relative check were confined to the closed tip. Its largest integrated absolute discrepancy was below 6 × 10⁻¹⁷ m³. The separately registered absolute and shortened-section checks passed.

Moving to the calibration point lowered later error to 120.17. Using station estimates 15 minutes earlier reduced error from 120.67 to 118.01 on 4,868 shared later clocks. No shift, location, unit, sign, smoothing or persistence test improved all comparisons.

Replacing the future source immediately with its last complete 25-hour average suggested a November week-two error of 75.82 m³/s. It worsened week one from 60.89 to 129.92 and earlier pooled error from 10.65 to 52.77. This arithmetic screen omits hydraulic propagation.

## Physics

The archived Sacramento supply becomes much higher than the observed average over a tidal day. Local storage and other inflows only partly offset it. Both models inherit much the same error. The algebra separates fluxes, but cannot assign fault to the forecast center, an observed tide or a particular fallback rule.

## Prediction

The held tail and week-two bias warrant direct testing of the upstream supply. Neither a universal clock adjustment nor attributing the entire discrepancy to the station location survives these controls.

## Decision

Leave clocks, units and upstream inputs unchanged. Test the three fixed supply continuations with full hydraulic routing and require an archive of timely observations and forecast vintages before a prospective decision.

## Limitations

The original November package cannot prove which upstream forecast was received by any issue. Its early historical periods may incorporate later measurements. Recorded controls are not as-issued forecasts.

The Freeport gauge family is also used in boundary construction. The instantaneous upstream rate is applied well upstream of the scored meter. The mean water-level offset is datum-sensitive and is excluded from the centered-stage assessment.

## Reproduction

Use freeport.py, short_cut.py, grade_free.py and verify_free.py in the order given in reproduction.md. Preserve the failed relative dead-end check and its independent follow-up.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Leave clocks, units and upstream inputs unchanged. Test the three fixed supply continuations with full hydraulic routing and require an archive of timely observations and forecast vintages before a prospective decision.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-forcing-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-forcing-20261231.json)
