# Can water turn along a bank without crossing it?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-slip-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Allowing motion along straight banks while preventing flow through them gave the first solutions to meet the current and section thresholds at both clocks.

## Question

Do the remaining hourly peak errors come from fixing both components of transport to zero where an opening meets a straight bank?

## Method

On the same original graph release one tangent degree of freedom at every node touching exactly one fixed shore edge. At a true corner with multiple bank edges retain zero transport. Keep all normal boundary constraints and all previous shared-edge conditions. Use the prior combined native projection with shear penalty, the same target without the shear term, and the pure gradient alternative. No per-channel tuning.

Use the same four retained-frame time operators, both spacings and the same hidden velocity references. Report changes in the extra flow at the midpoint and endpoints, especially opposite directions and stationary points. Release tolerance, minimization, conservation, continuity and full-domain and near-channel peak and RMS requirements remain unchanged.

## Measured

Require the same velocity, pressure and numerical checks at both clocks. Verify the newly free nodes have no normal transport across the solid edge. Reject a method as a general velocity solution if release-point direction or the unexamined time and grid still require work. Do not change any earlier study or operational model.

## Results

Releasing one tangential component at 54 vertices reduced the discrepancy near the restored openings. Eleven of twelve space and time combinations passed both spacings. The remaining combination used only the pressure projection with linear time interpolation.

At one-hour spacing the pressure projection, gradient penalty and natural cubic gave an RMS difference of 0.00078 m/s and a maximum of 0.08793 m/s. The linear velocity control gave 0.01226 and 0.09889 m/s. All 11,532 section checks passed.

At four-hour spacing the same case gave 0.01446 m/s RMS and a 0.677 m/s peak against 0.15639 and 1.180 m/s with linear velocity. The peak remained worse than the pressure-only control at 0.427 m/s. The pressure-only control missed 14,408 section checks.

The opposite midpoint directions in the added flow rose from 286 to 793 of 15,617 active hourly edge comparisons. The sign of the whole current at a release point still needs direct testing.

## Physics

The added current can turn around an opening without penetrating the bank. Enforcing an edge integral leaves its local values free.

## Prediction

The original comparison used known synthetic tide and pressure fields and every actual modelled contact discharge. It has no independent forecast target.

## Decision

Advance the free-slip method to a separate shoreline test only. Keep the stricter direction, trajectory and independent-time questions open.

## Limitations

This is a development test on a known discrepancy. The boundary change concerns only the extra current. The projected instantaneous velocity has no independent measured validation.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Advance the free-slip method to a separate shoreline test only. Keep the stricter direction, trajectory and independent-time questions open.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-slip-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-slip-20261229.json)
