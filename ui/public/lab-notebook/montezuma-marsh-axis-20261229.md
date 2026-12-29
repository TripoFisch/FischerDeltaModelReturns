# How much of the Montezuma entrance is really a narrow channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-marsh-axis-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The apparently missing kilometre at the east entrance is open river on the map. The surveyed narrow part measures 1.72 km, close to the model's 1.74 km.

## Question

Could a broad river crossing masquerade as a missing kilometre of slough in the mapped geometry?

## Method

Inspect the 2022 aerial photograph and independently intersect bed elevations along seven East-to-West marsh reaches. Compare each supported section with the historical cross-section table at three water levels.

## Measured

Measure width, area, storage width, inertia and Manning resistance geometry. Require enough supported length and stable signs under trimming and exclusion of the narrowest cut.

## Results

The first four narrow cuts began near 38.0710° N, 121.8651° W, about 1.05 km into the drawn route. This agrees with the bank turning into the slough in the aerial image. The full drawn route measures 2.77 km.

At +1 m the transects covered 87–98% of the seven modeled reach lengths. Their mean wetted areas were within 3% of the table along channels 511, 512 and 513, allowing for rounding. Inertia was also close. Adding a kilometre of narrow water would misrepresent the entrance.

Farther west, mean surface width was 17% smaller than the model in 516 and 6% smaller in 517. The corresponding geometric resistance estimates were about 12% and 7% lower despite comparable cross-sectional area. Bank storage and momentum need separate checks.

The two historical packages had identical named cross-section fields. The initial bytewise check included memory padding and failed. Hashing each named numerical field removed that artifact.

## Physics

The direct route past the eastern gates looks close in surveyed mean area and length. Uniformly slowing the tide there is poorly supported. Missing off-channel storage or bends on the longer western path are independent hypotheses.

## Prediction

This topographic evidence does not establish tidal or salt forecast improvement.

## Decision

Leave entrance length and observation coordinates in place. Test connected western storage and the effect of channel bends separately.

## Limitations

The bed grid can smooth small channels or omit modern changes. Aerial water color cannot measure depth or roughness. This check entails no live model change.

## Reproduction

Run marsh_axis.py tables, marsh_axis.py cut, then marsh_axis.py summarize. The two archived packages share identical numerical section fields.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Finished the independent seven-reach survey. Excluded disconnected cuts and checked three stage levels.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-marsh-axis-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-marsh-axis-20261229.json)
