# Can the six mapped interfaces share a continuous transport field?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/crossclock-trace-20261229.html) · Travel across a moving tidal interface · 2026-12-29 · completed

A budget passing at section scale could still reverse at the wrong moment on the mapped axis.

## Question

Does interpolation of local water transport preserve travel direction and the integrated opening budget?

## Method

Use the earlier joint tangent and interior correction to reconstruct a continuous degree-six velocity at each end of every interval. Verify an independent interpolation lattice and compare the earlier certification at exact time slices. For each opening use a four-point Gaussian line integral with varying depth. Compare velocity interpolation with interpolating depth times local velocity, then dividing by local water depth at the desired time. Distinguish the pointwise section integral from the older numerical mean-depth convention.

As two alternatives compare the mean-section time weight extended through the neighbouring cell and an interface-only adjustment of normal transport. Test across all shared edges incident to the six apertures including the spatial endpoints. Evaluate the native mapped axis, not the centre of a wide section. At quarter, half and three-quarter times report first-sign reversals near slack and adverse point directions. Compare exact linear discharge slack with each interpolated trajectory’s pointwise slack where the face changes sign.

## Measured

Require continuity to 10⁻⁸ m/s, the specified section budget, and zero wrong signs above 10⁻⁶ m³/s at all tested times. If an exact slack case is ambiguous keep it separate. Report direction and time failures even for a conserved section.

## Results

Across the mixed original grid’s 123 reversals, linear speed missed the target slack by up to 6.726 s and local transport by 0.398 s. In the four-hour stress case those errors grew to 1,685.7 and 104.6 s.

The local transport blend passed section budgets but had one wrong axis sign on the four-hour grid. A separate time weight for each opening kept the correct sign but gave jumps up to 0.134 m/s at neighbouring edges.

## Physics

Depth varies along the section, so a local point can have a different interpolation clock than the section. The earlier pressure field and all endpoint values are held fixed.

## Prediction

The test does not establish the natural spread of slack times across a real channel.

## Decision

Reject the discontinuous opening-only rule and keep the partly successful local transport method as a comparator.

## Limitations

The six interfaces use a trial spatial current. A physical bank measurement may reverse sooner than a whole-section integral. This test examines consistency with the chosen opening definition.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the discontinuous opening-only rule and keep the partly successful local transport method as a comparator.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/crossclock-trace-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/crossclock-trace-20261229.json)
