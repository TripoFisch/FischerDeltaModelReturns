# Can a simpler vertical carrier produce a better velocity forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-truncate-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Smoothing the earlier profiles changed average error by less than 0.002 cm/s. The simpler profiles raised the false alarm count.

## Question

Does smoothing measured structure before fitting tides remove noise or lose real shear?

## Method

Compute one, two or four vertical cosine modes only on valid profiles available before launch. Fit the two-layer turning method to the resulting lower and upper averages. Verify against the original unfiltered target velocities. Keep the original fit as an additional comparator, and test an alternative that changes only the shear difference and preserves the original turning model mean.

## Measured

Reproduce prior along-channel joint velocity scores and counts. Use common finite profiles. Require lower mean two-layer axial RMS and vector RMS than the joint fit overall, per site, in the first five days and on day 14. Require no individual 14-day axial regression over 5%, lower error than holding everywhere the last scheduled observation exists, no loss of signed hits or increase in false calls at 2 cm/s, and no worse flood or ebb timing with unmatched turns charged 90 minutes. Record sensitivity at 1 and 4 cm/s, daily and per launch. Keep skill separate from heading and sensor placement. Also require lower RMS than the unfiltered turning estimate at each site. A smoother fitted input must be judged against the unfiltered measured target.

## Results

The original spin forecast gave 9.5381 cm/s RMS error, with 345 correct and 430 false calls at 2 cm/s. Either one or two vertical patterns gave 9.5362 cm/s with 358 correct and 448 false calls.

At TOL error increased from 7.6594 to 7.6625 cm/s. Retaining the original predicted mean and substituting only the new shear left the result essentially unchanged.

Four patterns gave 9.5388 cm/s with 343 correct and 425 false calls. Every alternative fell short on at least one requirement.

## Physics

Smoothing changes the contrast between the layers much more than it changes their mean. It can displace a sign crossing even when average speed barely changes.

## Prediction

The small overall gain with the simplest profiles did not extend to every site. The best measured representation also failed to improve prediction.

## Decision

Reject prefiltering as a routine step. Keep the observed bins and verify future tests on the same unfiltered targets.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-truncate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-truncate-20261229.json)
