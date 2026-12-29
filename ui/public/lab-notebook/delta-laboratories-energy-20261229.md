# Can a gravity-current front condition beat resolving every layer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-energy-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Simple gravity-speed estimates beat the ordinary layered solver on both tanks, but they miss which stratified release travels faster.

## Question

Long-wave approximations can lose the energy transfer between the head and the return flow. What does an inviscid equal-depth release predict?

## Method

Test a 0.5 full-depth Froude front at the gravity speed set by vertically averaged source density. Compare that classical inviscid reference with an independent layer-aware pressure integral and first-mode estimate. Include all visibly matched stratification combinations and the Rome uniform cases. Quantify spread after source, detector and grid uncertainty. Compare within-group slopes rather than rely on mean error. Require an independently valid momentum and volume budget before a dynamic recommendation.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

Half the bulk gravity speed gives mean absolute errors of 0.01205 m/s in Rome and 0.01042 in Taiwan. A fixed factor of 0.46 gives 0.00367 and 0.00744.

In Taiwan the 0.46 rule lands inside 5 of 50 reported ranges. Rank correlation is only 0.22. Pressure-integral and lower-layer weights give errors of 0.01201 and 0.01853 m/s, with ranks of −0.49 and 0.55.

## Physics

An average gravity scale gives a useful magnitude. Layer placement carries information that the single scale loses.

## Prediction

A correct tip speed alone cannot establish a volume exchange or momentum budget. The alternative weights are not a full vertical mode solution.

## Decision

Use both simple speed rules as benchmarks for a conservative vertical solver. Do not impose a fitted front speed in channels.

## Limitations

The fixed 0.46 reference is empirical. A pressure moment and its complementary weighting substitute for the proposed mode calculation. No internal wave eigenmode is inferred from an initially discontinuous source.

Forensics on the Rome errors. Laboratory cases have been seen. Use them as development controls. Require another experiment with fixed detection rules before making a modeling recommendation. No public solver changes or protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-energy-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-energy-20261229.json)
