# Can asymmetric tide and drag restore the winter ebb?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-distortion-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Generating shallow tidal products after the local delay and estimating signed drag reduced error at all six current launches.

## Question

The astronomical tide improves the current RMS but can still delay one of the two reversals. Does representing shallow-water deformation in the local current basis help?

## Method

Build a two-band linear local transfer of lunar and solar diurnal and semidiurnal signals. Form the separately fitted real diurnal and semidiurnal currents with their 90-degree quadratures. Generate pair products in the local quadrature basis. Resolve sum and difference frequencies, harmonic generation and slow rectification.

Compare the previous compound solution with three physically distinct alternatives. Generate the sum and overtide products in the locally delayed coordinates, then add difference products or quadratic signed friction of the estimated current with the same construction on the quadrature. Include an independent signed-friction correction to compound and the union with the local-generated terms. Fit current layers and salt difference separately with a common tide basis. Report conditioning, RMS, reversals and opposing-flow capture.

## Measured

Keep only preissue observations and computed future astronomy for generation. Require simultaneous improvements over the compound solution at every adequate velocity issue, including separate directional timing, and inspect week-two performance and salt separately. Retain failed transfers.

## Results

Average current error fell from 13.35 cm/s for the earlier astronomical estimate to 11.94 with local delay and drag. The alternative with slow difference terms averaged 18.26. Using all terms gave 15.12.

Winter ebb error at Bay Point fell from 27.09 minutes for compound astronomy to 23.95 for the local formulation. The seven-band comparator still did better on the same matches at 20.40.

The delayed drag method predicted 26 of 227 opposing rows correctly with 50 false alarms. Bay Point vertical conductivity error averaged 1,562 µS/cm, down from 1,572. Unreliable January Toland records gave extreme errors in the difference-term arms and remain visible.

## Physics

A signed speed-squared term can represent a lateral or vertical average of bottom friction. The fitted coefficient need not equal a physical drag coefficient.

## Prediction

The current RMS gain survives across dates. Reversal timing and opposing-layer capture do not satisfy the full selection rule.

## Decision

Keep the local distortion basis. Test prelaunch background change and measured shear timing separately. Reject the unstable slow-product expansion.

## Limitations

These tests revisit known issues. Quadratic products model tidal distortion, without simulating any bed shear measurement.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep the local distortion basis. Test prelaunch background change and measured shear timing separately. Reject the unstable slow-product expansion.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/forecast-layers-distortion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/forecast-layers-distortion-20261229.json)
