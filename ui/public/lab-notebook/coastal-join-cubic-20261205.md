# Cubic coastal transport: physical constraints pass, optimizer reliability remains unresolved

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-cubic-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

A richer conservative transport representation passes all 1,345 sampled physical times and preserves the raw water-budget residual to roundoff. Removing the legacy correction reduces the near-join accounting inconsistency by about 8.32-fold. However, 17 interval optimizer statuses remain unresolved and the single refinement retry still leaves 13 unresolved; the candidate remains unadmitted and undeployed.

## Question

Can a cubic conservative join satisfy the unchanged physical screens across the complete retained window, and is its numerical construction reliable enough for later observational and dye tests?

## Method

Freeze a raw-base cubic Bernstein streamfunction after both P2 candidates fail their independent necessary gradient bound. Retain the same geometry, source fields, actual depth, boundary moments and original-control engineering limits.

Use exact join zeroth and first moments, constant land traces and globally shared edge controls. Bound total velocity and gradient everywhere within each triangle using positive rational Bernstein coefficients; screen the original 1,345 times rather than claiming a continuous-time certificate.

Preserve the original unscaled failures. Freeze one equivalent energy nondimensionalization, stating explicitly that unchanged numeric tolerances do not mean unchanged original-energy optimality precision. Require Solved status and independent physical development checks before the full construction.

After 17 interval AlmostSolved statuses, retain all 337 hourly and 336 interval task outcomes. Test one separately declared tighter linear-refinement hypothesis on all 17 cases with original accepted endpoints; stop when 13 remain unresolved. Do not sweep settings or override status.

Freeze a complete non-admitting physical postmortem using every original endpoint and returned bubble, including all 17 rejected states. Independently reconstruct Cartesian cubic derivatives and separately decode endpoint/bubble high-low components.

Integrate the actual quadratic-in-time transport increment exactly over every cell and hour, independently checking 753,648 cell-intervals per numeric representation against the frozen absolute-budget ledger.

## Measured

Complete solver status counts, unchanged physical gate residuals and whole-triangle sufficient bounds, source/geometry/clock identities, original-unit objective gaps and numerical replay behavior.

All 1,345 physical times in float64 and decoded high-low form, exact interval added volumes, all frozen budget masks, compact input scalar parity and complete offline evidence reproduction.

## Results

The original unscaled development construction has three rejected endpoint AlmostSolved statuses. The separately declared energy scaling passes the original 16 development times and independent audit.

All 337 full hourly endpoints resolve: 254 constrained Solved and 83 already admissible energy solutions. Of 336 interval bubbles, 239 are Solved, 80 already admissible and 17 AlmostSolved. The tighter refinement hypothesis resolves four of those 17 and leaves 13 AlmostSolved; it is rejected under its stop rule.

The complete non-admitting physical postmortem passes all 1,345 times in both numeric forms. Independent Cartesian reconstruction agrees within 2.998e-15 on certified bounds. Maximum speed and gradient ratios are approximately 1.999998 and the tangent-jump ratio is 0.999999113, within the unchanged 2, 2 and 1 limits.

Join flux and first-moment residuals are below 4.26e-10 and 2.77e-10 m³/s. The exact interval certificate has maximum added cell volume 1.048e-7 m³ and area-normalized rate 2.355e-17 m/s across 753,648 cell-intervals per numeric form.

The returned field preserves raw residuals to roundoff. Near-join residual RMS falls from the existing control’s 0.0029344075 to 0.0003525901 m/s, about 8.32-fold lower. Whole-grid RMS improves more modestly, from 0.0005999170 to 0.0005532881. The cap-touching mask is effectively unchanged and slightly worse; all masks remain visible.

For 493 Solved constrained tasks, original-unit QP gap reaches 1.29608 and the original max-one-floored relative measure reaches 0.294858, although the maximum energy gap divided by total energy is only 1.99148e-9. These are separate precision statements; Solved does not mean an exact minimum.

No candidate radar score, native particle implementation or candidate dye run was admitted. No predictive or flushing improvement is claimed. All 8,454,670 compact field scalars across the full time screen exactly match the original full input reader.

## Physics

The returned research field satisfies the retained sampled-time conservative transport screens and removes the legacy correction’s added continuity damage. It preserves rather than solves the nonzero raw absolute continuity residual and raw land leakage. Numerical construction is not robust under the declared Solved-only admission rule.

## Prediction

The candidate never reaches matched observational or native dye admission. The exposed historical window is not an independent as-issued 14-day forecast test; whole-triangle mathematical bounds do not establish current or tracer accuracy.

## Decision

Keep the cubic representation and complete evidence as research. Do not deploy it, admit AlmostSolved by fiat, or claim a radar/dye gain. A robust numerical construction, native polynomial parity and subsequent matched observations and dye tests remain required.

## Limitations

Spatial certificates are sufficient upper bounds, not exact maxima or necessary feasibility conditions. Time is screened at 1,345 points, not continuously certified.

Zero added divergence does not close the absolute water budget or correct source levels, raw residuals or land leakage. The 8.32-fold accounting improvement is specific to the near-join mask.

Energy scaling preserves the exact feasible set and minimizer but changes numerical objective-gap precision. The internal linear-refinement trajectory was not observed; the single tighter-refinement hypothesis did not resolve all cases.

All original and refined numerical failures remain retained. The complete physical postmortem is explicitly non-admitting and uses original returned fields, not outcome-selected successful retries.

Public inputs retain exact hours and required Bay join nodes. Offline reproduction verifies their arithmetic and hashes; independently verifying extraction against the full source archive still requires that archive.

Large conic systems remain on compute with hashes and exact replay logs rather than being duplicated publicly. No live physical fields or production optimizer dependencies changed.

## Reproduction

Download manifest.json and every cubic-evidence archive, extract them together into an empty directory, and run python source/reproduce.py . with Python, NumPy and SciPy. The command verifies all payload hashes, recomputes all physical times and repeats the additive interval-budget certificate. It never admits the candidate or runs the optimizer.

The public offline replay verifies 931 payload hashes and repeats all physical times and interval budgets. Floating roundoff is not bit-exact across platforms: the portable maximum added volume is 1.179e-7 m³ and rate 2.522e-17 m/s; original compute values remain separately retained.

## Record history

- 2026-12-05 · Completed the declared cubic construction, energy scaling and single failed refinement hypothesis. Preserved all failures, then completed a separately declared non-admitting full physical and interval-budget audit. Published exact compact inputs and offline reproduction, including cross-platform roundoff differences. No candidate radar or dye stage or production physics promotion was admitted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-join-cubic-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-join-cubic-20261205.json)
