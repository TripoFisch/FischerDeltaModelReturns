# Does the effect of a turn persist into the next bend?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-memory-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Keeping the original wet path removed the choice of survey spacing. It also exposed very sharp turns at several modeled junctions.

## Question

Can a continuous history of turns preserve the real path through a meander while removing arbitrary survey spacing from the calculation?

## Method

Track directional memory and signed angular memory along the mapped wet centerline. Test subdivision and reverse flow. Compute a separate pressure response with the Delft length scale.

## Measured

Wet support, turn history, opposing turns, support-end influence, pressure extremes and numerical invariants.

## Results

Eight of fourteen reached the numerical support screen. They were 462, 463, 470, 474, 477, 513, 515 and 517. Subdividing segments without deleting curves changed the diagnostic by less than 4 × 10⁻¹⁵. Straight, isolated-turn, S-turn, reversal, symmetry, scale and curved-channel controls passed.

Changing the assumed response length from half a width to two widths had less effect on every reach than the earlier changes in survey distance. On 513 the spread divided by the mean fell from 175% to 8.7%. On 517 the new spread remained 50.5%. Choosing the physical response length still matters.

The unobserved residual beyond a segment endpoint accounts for 45% of the bidirectional proxy on 511, 33% on 512, 40% on 465 and 25% on 522. At the start of 522 the indicative first-mode edge difference reaches 4.96 times velocity squared divided by gravity. The linear approximation is suspect for a turn this sharp.

At 1 m surface level 477 retains nearly 96% of its centerline but in 13 pieces. Its mapped median width is only two terrain cells. On 476 the width itself misses the screen and just 72% of the axis remains supported. A mathematically repeatable path can still be misleading.

## Physics

The numerical proxy distinguishes closely spaced opposing turns from two separate dissipative events. It cannot tell whether a sharp angle is real. Channels 511 and 512 report their strongest positive transverse response at exactly the same projected location.

## Prediction

Only geometry was tested. Neither the pressure approximation nor the mismatch energy is validated as a Bay resistance.

## Decision

Check artificial junction links and bend radius on the source axes before testing any distributed resistance. Never count the lateral pressure diagnostic as an additional dissipative term.

## Limitations

The terrain resolves ten metres. Neither mapped turns nor smooth-wave pressure directly measure dissipation.

## Reproduction

Run python -Bu bend_memory.py with the original terrain and map. Coordinates are in EPSG 26910. Positive turns are left turns as the original axis distance increases. Their outer bank is to the right. Inspect the first-mode coefficients separately from the loss proxy.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Reproduced geometry under exact subdivision and identified suspect endpoint turns and unresolved tails.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-bend-memory-20261229.json)
