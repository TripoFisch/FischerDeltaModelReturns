# Coastal water budget: the current correction damages local continuity

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coastal-interval-water-budget-20261205.html) · Bay and coastal interfaces · 2026-12-05 · completed

Exact hourly budgets show that the current coastal correction raises the local continuity-residual RMS near the join 8.32 times over the remapped source. Matching a signed interface total can conceal local errors. This diagnostic identifies what a replacement must improve; it does not infer real ocean-volume loss.

## Question

Does the coastal carrier conserve its represented water over complete hourly intervals, and what does the existing current correction change?

## Method

Freeze all 336 hourly intervals and 2,243 serialized coastal triangles from the existing November 21–December 5 reconstruction. Compare raw remapped WCOFS with the current corrected carrier, keeping geometry and water levels identical.

Integrate each edge H*u product exactly in space with two-point Gauss quadrature and in time with Simpson endpoints/midpoint. Add the exact triangle storage change. No finite-difference tendency approximation or outcome-selected mask is used.

Report topology-selected join cells, uncapped shelf cells, cap-touching cells and the entire carrier. Join and uncapped masks overlap. Keep signed boundary sums, absolute hourly edge throughput and cell residuals distinct.

Check the Cartesian product-rule divergence independently of the edge quadrature and verify interior-edge cancellation. Keep every triangle-hour residual and both failed permission launches.

## Measured

Area-weighted RMS and mean absolute interval continuity residuals; complete signed and absolute boundary budgets.

Every triangle-hour storage change and outward flux, plus mathematical identity errors and exact input/geometry hashes.

## Results

Across 43 join cells, residual RMS rises from 0.000352590 to 0.002934408 m/s (8.32 times). Across 418 uncapped cells it rises from 0.000237440 to 0.000613786 m/s (2.59 times). These numbers describe the represented field, not measured water loss or literal water-level drift.

Across 1,825 cap-touching cells, the two residuals are almost identical (0.000597084 and 0.000597080 m/s). Whole-carrier RMS rises 8.43%, from 0.000553288 to 0.000599917 m/s. The nearshore change is therefore concentrated where the correction acts.

Signed cumulative seam mismatch decreases from 4.605e9 to 6.570e7 m³, but the sum of absolute hourly edge mismatches remains 3.978e11 m³. Signed cancellation is not local conservation. Land-boundary absolute edge throughput is approximately 1.08e11 m³ in either branch; reflecting particles at the shore does not close that field budget.

Cartesian and edge calculations agree within 6.58e-7 m³ per triangle-hour; global interior cancellation within 4.30e-6 m³ per hour. All 672 branch-hour ledgers and 1,507,296 branch-triangle-hour records are retained.

A separate full-cohort auditor, using local Cartesian fits and analytic time coefficients without importing the producer, agrees within 2.35e-17 m/s for every cell-interval residual and reproduces the complete boundary ledgers and fixed masks.

## Physics

The audit isolates a correction-induced nearshore continuity problem. A divergence-free increment cannot repair existing cell residuals. The offshore 100m cap omits vertical exchange, so the whole-domain ledger is not a complete ocean water budget; that cap does not explain the shallower join-cell regression.

## Prediction

No observed current or spill improvement is claimed by this diagnostic. It uses a known retrospective reconstruction, not an independent event or as-issued forecast.

## Decision

Test replacing the legacy coastal correction rather than stacking another correction on top. Keep exact budgets separate from matched radar and dye scores; do not invent a compensating source or treat zero added divergence as full continuity.

## Limitations

The carrier is remapped and coarsened; the uncapped calculation tests that representation, not the source model on its native grid.

Deeper vertical transport, atmospheric/lateral sources and full ocean state are not reconstructed. The audit must not be read as an observed ocean-volume deficit.

The raw remapped branch is also imperfect and does not match the Bay interface. Its smaller residual alone does not make it a deployable replacement.

Absolute boundary-transfer statistics take absolute values after integrating each edge over an hour. They are not continuous gross fluxes and may conceal reversals within an hour.

The old current correction and public particle dynamics are unchanged by this diagnostic.

## Reproduction

Use the frozen plan, source archive and README. New solves require the identified full source-series archive on compute; the compact public evidence is not that archive.

Every NPZ chunk contains 48 consecutive intervals, with columns matching geometry.json. Multiply residual_m_s by triangle area and 3600 to compare with storage_m³ plus outward_flux_m³.

The original manifest verifies executed results; the later public manifest adds source, permission-failure logs and download verification. No original outcome is overwritten.

Run plot.py with Matplotlib against evidence/results.json to reproduce the figure.

## Record history

- 2026-12-05 · Completed the frozen exact interval diagnostic and retained both pre-calculation operational permission failures. Production unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coastal-interval-water-budget-20261205.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coastal-interval-water-budget-20261205.json)
