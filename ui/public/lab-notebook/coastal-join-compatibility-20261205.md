# Coastal join: feasible local constraints, rejected global smoothing

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-compatibility-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

The seam's bed depths agree exactly, and 384 local compatibility checks do not establish an unavoidable gradient failure. A single geometry-scaled global regularization nevertheless moves four gradient failures from the first day to the last, rather than removing them. Its worst gradient ratio worsens from 2.33 to 2.46. The candidate is rejected and production remains unchanged.

## Question

Are excessive coastal correction gradients forced by the imposed interface constraints, or can a different global correction objective resolve them without relaxing conservation or current-quality checks?

## Method

Freeze a diagnostic using the existing November 21–December 5 development fields, published geometry and 16 previously exposed times. Select all 24 coastal triangles touching at least two constrained seam or land edges from topology, before inspecting their new outcomes.

For each of 384 triangle-time cases, retain the P2 representation's divergence-free linear transport and both prescribed normal-flow moments. Minimize the largest vertex velocity-gradient norm over the remaining local degree of freedom. This relaxes neighboring-cell constraints and therefore supplies a necessary local bound, not a globally realizable solution.

Independently check every local optimum with separate Cartesian gradient solves, Gauss moment quadrature and derivative-free Brent optimization. Neither checker imports the producer's minimization implementation.

After the local diagnosis, freeze one global follow-up: add a correction-gradient penalty to the existing transport energy, with a weight of one and a length scale determined by each triangle's mean squared edge length. Use the fixed bed depth in that objective, retain the exact seam moments and quadratic-time interpolation, and leave every physical acceptance gate unchanged. This is numerical regularization, not added physical viscosity.

Run the same 16 development checks in both retained precision modes. Advance to the full 1,345-time cohort, native transport, radar and dye tests only if every development gate passes. Preserve the failed candidate and do not tune another weight after seeing the results.

## Measured

Local constrained rank, nullity, conditioning, moment and divergence residuals, optimality certificates and minimum attainable vertex gradients.

The 66-edge seam at all 16 times: bed and total depth, water-level differences, normal and tangential velocity differences and required transport correction.

Global conservation, both normal-flow moments, maximum speed, within-cell velocity gradients and interior tangential jumps, with matched before/after results at every retained time.

## Results

All 384 local cases pass the necessary gradient screen; the largest minimum/control ratio is 1.07479, below the unchanged limit of 2. Independent optimization agrees to a maximum absolute gradient difference of 6.13e-16 per second. These results rule out local infeasibility in the tested relaxed problems, not global incompatibility.

All 1,056 seam edge-time bed pairs match exactly. Published seam bed depths span 7.66–68.2 m, and none reaches the 100 m coastal carrier cap. That cap is not the explanation for the seam mismatch in these inputs.

Water levels remain inconsistent across the interface: maximum absolute difference 0.29219 m. Per-time mean Bay-minus-coast differences range from approximately -0.091 to -0.260 m, with spatial standard deviations of about 0.013–0.021 m. This does not identify a datum error; datum, forcing and model bias still require separate evidence.

The single global regularization improves the maximum gradient ratio at eight of the 16 times and worsens it at eight. It removes all four original first-hour failures but creates four at the final-hour window. The failure count remains four of 16, and the worst ratio worsens from 2.33078 to 2.45631.

All retained conservation, seam-moment, speed and tangential-jump gates pass, but the gradient rejection remains decisive. The largest tangent ratio worsens from 0.64738 to 0.96703, still below its limit of 1. The largest speed ratio is 1.00073, below its limit of 2.

Independent dense checks at 125,751 points per failed triangle confirm all four gradient rejections. The local diagnostic used approximately 2.82 CPU seconds and 421 MB peak memory; the global development run used approximately 3.76 CPU seconds and 724 MB, within the existing bounded research allocation.

## Physics

Conservation is preserved, but acceptable velocity gradients are not. The local feasibility diagnosis is useful; neither independently optimized cells nor the rejected global correction constitutes an eligible physical carrier. The production section-discharge correction and its known local continuity and level-consistency limitations remain unchanged.

## Prediction

No predictive improvement is established. This candidate failed the predeclared physical admission gate, so no full-cohort, radar, native or dye result is claimed. Previously exposed development fields are not a forecast holdout, and a conservative correction alone cannot establish observed current accuracy.

## Decision

Reject the global regularization and retain the production carrier. Do not transplant the independent local minima into a field, tune the weight to these failures, or deploy a candidate merely because it conserves transport. Further work must address global interface compatibility and source-current accuracy under the same gates.

## Limitations

Vertex minimization supplies a necessary local lower bound. Passing it cannot prove that a globally continuous streamfunction satisfies all gradient, speed and tangential constraints.

The global candidate was screened at 16 exposed development times, not the full 1,345-time cohort. Its rejection is decisive for this candidate; it does not prove that every possible conservative representation must fail.

The gradient limit is a retained engineering screen relative to the control field, not an observational truth threshold. Passing it would still require matched current comparisons against observations and strong baselines.

Full-depth transport continuity at this seam does not turn the offshore capped carrier into a full-depth ocean water-budget model. The different source water levels and absolute baseline volume-continuity errors are unresolved.

## Reproduction

Use the frozen plans, source archives, input hashes and compute receipts in the evidence manifest. The operational amendment corrects the research slice name before execution; it does not change scientific gates.

The complete local cases include coordinates, depth, base velocity, all constraints and minimizers, allowing the independent local checker to run without the producer. The failed global slices and separate dense checker reproduce the rejection without a new field solve.

To rerun summarize.py, extract the package into tools/validation/coastal_join_followup and save the separately linked, unchanged E4 baseline summary as tools/validation/coastal_flux_e4/results_summary.json. That sibling file is an explicit dependency of the matched-table calculation. The compact package does not include all frozen source-model forcing files needed for a new global solve; those paths and hashes are in the declarations.

Source-code downloads on the website have a .txt suffix; save the checkers as .py files before running them. The local checker needs NumPy and SciPy; the dense gradient checker needs NumPy. To reproduce the comparison figure, save the linked plotting helper as transport_review_plots.py and run it with --coastal-comparison comparison.json --output-dir figures, using NumPy and Matplotlib.

Consult the matched comparison for all 16 times rather than inferring success from a selected time or the conservation residual alone. Historical E4 evidence remains unchanged.

## Record history

- 2026-12-05 · Completed the frozen local diagnosis and one declared global regularization on compute. Independent review confirms the local bounds and the rejected global gradients. No candidate, field or deployment was promoted.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-compatibility-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-join-compatibility-20261205.json)
