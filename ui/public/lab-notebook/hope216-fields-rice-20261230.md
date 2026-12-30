# How much of the low-water error lies in mapped crop fields?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-rice-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Many missed water samples lie in historically planted rice fields. Treating all these fields as wet made the result worse.

## Question

Are recurring misses concentrated in known rice fields outside the main flood channel, or do they also occur in other crops and unclassified ground?

## Method

Use the existing 26 open dates. Compare the 2020 to 2023 vintages, first with strictly earlier crop years and separately using same-year land use and future mapping as diagnostic bounds. Identify stable rice-capable fields as those mapped rice on at least two separate years before the target. For dates without any pre-year observations report unsupported and keep them separate. Do not use the 2023 crop map to reconstruct a 2023 prediction.

Restrict to the original connected reach. Keep the main 100 m canal corridor separate. Measure near-infrared, shortwave and strict optical support by mapped class and matched ordinary stage. Reconstruct errors at the original nominee, preserving unknown and ambiguous pixels. Compare classified fields with high water, low water, and lower stages without recent overtopping. Exclude the selected 370 m area and repeat outside its two adjacent fields. Keep individual dates and compare equal-day support against pooled samples.

## Measured

Measure wet prevalence, false wet, missed wet and the fraction of misses explained by the earlier rice mask. Compare any rice in earlier years with repeated rice. Estimate the full cost of assigning every rice field wet and every unclassified field dry without adjusting the underlying model.

## Results

On seven earlier low-flow dates with older maps, 184,604 clear field observations included 10,088 missed wet samples. Of those, 6,792 lie in fields mapped as rice at least once before the image and 5,323 in fields with two or more prior rice years.

Marking any earlier rice field wet raised the mistake count from 10,119 to 41,641. Requiring repeated rice still raised it to 15,416. Outside the selected pair, 2,495 of 5,791 misses lie in earlier rice.

## Physics

Repeated rice use suggests field preparation capable of holding water. No map indicates the date a particular field was filled or drained.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Test land use as a conditional storage screen only. Reject permanent water assignment by crop category.

## Limitations

The maps were revised later, even where they describe earlier crop years. Rice capability does not establish that a particular field was flooded, harvested or operated for wildlife. Observations may share agricultural or remote sensing errors.

Annual maps can share source imagery. The opportunity counts reuse the same locations and are not statistically independent surveys.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_fields_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE FIELDS_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:44:56.675590+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T18:04:11.916657+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-fields-rice-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-fields-rice-20261230.json)
