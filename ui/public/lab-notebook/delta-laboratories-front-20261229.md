# Can a density interface launch from rest without changing the equivalent liquid?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-front-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

An initially thin layer of local water changes how quickly salt leaves the lock.

## Question

At a vanished layer, a moving interface can have zero velocity even when a pressure head remains. Is the dry-sided start a numerical obstruction?

## Method

Compare physically identical homogeneous water in two liquid layers in each column with the material split assigned to the lower layer on the left and upper on the right. Repeat with thin buffers of 0.1%, 1% and 10% of the full depth, filling both with local water. At fixed scale and mesh, inspect wet length and loss of variance before attributing a gain to geometry. Audit sensitivity to detection height and moving initialization.

## Measured

Independent physics check on a controlled laboratory experiment. Keep the reported geometry, forcing, detection conventions and measured support. Require stable mass and nonnegative state where the solver evolves water. Compare the initial settings before all adaptations. Preserve negative evidence. Do not transfer laboratory coefficients to the estuary or count laboratory observations as Bay field wins. No empirical fit on an evaluated case.

## Results

At native size and 6.25 mm spacing the speed error increases from −34.1% with pure layers to −36.2%, −41.4% and −70.3% with buffers of 0.1%, 1% and 10%.

For the three nonzero buffers the mean fraction outside the lock falls from 78.3% to 76.5% to 59.1%. The corresponding loss of concentration variance increases from about 0.6% to 4.6% to 15.3%.

## Physics

The original water on either side is homogeneous. Changing the layer labels changes the simulated exchange even when the fluid is the same.

## Prediction

A layer choice that improves these four slumping fronts could still degrade a stratified source.

## Decision

Test a genuinely stratified source and an independent exchange integral before transferring any change.

## Limitations

The last exchange fraction is measured at each run’s published end of slumping. This is a model diagnostic, not observed gate flux.

Forensics on the Rome errors. Laboratory cases have been seen. Use them as development controls. Require another experiment with fixed detection rules before making a modeling recommendation. No public solver changes or protected observations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-laboratories-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-laboratories-front-20261229.json)
