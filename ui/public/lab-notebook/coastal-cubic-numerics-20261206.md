# Coastal cubic transport: numerical failures resolved, physical checks pass, radar gain not demonstrated

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-cubic-numerics-20261206.html) · Bay and coastal interfaces · 2026-12-06 · completed

An equivalent analytic treatment of parallel tangent constraints resolves the 17 previously failed interval problems. All 673 fresh construction tasks and all 1,345 physical times pass, with about threefold less construction CPU. The conservative correction preserves raw continuity residuals, but the subsequent matched radar comparison regresses and blocks candidate dye runs and deployment.

## Question

Can the conservative cubic field be constructed reliably under the original gates, without accepting unresolved optimizer statuses or changing the physical problem?

## Method

Retain the prior full construction, 17 AlmostSolved intervals and failed tighter-refinement hypothesis. Freeze a monotone working-set formulation that checks every original constraint and reconstructs the full original primal, dual, slack, stationarity and gap certificate. Stop that hypothesis when four of the 17 cases remain unresolved.

Freeze an analytic reformulation of scalar tangent SOC constraints into two linear halfspaces. Intersect exactly parallel timewise slabs by separate upper and lower minima, with deterministic tie handling. Map their dual and slack values back into the original SOC system; retain all original physical bounds, the 1e-6 guard, solver tolerances and original full-system certificate.

Test the algebra on manufactured cases, including omitted violated constraints, distinct upper/lower argmin times, ties and dual contributions. Independently verify all 17 repaired original matrices, exact optimizer-coordinate to physical-field reconstruction, fixed endpoints and 51 physical times in both numeric forms.

Run a fresh uniform 16-time development study and then all 337 endpoints plus 336 intervals. Independently reconstruct Cartesian cubic derivatives at all 1,345 declared times, separately decode endpoint and bubble components, and bind packed coefficient parts to every original task.

Independently integrate the new candidate transport over all 753,648 cell-intervals per numeric form and compare every frozen absolute-budget mask. Keep subsequent matched radar evaluation separate from numerical and physical construction.

After freezing science source and evidence, format current helper code for maintainability and verify identical Python ASTs. Preserve exact executed sources and every failed numerical attempt in the public evidence or hashed compute inventory.

## Measured

Complete solver status counts, original full-system KKT residuals and original-unit objective gaps; working-set size and rounds; source, geometry, time and coefficient identities; construction CPU and complete producer resources.

Whole-triangle sufficient velocity/gradient bounds, join and land transport moments, interior normal continuity, all 1,345 sampled times in float64 and decoded high/low form, interval added volumes and all original budget masks.

Offline public reproduction and cross-platform floating arithmetic differences, separately from exact input/source/coefficient byte identities.

## Results

The first working-set hypothesis resolves 13 of 17 cases but leaves intervals 130, 140, 207 and 330 AlmostSolved. It is rejected under its declared stop rule. The separately frozen tangent-slab reformulation resolves all 17; the independent full original-system certificate and exact physical reconstruction pass.

All 19 manufactured tests pass. The fresh development study passes. All 673 full construction tasks resolve: 509 constrained Solved tasks and 164 already-admissible energy solutions. All 1,345 physical times pass in float64 and decoded high/low form, including independent packed-to-task coefficient identity checks.

Full original-system maximum primal and dual residuals are 1.036e-11 and 4.487e-11; maximum dimensionless objective gap is 9.971e-10. No positive guarded-cone or normalized solver-slack cone violation remains. Of 509 constrained tasks, 401 need one working-set round, 107 need two and one needs three; the declared limit is 32.

Comparable construction-task CPU drops from 1,821.61 seconds for the original 673 systems with 17 failures to 608.53 seconds for the fresh 673 with none, a 2.99-fold reduction. This excludes initialization and the separate physical audit. The complete new producer uses 541.21 seconds elapsed, 1,020.71 CPU seconds and 1.972 GB peak memory.

Maximum certified speed and gradient ratios are 1.999997999 and 1.999998000; tangent jump is 0.999999000 against the unchanged 2, 2 and 1 limits. Maximum join zeroth/first moment residuals are 3.729e-10 and 3.502e-10 m³/s.

The new candidate additive budget checks all 753,648 cell-intervals per form. Original compute maximum added cell volume is 1.048e-7 m³ and area-normalized rate is 2.383e-17 m/s. It preserves raw residuals to floating roundoff rather than closing the absolute water budget.

Near-join residual RMS is the raw 0.0003525901 m/s instead of the existing control 0.0029344075, about 8.32-fold lower. Whole-grid RMS changes from 0.0005999170 to 0.0005532881; the uncapped mask improves from 0.0006137862 to 0.0002374399. The cap-touching mask is effectively unchanged and slightly worse, 0.0005970801 to 0.0005970844. All masks remain retained.

Original-energy absolute objective gap reaches 1.04197 and the original max-one-floored relative measure reaches 0.606531, while maximum gap divided by total lift-plus-correction energy is 1.99381e-9. Equivalent exact reformulation and unchanged numeric tolerances do not imply unchanged original-energy optimality precision or an exact minimum.

The separately frozen matched radar record coastal-candidate-current-contest-20261206 reports restored 2 m RMSE 0.248028 m/s for the candidate versus 0.246783 existing control and 0.247620 raw. Late aggregate blocks B4 and B5 regress by 0.370252% and 0.119055%. Those failed gates block candidate dye and production promotion; no predictive gain is claimed.

The public offline replay verifies 22 archives, 958 payload hashes and two exact fragmented-file reconstructions, then passes all physical times and interval budgets. Current helper formatting preserves all 11 Python ASTs; archived executed bytes remain unchanged.

## Physics

The numerical construction is now reliable over the complete frozen support and passes the original conservative transport screens. The replacement removes the legacy correction’s added continuity damage, but preserves the nonzero raw absolute residual and raw land leakage. Spatial sufficient bounds are continuous within triangles; time remains a 1,345-point screen.

## Prediction

Numerical and physical improvement does not establish current or tracer accuracy. The subsequent independently frozen matched radar gate fails; it is a retrospective comparison, not independent as-issued 14-day forecast validation. No candidate dye result exists.

## Decision

Retain the numerical repair, complete conservative-field evidence and failed observational result as research. Keep the live physical field unchanged. Do not tune the reformulation against the radar score, bypass its gate or infer flushing improvement from the lower continuity residual.

## Limitations

Whole-triangle Bernstein certificates are sufficient upper bounds, not exact extrema or necessary physical feasibility conditions. No continuous-time certificate or improved forecast skill is established.

The earlier energy scaling preserves the exact feasible set and minimizer but changes original-unit objective-gap precision, including the max-one floor in the relative gap. Solved is finite numerical convergence, not an exact optimum.

Floating identity checks on geometry-derived parallel rows are followed by authoritative full original-system certificates; no approximate duplicate selection or physical threshold widening is used.

Zero added divergence preserves raw absolute budget residuals and land leakage. Improvement is largest near the join; the cap-touching mask slightly regresses and remains reported.

Public reproduction recomputes physical and interval-budget arithmetic from exact retained compact inputs and packed coefficients. It does not rerun the optimizer or independently repeat extraction from the original large source archive. Full matrix/task files remain on compute with hashes; the initial independent audit binds their results to public coefficient bytes.

Derived floating diagnostics are not bit-exact across platforms. The portable decoded maximum added volume is 1.310e-7 m³ and rate 2.492e-17 m/s, compared with original compute maxima 1.048e-7 and 2.383e-17. Both complete summaries and per-cell comparisons remain retained.

The successful science source is frozen separately from readability-only formatting of current helpers. No production optimizer dependency, live physical field or UI behavior changes in this study.

## Reproduction

Download manifest.json and all 22 cubic-numerics archives, extract them together into an empty directory, and run python source/reproduce.py . with Python, NumPy and SciPy. The command verifies and exactly reassembles payloads, checks all 1,345 physical times in both numeric forms and repeats the new candidate additive interval-budget certificate.

The retained Windows replay exits successfully. It verifies 958 payload hashes and recomputes 753,648 interval-cells per numeric form. The maximum physical diagnostic difference from the Linux reference is 1.273e-10 across the reported quantities; this is not a velocity-error estimate. Original and portable budget roundoff summaries are separately recorded.

## Record history

- 2026-12-06 · Completed the frozen working-set attempt (rejected), exact tangent-slab numerical repair, fresh full construction, independent physical/budget audit and public replay. Subsequent matched radar gates fail; candidate dye and production promotion remain withheld. Earlier failed studies are retained unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-cubic-numerics-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-cubic-numerics-20261206.json)
