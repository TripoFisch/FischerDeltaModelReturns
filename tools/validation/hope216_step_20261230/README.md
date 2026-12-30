# Where can a measured head difference matter?

The [Woodland study](../hope216_margin_20261230/README.md) found a
possible level change around East Main Street and the nearby railway.
Its better sampled laser strip gave a median difference of about 45 cm,
even after removing returns near the structures. The evidence for a new
loss coefficient or a blocked channel is insufficient.

With the surveyed shelf kept intact, imposing that difference downstream
on every day changes only **19** of the 78,018 visible pixel observations
in 2023. The deficit against the static map is 1,634. Even granting an
impossible perfect choice among the changed pixels, the trial cannot
close that gap. See the [head test](headloss.md) and [complete
results](bounds.json). The crossing is represented only in columns where
both lines are available. Column location is measured on the EPSG 32610
grid. Water can enter from the original mapped canal. All levee masks
stay fixed. The transformed local threshold is used only to check access.

## What the shelf hides

The [grouping test](shelf.md) isolates 3,224 optical footprints where
all nine ten-metre samples have the same original access threshold within
one millimetre and lie on the same known side. These account for about
73% of the original errors. We ask what would happen if each whole
group could have the best possible label **after seeing the answer**.
In [the results](shelf.json), oracle_inside is this error floor within
the eligible shelf, and oracle_plus_original_outside retains the ordinary
model outside. These bounds describe a limit of grouping. Neither is
a trained prediction.

Separately, we choose a wetting threshold for each group from all
observed stage midpoints in the two training winters plus fixed
sentinels. Each training date counts once per group with visible pixels.
The tie break favours 3.89 m. The 2023 case uses earlier winters only.
We compare the two sides, wetland categories, horizontal distance to the
canal, their combination and a neutral grid of 300 m patches. The
300 m patches often do better than geographical classes. A visible-water
threshold cannot be used as a bed height or a storage volume.

## A promising diagnostic with a failed physical check

The [flow switch test](overflow.md) keeps the unmodified calculation on
broad flows. Below a switch, the alternate method is used only within the
shared shelf. The original outside cells stay fixed. The static comparator
also appears as a whole-window control. Results include both optical
rules, high flows, seasons, the number of days gained or lost and the
effect of dropping the largest gain. The [switch results](switch.json)
retain each date. The passing list is for the error checks on individual
arms only. Physical agreement is a separate condition.

At the previous descriptive cutoff above 100 cubic metres per second
the block method misses 17,135 of 130,247 observations, compared with
24,479 on the unchanged bank routes. Using the lowest observed parallel
discharge or the first broad measured width raises the switching threshold.
At those thresholds high-flow errors rise to 3,322 from 2,254. The
physical test therefore fails. Observing when water first spreads onto
fields requires measurements between small channel flow and major
overflow. No operating setting, water level or mass calculation changes.

## Replay

These three questions reuse only the earlier
[Woodland sources](../hope216_margin_20261230/README.md), with the same
private archives, interpreter and library versions. The source study
includes the measurement provenance, retrieval methods and access limits.
No additional retrieval is needed. First verify the source archive, then
run these exact comparisons from the repository root with network access
disabled and Python assertions enabled.

```sh
D=tools/validation/hope216_step_20261230
python -B "$D/verify216.py" "$STUDY_CACHE" "$EARLIER_ROOT"
```

The [receipt](checks.json) pins plans, code and aggregate outputs.
The verifier checks every file pinned by the earlier study and regenerates
all three comparisons in memory. Raw scene, survey and station files remain
outside the repository.
