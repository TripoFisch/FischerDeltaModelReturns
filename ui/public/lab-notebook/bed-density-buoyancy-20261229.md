# Does measured layering explain why the bed and surface part company?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-buoyancy-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Cutting mixing whenever measured layering is strong made the Bay Point current errors larger.

## Question

Can two real sensor heights diagnose weak mixing better than enforcing the same mixing everywhere?

## Method

Limit this mechanism to CM24 and TOL with documented upper and lower identities. Omit CM31 because its second series has no designated height. Test instantaneous and trailing 25-hour lower-minus-upper density instead of inferred density. For stable water use the same bulk Richardson reduction 1/(1 + Ri/0.25) as the earlier critical case, calculated on previous half-shear, a half-depth separation and the measured contrast. Retain neutral mixing when reversed. Test a conservative contrast after the 5% opposing shifts and one-sample clock errors.

Use projected adjacent lower contrast with and without these mixing changes. Include friction alone and Martinez–Mallard. Hold all input clocks, observations and resets common. Include an independent upper bound with zero vertical mixing but unchanged bed drag. Use the same two 80% fortnight checks as above.

## Measured

Report every error against the same mean and signed slack target. Require lower second-fortnight RMS error and smaller absolute slack bias than the unmodified local calculation across all eligible records. Verify no salinity contrast restores mixed behavior.

## Results

Across three supported Bay Point months the projected local calculation had 5.797 cm/s RMS error. Direct measured Richardson suppression raised this to 7.842 and the 25-hour version to 8.357. Zero vertical mixing gave 39.408.

The conservative error bound helped in both summers and worsened January. Its overall error was 6.018 cm/s. In January the measured switch even moved the predicted average bed departure seaward at slack.

Toland had insufficient first-fortnight coverage in both available cases. CM31 has no identified second height.

## Physics

Low simulated shear can imply a very large bulk Richardson number even when drag and pressure still require momentum exchange.

## Prediction

The measured jump alone failed the velocity and timing objectives.

## Decision

Reject unconditional suppression. Test finite mixing energy and a limited stirring distance separately.

## Limitations

Both instruments are fixed supports. The vertical range and exact timing of the effective layer mean are uncertain. TOL upper height is unspecified. This is a mechanism test driven by measurements and cannot validate forecasts.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject unconditional suppression. Test finite mixing energy and a limited stirring distance separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-buoyancy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-buoyancy-20261229.json)
