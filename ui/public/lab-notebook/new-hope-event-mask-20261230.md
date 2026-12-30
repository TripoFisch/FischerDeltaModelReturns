# Is the apparent recession sensitive to the water classifier?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-mask-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Two water classifiers agreed closely on the main flooded area. The extra cloud filter left too little coverage for the second interpolation test.

## Question

Do independent QA_PIXEL and LEDAPS water labels from the same instrument agree on the amount and location of water?

## Method

Use the separate SR_CLOUD_QA bit 5 water flag for 21 March, 6 April, 22 April and 24 May 1986. Keep the same cells, thresholds, sensor and dates. Exclude fill, shadow, snow, adjacent cloud and cloud in either mask. Report visibility before scoring. Keep QA_PIXEL and alternate counts on matched pixel support. Retain any disagreement. These are two algorithms on the same sensor.

## Measured

Repeat the volume interpolation on matched labels where support allows. Test middle-date performance relative to no change and a linear water level. Compare complete-cell rates with the earlier sensitivity tests. Report water label overlap and cell support. Zero water in either product is a valid outcome.

## Results

On 21 March all 3,024 cells were supported. The primary and LEDAPS methods flagged 2,422 and 2,399 wet cells with 2,395 in common. On 22 April they flagged 613 and 588 with 581 in common.

On 6 April only 2,643 cells passed both filters, about 87.4 percent. This fell short of the 90 percent rule. No separate three-date performance result or rate was calculated.

On 24 May, 2,868 cells passed both filters and four were marked wet by both methods.

## Physics

Additional cloud and shadow flags remove some apparently clear pixels. The shared broad decline survives the classification change.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Withhold the second three-date test. Preserve both classification counts and the coverage failure.

## Limitations

Both classifications use the same underlying Landsat sensor. Their agreement does not provide a second independent depth observation.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Run fetch.py with the mask argument then mask.py. The empty comparison object records the coverage failure.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-mask-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-mask-20261230.json)
