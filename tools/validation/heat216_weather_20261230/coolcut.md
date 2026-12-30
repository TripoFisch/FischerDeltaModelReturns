# How does weather availability change the thermometer guidance?

Registered 2026-12-30T17:29:52.529074+00:00.

If the long-range air and wind forecast stops at week one, does the rolling thermal estimate remain helpful?

A local point estimate can rely on the weather twice. The channel model responds to heat and drainage, while the point formula uses forecast thermal exchange and smoothed predictions at other channels. Truncating only the local air series would leave a long-range weather signal in the donor forecasts.

Use the existing complete simulations with full weather, cutoffs at three, seven and ten days, and only pre-issue weekly meteorology. Recalculate the corresponding forecast derivatives, signs, donor atmospheric estimates, channel inputs and damping with each scenario, preserving the same prior observation screen, slow increments, harmonic fit and rolling cooling clock. Require identical issue-time values, repeated cloud and resulting shortwave, warm-up and source water. Keep tag sensitivity and the separate older channel comparator fixed under their original missing-weather assumptions. Poison unused future GFS values and verify direct and donor inputs do not change under each short scenario. Reproduce the earlier rolling result and corresponding channel-only scores first. Compare paired temperatures, holding, changes and second-week errors separately on the two instrument groups with whole-launch contrasts. Require the full weather advantage over the primary seven-day truncation and holding on five of seven dates and the upper end of the seven-launch difference range below zero before claiming added long-range guidance skill. This is an archived GFS sensitivity, not operational NWS verification. No measurements arriving after issue may enter a prediction.

See [shared controls and decision criteria](design.md).
