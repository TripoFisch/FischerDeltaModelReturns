# Can vertical shear account for the early reversal at Turner Cut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/turner-shear-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A vertical shear correction reduced flow error at every measured branch on every start, yet failed the October pulse. At Turner Cut the current still went the wrong way on 145 of 278 rising readings.

## Question

When fast surface water and slower bed water accelerate at different rates, can their extra inertia and shear dissipation explain the reversal without adding energy to the branch?

## Method

Use only the seven previously opened August 19 to November 19 development replays and exact gauge masks in delta_turner_transient_20261230. Check the original water and station receipts before loading any trusted local archive. No new windows, future adjustments or verification records. All water inputs are retrospective and the marks remain those of the original pulse.

At five minutes, solve a pressure correction across all 553 reaches. Retain original boundary heads and operations, endpoint storage and positive tangent Manning drag. Infer the pressure needed for the original mean flow. Add the inertia of a normalized logarithmic velocity profile, with excess shape factor (sqrt(g) n / (0.4 R^(1/6))) squared. The main case filters acceleration through the first vertical diffusion mode, using the reach hydraulic depth and K = 0.4 u* H / 6. Compare a pure excess inertia limit and a negative control with no change. Initial velocity history equals the initial flow. No local tuning.

Check identity and free-node continuity below 1e-7 cubic metres per second, momentum residual below 1e-8 m, and nonnegative extra dissipation including initial and final stored energy. Test manufactured constant flow, step changes, repeated reversals and damping. Compare flow RMSE, MAE, signs, 745-minute timing, centered levels, hold and missing counts at the seven previous stations. Compare early and late replay groups without treating either as blind.

Require Turner pooled RMSE, MAE and phase improvement, at least five starts improved, no station flow or centered level RMSE harmed over 1%, and at least 90% correct signs with gross passage 80 to 120% on both October rise and retreat. Keep operational parameters fixed even on success pending independent evidence.

## Measured

Discharge in cubic metres per second, relative level in metres, absolute lag in minutes, wrong and strongly opposing directions, pulse passage ratios, conservation, extra work and sample coverage.

## Results

The seven replays provided 9,293 Turner flow pairs. The last available reading scored 55.75 cubic metres per second of root mean square error. The original scored 43.33, the shear response 42.42 and the simple inertia limit 42.48. Mean absolute error fell from 32.55 to 31.89. The main tide arrived 83.87 minutes early instead of 85.81.

All five flow stations improved, as did five of the six supported water levels. Turner centered water level error rose 1.94% from 9.76 to 9.95 cm. The original sampling leaves two stations without flow scores and one without a level score.

The rising water transported 1.83 times the measured gross amount during the marked October intervals. The model opposed 145 measured directions both before and after the change. On the retreat the count fell from eight of 237 to seven.

All twelve solver and manufactured tests passed. Maximum continuity and momentum residuals were below 1e-12 cubic metres per second and 1e-14 m respectively. All seven replays repeated identically.

## Physics

A logarithmic velocity profile stores extra kinetic energy. The delayed response obeys the added work budget with nonnegative loss, including time discretization. A pure inertia change produced a similar result, so the location or cause of actual shear remains uncertain.

## Prediction

These comparisons use historical inputs and section averages over the replay. They do not establish operational skill or a gain against DSM2.

## Decision

Keep the shear equations for broader testing. Reject operational replacement. Neither response fixed the rising direction or passed the Turner water-level guard.

## Limitations

A log profile is a controlled approximation. It does not prove a measured vertical velocity profile, distinguish bottom stress from unresolved form drag, or account for active gates. The issue-time mean flow and the mean sections incorporate hindsight. No new forecast or transport claim.

## Reproduction

Follow the linked derivation and commands. From the repository root run python -I tools/validation/turner_shear_20261230/review.py to recover the table without any original data.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · The initial support check detected a missing category for quarters outside the pulse. Restored the earlier definition, verified identity for all categories, then ran the seven starts twice.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/turner-shear-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/turner-shear-20261230.json)
