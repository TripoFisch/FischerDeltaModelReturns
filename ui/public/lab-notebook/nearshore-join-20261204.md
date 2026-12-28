# Repairing the nearshore join without claiming faster Bay flushing

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/nearshore-join-20261204.html) · Bay–ocean geometry and controlled dye replay · 2026-12-04 · completed

Three Bay transfer edges off Pacifica lacked receiving coastal water and relocated dye roughly 0.6–2.1 km. Retaining five existing Bay-source water triangles gives 66/66 direct receiving edges, zero relocation and zero mesh overlap. Seven-day Gate fractions are unchanged in all 64 matched pairs; later changes are small and mixed. Current discontinuity remains unresolved.

## Question

Can we repair the demonstrated nearshore handoff defect using existing source-supported water, then distinguish that numerical improvement from any change in the model's flushing behavior?

## Method

Plan frozen at 2026-12-05 04:11:05 UTC, before repaired outcomes; local date December 4. Baseline 890bac2 already includes the network routing fix. Original full-node Bay caches and the exact original SFBOFS/WCOFS forecast cycles were captured read-only.

Three branches: archived fields, rebuilt old geometry and rebuilt repaired geometry. Four previously declared proxy locations repeat Chipps, the Sacramento cut, objectively selected deep Richmond and Gate-inside releases. Exact user click coordinates are unavailable; the withdrawn eddy example is excluded.

Four November 21 UTC phases, three random seeds, 4,096 equal-unit-mass conservative dissolved parcels, plus four-phase seed-2027 zero-diffusion controls. Existing node mixing and storage remain fixed; new nodes receive coefficients from the unchanged source formula.

Every case stops at December 5 00 UTC: 336/330/324/318 hours by phase, with complete common 72/168-hour panels. No missing endpoint is held or extrapolated.

A documented 04:28:32 UTC amendment, before outcome values were inspected, repeats 64 old-geometry controls using the same rebuilt F32 Bay-donor recipe as the repaired coast. Seventy archived/repaired files remain byte-identical. Original asymmetric controls remain available: 256 runs total, 192 primary cases.

Whole-mesh overlap is measured geometrically. Actual native receivers are tested at every midpoint and ±1/±150 m. Current comparisons use the same 63 geographic points and 337 hours. Model Gate status uses the existing Bay triangle mouth classification sampled every 300 seconds, separately from the farther-offshore mesh handoff.

## Measured

Original-field reconstruction parity, complete hourly mass and terminal fates, supported current-outside Gate fractions, cumulative unique exits/returns, offshore gross transfers and upstream regional fractions.

Receiver containment and relocation, complete mesh overlap, segment discharge residuals, carried-current discontinuity on identical support, source coverage, and phase/seed sensitivity.

Independent checks of 83,712 raw hourly ledgers across all 256 runs, 950,400 primary score/curve scalars and 9,216 aggregate/contrast scalars; four focused native-backed control tests.

## Results

Five existing Bay-source triangles, 1,568,789.576 m² and four source nodes are retained. Bay becomes 12,656 triangles/8,170 nodes; coast 2,243 triangles. The original 65 requested edges had 62 direct receivers; all 66 repaired edges receive directly.

Original coastal midpoint snaps reached 2,080.435 m. Repaired midpoints and points 1 m and 150 m into coast all receive with zero relocation; Bay-side 1 m and 150 m probes also all remain inside Bay. Whole-mesh positive-area overlap is zero before and after.

Historical-donor reconstruction passes the frozen 1e-4 carrier/level tolerance: maximum Bay difference 2.77e-5 and coastal differences below 2e-5. The amended symmetric-donor coast reaches 2.903e-5, also passing. Recovering omitted original WCOFS forecast files resolves the previous December spline-reconstruction discrepancy.

Geometry-only segment-discharge residual changes 0.007020→0.006379 m³/s. On the SAME 63 points, current discontinuity is slightly worse: RMS 0.170498→0.170871 m/s; 95th percentile 0.328866→0.331422; maximum 0.698762→0.716215. Matched total flow does not imply continuous currents.

All 64 matched day-seven Gate current-outside, ever-exited and ever-returned fractions are unchanged. Diffusive phase/seed mean outside fractions remain 0% Chipps, 0% Delta, 26.329% deep Richmond and 46.708% Gate-inside.

At the common calendar endpoint, diffusive Richmond outside fraction changes −0.1404 percentage points on average (range −0.8789 to +1.1963); Gate-inside changes +0.2035 points (−0.5859 to +0.9766). Chipps/Delta and all paired zero-diffusion outcomes remain unchanged. No exterior-model exit occurs.

Precision warning: Richmond zero-diffusion day-seven phases are archived [0,0,0,0] versus rebuilt/repaired [0,0,0,1]. One 18 UTC path flips despite small field differences. Coincident deterministic parcels are not 4,096 independent trajectories; this is not a repair benefit. Diffusive Gate-inside reconstruction sensitivity is also larger than the small repair effect: day-seven mean −0.4842 percentage points relative to archived fields.

All 256 runs close mass exactly with zero lost/unsupported transfer and zero exterior mass at every hour. Four focused native-backed tests pass. Parallel replays consumed approximately 2.91 CPU-hours; the normal worker was restored and GEFS stayed active.

## Physics

Transfer geometry improves: the Bay retains 1.57 km² of its existing source mesh until the coast has a connected receiver. Native midpoint and 1 m/150 m tests require no relocation after repair. This does not establish observed coastal-current accuracy, validated bathymetry, conservative ambient salt/heat exchange or density feedback.

## Prediction

No environmental forecast-skill improvement is established. These are reused historical fields and development release locations. Seven-day supported current-outside, ever-exited and ever-returned fractions are unchanged in every matched pair. Small later effects are mixed, while tiny field reconstruction differences can alter long trajectories.

## Decision

Retain the geometry repair and reject incomplete receiver meshes. Do not advertise faster or more accurate offshore flushing. Prioritize the surviving carrier discontinuity and observation-matched transport tests; represent trajectory uncertainty instead of treating one deterministic dye path as precise.

## Limitations

Reused historical fields and previously examined proxy locations are neither independent field holdouts nor as-issued forecasts. This is not a general 14-day accuracy result or exact user-browser replay.

Dissolved carriers are Bay depth means and coast upper-100 m means, full depth where shallower. Earlier 2 m radar scores use a different operator and do not validate this carrier.

Supported current-outside is distinct from ever-exit/return and censored exterior loss. Offshore gross transfers can exceed released mass after repeated crossing; they are not unique export fractions or permanent-export probabilities.

Final ages differ between phases, though every paired comparison has identical support. Three seeds measure numerical variation, not calibrated confidence or statistical significance.

The controlled branches use F32 fields and retain existing node diffusivity to isolate geometry. Normal production publication uses its usual field packing and recomputes diffusivity over the full horizon. Encoding effects exceed the small tail changes, so this experiment does not promise identical live dye-path fractions after deployment.

Scalar station correction, layers, floating or settling pollutants and density feedback were not reconstructed in this conservative-dye experiment. Coarse source-supported mesh water is not a new shoreline or bathymetric survey.

## Reproduction

Canonical compute root: /srv/fdmr-compute/research/nearshore-join-20261204g. Plan SHA-256 ece296220a1c1d0e24f7befb38b21fa5de330d4c7ecf4abb889fcf0593208224. Fixed-routing engine SHA-256 29e32c850454c88887987848764e07db661741832764d8fd718675c397a1524c.

Two valid public archives partition every member of the original full scoring bundle: 192 primary trajectories plus source/geometry/receipts, and 64 superseded diagnostic trajectories. The archive manifest retains their hashes, every member hash and the original complete-archive hash.

Run capture, unchanged reconstruction, branch building, fixed replay preparation/execution, the documented symmetric-donor amendment, then scoring and geometry/native audits. Executed versions and hashes are retained. Serialization, name-shadowing and missing-library failures are preserved without loosening physical gates.

## Record history

- 2026-12-04 · Plan frozen before repaired outcomes. Completed numerical repair assessment extends the prior interface/Chipps/Richmond study. Local date December 4; execution timestamps are December 5 UTC. Failed and superseded controls are retained.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/nearshore-join-20261204.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/nearshore-join-20261204.json)
