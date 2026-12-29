# How much of the Eastern Scheldt replay has real exterior forcing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-support-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The original nominal fortnight has 79 hours of unsupported initialization and early forcing. Requiring measured exterior times removes 31 missing hours from the scored interval.

## Question

Does the legacy 14-day comparison change if the calculation starts only when the exterior sensor is reporting?

## Method

Inspection of time stamps alone shows the first ordinary exterior value 79 hours after the original simulation start. Keep the original constant left extension only for a literal reproduction of the earlier scripts. On that calendar report interpolated targets for comparison with the earlier results and exact targets as the main score. Also report exact pairs with contemporaneous exterior readings and after two elapsed spin-up days from the first exterior reading.

Independently restart all normal-tide cases at the first exterior sample, with no unsupported boundary extrapolation, then score after 48 hours. Use common native readings, the same true calendar and a strict quality sensitivity using only code 00 at both target and exterior. Report these shorter results separately. For Pia retain the original start and score. Use all 10-minute measurements and report the 00 sensitivity. At each date split by the signed change in exterior stage since the last measured sample. Report slack separately. This is a tide-direction proxy, not a local velocity measurement.

Require the legacy-control interpolation scores to match to 0.1 mm or explain a component difference before proceeding. Use 300 s for the main step and 150 s as a sensitivity. Reconstruct the current no-warning policy before direction or aperture changes. Use identical clock masks across variants, including closures. Require interior and exterior at each paired instant and finite trajectories. An optional early warning is outside the main experiment.

Require absolute gate flow under closure below 0.01 m³/s and inspect signed work and discharges with a tolerance at numerical slack. Compare the exchange at the Roompot channel end and the gate. Use 0.1% of the typical absolute tidal volume as a cumulative signed closure tolerance against a second total-storage check if supported. Report numerical discrepancies rather than forcing closure.

## Measured

Preserve the original 90 percent availability rule. If a complete 14 days are unavailable, withhold that verdict. Never substitute the shorter period for a full fortnight. Test each earlier progression rule on the shorter record and on both supported storm samples. Quality code 25 remains a sensitivity unless its meaning is verified. A long spell of identical observations is a warning, not grounds for correction.

## Results

The first exterior and Roompot Binnen values arrive at 07 UTC on 25 November 2026. The previous driver extended that first value backwards. The target interpolation method gives 65.24 cm averaged across gauges, while exact common clocks give 54.78 cm.

There are 1,831 common observations per site in the ordinary window, 90.78% of the nominal count. A restart with 48 hours to settle leaves 1,543 fully supported pairs and gives 54.20 cm. The difference after matching that shorter period to the old run is below 0.001 mm.

Each Pia site has 361 exact pairs over 60 hours. Parsed storm times agree with the explicit time-zone offsets. Removing code 25 in the pairing check gives 49.12 cm versus 49.14 cm overall.

## Physics

A flat early boundary is not measured tidal forcing. The remaining exact observations are regular, with separate quality flags retained.

## Prediction

The score change reflects a change in observation support. It supplies no evidence of improved prediction or 14 full days of observed boundary forcing.

## Decision

Retain the legacy result with a support warning, report the fully forced restart separately and withhold a complete 14-day assessment.

## Limitations

These are hydrodynamic reconstructions on short windows. The exterior inside any time step is an input from the measured series and not a forecast. The three receiving gauges represent point stages at fixed instrument locations, not section flow or salt.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the legacy result with a support warning, report the fully forced restart separately and withhold a complete 14-day assessment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-support-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-zeeland-support-20261229.json)
