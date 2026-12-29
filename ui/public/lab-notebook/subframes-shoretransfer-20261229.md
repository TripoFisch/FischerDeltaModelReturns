# Does the same free-bank current transfer to the finer shoreline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-shoretransfer-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

The free-slip correction passed the four-hour velocity and flow checks on a second shoreline. A single edge can still carry a correction whose midpoint points the other way.

## Question

Can the newly passing velocity screen survive a different grid without tuning?

## Method

Use the existing shoreline refinement archive with 125 hourly native pressure frames at rows 97 to 593. Keep four-hour endpoints and hide intervening hourly velocities. Preserve the same pressure-time operators, tangential boundary freedom, contact flows and energy costs. Compare the combined gradient and pressure target, pressure projection alone, and gradient alone. No new reference solve or use of a held-out season.

Recompute the two linear controls on the identical mesh, support and hidden hourly reference times. Check all four regions, bank conservation, extra flow profile, flux, signs and numerical checks as before.

## Measured

Require the original velocity and flux thresholds. This is a mesh transfer only. It cannot qualify as an independent time test, check every quarter hour, or authorize a release.

## Results

The shoreline grid released 58 tangential components. It had 93 hidden hourly states, 15,861 connected wet triangles and 1,475,073 velocity comparisons. All twelve combinations passed the numerical and velocity requirements.

The pressure projection, gradient penalty and natural cubic lowered RMS from 0.18272 to 0.01799 m/s against linear velocity. The largest discrepancy fell from 1.309 to 1.069 m/s. It exceeded the pressure-only control at 0.675 m/s. That control had 2,882 section misses out of 2,883. The corrected estimate had none.

At 140 of 6,324 active midpoint comparisons the added transport opposed its section mean. Linear time interpolation with the same spatial treatment had a smaller 0.791 m/s maximum but a higher 0.02071 m/s RMS.

## Physics

The shoreline comparison changes mesh geometry and supports transfer of the numerical correction at the available clock. It does not test every quarter hour or the full moving shoreline.

## Prediction

The same historical discharge run and ideal tide drive both meshes. Some earlier contact locations vary by mesh. This is neither a new seasonal event nor a comparison to a field instrument.

## Decision

Retain the free-slip approach for research. Test direction along actual launch paths, uninterrupted wetting and drying, new times and total runtime before considering operational use.

## Limitations

The archive has no intervening quarter-hour pressure states on this mesh. A different shoreline representation with the same forcing is not an independent field event.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the free-slip approach for research. Test direction along actual launch paths, uninterrupted wetting and drying, new times and total runtime before considering operational use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-shoretransfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-shoretransfer-20261229.json)
