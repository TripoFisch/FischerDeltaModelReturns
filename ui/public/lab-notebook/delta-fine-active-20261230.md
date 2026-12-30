# Which part of a floodplain cell belongs in its storage curve?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-fine-active-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Limiting the terrain to connected low ground helped during the retreat. It lost a little shoreline agreement at the March peak. Using the raw survey moved almost a million cubic metres of storage.

## Question

Does the active portion of terrain below the modeled bank limit improve the shoreline compared with a full field?

## Method

Compare locally low ground, ground joined to the seed, and unshifted surveyed elevations. Keep the water definitions and time split fixed.

## Measured

Evaluate the two water masks, endpoint overlap, storage shifts and coverage of the measured cells.

## Results

On the held-out April 6 image, local low ground missed 97 of 2,755 majority-water labels and connected ground missed 99, compared with 105 on the flat bed. For the stricter water definition the counts were 124, 126 and 223 respectively.

Connected terrain reduced total majority errors from 497 to 473, but wet area intersection divided by union fell from 0.9612 to 0.9588 on March 21. In 202 cells no eligible connected pixels remained, so those cells kept the flat bed.

Using the eight surveyed slices without restoring the mean gave 94 majority errors and 122 strict errors on April 6. It passed both image checks. At complete inundation the changed bed would reduce total storage by 929,674 cubic metres and shift 1,462,848 cubic metres in absolute local differences.

## Physics

The modeled elevation averages only connected land. The survey measures the full footprint including high ground. Treating those elevations as interchangeable alters storage even at a fixed high water level.

## Prediction

The classified area depends on which part of the cell is used. These are spatial and temporal reconstructions, with a known image on either side of April 6.

## Decision

Leave the active solver on its current storage geometry. Test surveyed fractions separately as an observation model that cannot change the flow solution.

## Limitations

The coarser terrain does not exactly reproduce the original land mask. Neither terrain epoch establishes the actual bed during 1986.

## Reproduction

Follow the delta-fine-storage instructions, then pass the same private terrain directory to active.py. Compare active.json with the flat cases in scores.json.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Leave the active solver on its current storage geometry. Test surveyed fractions separately as an observation model that cannot change the flow solution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-fine-active-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-fine-active-20261230.json)
