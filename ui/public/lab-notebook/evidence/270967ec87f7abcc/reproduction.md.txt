# What a conservative change can and cannot explain

The two sloughs do not begin at one junction. Channel 419 carries the main river from the Sutter fork at node 339 to the Steamboat fork at node 340. The channel is about 2.54 km long. Each node has an external forcing entry in the archive. There are no direct gates or pool connections at either node in the original graph. The two gauging sections lie some distance along their respective branches. Their sum need not equal the flow through any one station.

## A bound with perfect hindsight

Let a and b be the two flow errors at the same timestamp, in m³/s. A redistribution +d and −d leaves the combined error a + b unchanged. For that timestamp,

    (a + d)² + (b − d)² = (a + b)² / 2 + 2 × (d + (a − b)/2)²

The smallest possible value of the right-hand side is therefore (a + b)² / 2. Achieving it requires knowing both measured errors. It is only a lower bound on any forecast that changes the split and keeps the sum fixed. Measured values never enter a forecast here. No adjusted prediction files are retained.

The tighter test restricts the mathematical exchange to preserve direction at the inlet and the projected location. With the existing linear projection that also preserves direction between them if there was no sign change initially. A crossing within the arm or zero at an endpoint excludes transfer. The same decomposition after removing each site's mean error is reported separately. The complex tide comparison uses the [same two designs](../fork_response_20261231/plan.md). It measures semidiurnal error, a subset of the signal.

## Local scales

Water stored in the connecting river reach changes with local surface level. Its estimated rate uses the change of storage over the preceding modeled five-minute step. Both upstream reach segments use inlet rate minus station rate. These are model-based scales and can overlap pieces of the error account. Comparing magnitudes cannot show that storage caused an error.

At a fixed throughflow, an equal fraction of a change at Sutter must pass through the connecting main river in the opposite direction, absent other changes. In a linear, frictionless momentum balance for a sinusoidal additional rate, the acceleration head amplitude is ω times that rate amplitude times the integral of 1/(gA) along the connector. Here the area A is evaluated at 1.5 m NAVD88. This is the inertial term alone. The records cannot isolate the frictional, nonlinear or backwater response. The observed tidal level contrast is between the two slough gauges. The modeled contrast spans the upstream junctions. No absolute measured level difference was used.

## Reproduction

Run `split_bound.py ARCHIVE_BASE PRIVATE LAB216 PROJECTIONS STORAGE NEW_OUTPUT`. The position-controlled archives are those from [steamboat-projection](../steamboat_projection_20261231/plan.md). STORAGE is the private directory from [branch-storage](../branch_storage_20261231/plan.md). Keep the aggregate tables and run `verify_bound.py`. Sample counts refer to timestamps common to both sloughs and both measured quantities. The paired RMS error divides total squared error by twice this count.
