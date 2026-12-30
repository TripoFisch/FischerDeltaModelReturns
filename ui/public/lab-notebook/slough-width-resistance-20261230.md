# Does the model already include the resistance of channel expansions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/slough-width-resistance-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Keeping the mean resistance fixed did not reduce the 599 strong directional errors. The directional and delayed corrections each raised combined flow error.

## Question

Can the spatial distribution of resistance improve both sloughs without charging for drag already represented by the reach?

## Method

Use every previously supported bank-width passage and the same six station windows, neighbor trials, sign thresholds, continuity and 1% limits as slough-form-loss-20261230. Preserve the unchanged control. Do not pick a subset based on scores. First compare each estimated expansion coefficient against the friction already represented by the model. Split the directional coefficient into its mean and its departure for each orientation. Test the directional departure only after removing the common term from modeled friction. Require total directional resistance to stay positive at all flows. Test the mirror control and both alternate spacings. This makes an exact comparison with the full added resistance test.

Second, use changing velocity and travel time rather than a static multiplier. Over the observed bank profile, assume departures from the uniform velocity relax by transverse diffusion. Test an idealized delayed quadratic loss and equal steady drag with zero steady-state correction. Set the response timescale by one channel width divided by mean speed. Preserve the original storage and water balance and verify passive work including the memory reservoir. Keep the first response as a signed perturbation of the original maneuver. If energy or geometry is not supportable, reject or limit the analysis to synthetic tests.

Keep any benefits diagnostic, inspect every station and both weeks, inspect dynamic stability and measurement validity. Compare flows and levels to contemporaneous gauges. Examine whether directional sign remains stable under coarsening. No deployment or permanent changes.

## Measured

Original and adjusted drag, pressure correction, conservation and sign, gauge error and affected coverage.

## Results

The estimated common expansion resistance was 0.33% to 8.31% of the existing resistance at nominal spacing. The time to travel one width ranged from 173 to 1,718 seconds. All 17 profiles retained positive net resistance. Level corrections stayed below 1.43 mm.

On 6,598 paired samples across the two sloughs, flow RMSE went from 31.975 to 32.025 m³/s using directional departures and to 31.989 with delayed resistance. Both worsened Sutter flow in all six weeks. The delay also hurt Steamboat in every supported week. Its small pooled level gain was less than 0.04 mm.

Swapping the two directions did slightly better than the control, 31.928 m³/s. Neither finer nor coarser sampling made the intended direction competitive. The Sacramento gains did not extend to the total of the three branches.

A synthetic no-loss channel exposed an undefined comparison in the experimental solver. Guarding the empty correction set restored the identity. All 40 checks passed and all 18 replay summaries repeated exactly after the repair.

## Physics

A portion of the steady friction can respond to a lagged current without changing the eventual resistance. The dissipation and stored energy were consistent, but the effect is too small to fix the observed reversals.

## Prediction

These are historical pressure responses and cannot establish operational forecast gains.

## Decision

Reject both corrections. Leave the operating friction and forecast unchanged. Retain the no-loss control for future research.

## Limitations

Reach resistance may include roughness and curvature. The memory time represents a physical hypothesis, not a measured mixing distance. Historical caches use hindsight.

## Reproduction

Use the replay and test commands under tools/validation/slough_width_resistance_20261230/README.md.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified passive work, reversal symmetry and the empty-set control before repeating all 18 cases.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/slough-width-resistance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/slough-width-resistance-20261230.json)
