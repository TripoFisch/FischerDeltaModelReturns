# Does 2.1.6 preserve the nine regional comparisons and the evidence behind earlier studies?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-216-release-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The nine regional comparisons retained their measured values and each of the 3,365 earlier studies kept its supporting files.

## Question

Can a reader still check the same measurements and follow the earlier studies after the patch?

## Method

Compare the two frozen inventories, the candidate notebook and the previous scorecard. Verify the package versions and run regression tests.

## Measured

Counts of regions, studies, citations and distinct attachments. Compare file digests and structured measurement data.

## Results

All 2,940 original studies retained their citations and the underlying files. Four source paths now point to archived copies. Reversing each path change restored the exact original record. The research checkpoint had 3,365 records, 58,681 citations and 20,185 distinct attachments.

All nine measured comparisons matched. The browser, Python and Rust versions agreed. The Rust suite passed 337 tests and the viewer passed 87.

The first Python run found four notebook checks that could not read the empty results list in the running release study. After recording the actual comparison and rebuilding the notebook, the suite passed 2,589 tests. It skipped one optional research feature and excluded one live-service test.

## Physics

A release test cannot choose a hydraulic or transport method.

## Prediction

The historical comparisons retain their own issue times and stations. This check does not score new forecasts.

## Decision

Carry the source forward to installation and live checks. Keep the historical scores and the existing default physics. The test gives no forecast verdict for the new patch.

## Limitations

An unchanged historical comparison cannot measure the effect of new code. The live runner and forecast issues need separate checks.

## Reproduction

Export ui/public/lab-notebook/manifest.json from each revision identified in the plan. Run compatibility.py with --initial and --checkpoint pointing to those files and --website pointing to the companion checkout with site/dist built.

## Record history

- 2026-12-30 · Registered the source and evidence checks before assembling 2.1.6.
- 2026-12-30 · Compared the measured cards, checked every earlier citation and verified the package versions. Recorded the initial notebook formatting failure and the full rerun. The inventory adds this one release study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sturgeon-216-release-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sturgeon-216-release-20261230.json)
