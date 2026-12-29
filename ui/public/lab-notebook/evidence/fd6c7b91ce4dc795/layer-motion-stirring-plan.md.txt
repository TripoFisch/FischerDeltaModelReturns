# Does timing of bed stirring matter when we keep the full tide’s speed scale?

Registered December 29, 2026 UTC before evaluation.

Using the absolute lower velocity with a bulk resistance scale strongly increased the flume errors. Does changing only when stirring acts help if the same volume continues to flow?

Use the 35 Delft cases, unchanged moving memory control 14 and density control 6 at 250 and 500 m. Restore the earlier linear bed sink in all treatments. In a periodic tide, use the preceding completed tide to scale the bottom velocity forcing of turbulence so that its root mean square matches the bulk current (20). Repeat with a layer-averaged root mean square velocity proxy (21). In a third treatment preserve the bulk speed pattern but shift it to the bottom-current phase using the difference of first harmonic arguments in the preceding tide (22). Interpolate by time, never by concentrations. On the first tide or where the phase is undefined keep the original control. Preserve the vertical viscosity law, salt and prescribed water.

Retain all numerical failures and unsettled runs and the original resolution tests and mass limits. Verify the normalized forcing and signed phase shift on analytic synthetic signals. Require better maximum, retreat and swing errors on both grids versus control 6, no added unsettled cases, inspect mode 14. Use all 35 maxima and 32 retreat and travel distances with the same threshold in prototype kilometres.

This is a periodic laboratory test. Cyclic access to the prescribed hydraulic tide and a previous full velocity history is valid here. It would require a different causal implementation before application to a nonperiodic field tide. Matching a speed norm does not fix all sources and sinks of mechanical energy. No Bay setting is inferred.
