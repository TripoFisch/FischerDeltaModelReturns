# Do channels aligned with the wind lose more heat than crosswind channels?

Registered 2026-12-30T16:06:57.173778+00:00.

With one weather forecast, does limiting the exchange over the sheltered edge of each water strip improve Delta water temperatures?

A following wind has more fetch over water than a wind crossing a narrow strip. The bank can shelter a near-surface layer, reducing the amount of open-water turbulent exchange. This differs from subtracting the speed of moving water. Test a fixed wake scale without assigning land cover or tuning the wake to observations.

Use only the native pre-issue GFS directions and exposure windows, seven matched starts, prior measured control and frozen [beam shade geometry](shadow.md), including unmatched-channel treatment. Hold all incoming radiation, upstream heat, initial temperature, water motion and exchange constants fixed. Vary the wind-dependent part of the two bulk exchange laws, without modifying their constant terms. Within each local strip let that part recover as 1 − exp(−x/L) with distance x from the upwind bank. Use L = 20 m as a stress scenario, ten times the 2 m obstacle from the beam study. Neither height nor length is measured. Average analytically across the current modeled width and weight by centerline segment length. On each bank-parallel line or unmapped channel leave wind unchanged. Require at least 95% modeled surface-time support inside the native interval. Test the measured orientation against a quarter-turn rotation and a uniform distribution of bearings, all at the same length. Require the primary to beat both controls at both channel and station as well as shared forecast gates. Record RMS wind change, weighted mean change, native time support, hashes, heat budgets and paired outcomes. No inferred local wind velocities or actual bank heights. No protected dates.

See [shared controls and decision criteria](design.md).
