# Why did an identical branch shift a distant station?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-chadbourne-identify-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A numerically equivalent pair of 477 channels can change a remote withdrawal in the full network. The isolated reach and salt arithmetic alone reproduce the original with high precision.

## Question

Which part of the numerical calculation broke equivalence at Tom Paine Slough and in the marsh?

## Method

Test same-input repeats, ordering, dummy geometry, tracer-only and hydraulic-only controls, timing and nonlinear iteration at unchanged issue dates.

## Measured

Numerical differences across reach, station, stage, flow, volume, salt and lead. No scoring against observations.

## Results

The undivided reconstruction and direct transport replays matched the earlier controls on all three dates. All 108 isolated tests on fixed endpoint levels passed at 300, 150 and 75 seconds. The largest flow difference was 2.77 × 10⁻¹¹ of peak, with volume within 5.81 × 10⁻¹⁶.

In October the nominal split shifted a conductivity by 318.664 µS/cm. Switching the width assignments reduced the largest change to 0.914, a half split gave 0.919, and a 0.2% branch gave 245.783. All failed the numerical check. Reducing tolerance from 10⁻⁴ to 10⁻⁶ required 44 time subdivisions per run and still left 298.412. That retry count prevented further coupled tightening.

With the original hydraulics, double-precision transport partitions stayed within 4.73 × 10⁻¹¹ µS/cm. The zero-share column gave exact identity. Single precision reached 0.000421, above the strict 0.00001 test but within 0.1. Joining the split water before transport still gave the full October discrepancy.

August passed the practical check in one order at 0.085 µS/cm but changed by 951.218 in the other. November reached 0.693 and 0.903. Water and salt balances stayed within one part per million. The October difference was already present at the end of warm-up before the salinity update.

The separate channel_cut.py and the Sherman circuit.py also add channel columns. They have different designs. Those interventions warrant their own same-physics controls before attributing remote effects. No failure in those studies follows from 477 alone.

## Physics

The combined hydraulic trajectory changes before the gauge calculation. A direct tracer split with unchanged water cannot explain the anomaly. A large jump at Tom Paine is consistent with discontinuous stage-based withdrawals.

## Prediction

These are equivalent-model controls. They cannot establish forecasting skill or a missing physical pathway.

## Decision

Reject the unqualified split. Preserve timing, command and conservation controls for all new branch tests and isolate adaptive stepping and individual gates.

## Limitations

The original dates are development cases. Some controls deliberately separate coupled processes.

## Reproduction

Use the same frozen packages as the 477 flow test. Run chadbourne_identify.py CASE ARM in order icurr, itwin, iswitch on aug19, oct03 and nov02. Add ihalf, itiny, itight and itight2 in October. Run chadbourne_channel.py aug19 oct03 nov02. Run chadbourne_transport.py CASE ARM for jsame, jexact, jjoin and j32, plus jzero, jflip, jhalf and jsplit in October. End with chadbourne_identity_check.py.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Isolated gate feedback from fixed-water transport. Reported both carrier orders and all three clocks.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-chadbourne-identify-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-chadbourne-identify-20261229.json)
