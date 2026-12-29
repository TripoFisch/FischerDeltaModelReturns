# How much vertical structure is visible to the Bay instruments?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/modal-return-layers-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Four vertical patterns preserved over 98.9% of the sampled variation at each instrument. They recovered 1,184 of 1,199 opposing currents from the readings themselves.

## Question

Before using a low-order carrier, how much measured motion would be lost when the profile is simplified?

## Method

On valid target profiles only, diagnose the exact vertical average plus zero, one, two and four orthogonal cosine modes of the measured axial and transverse velocities. Compare each reconstructed half-depth speed with the full measured pair and retain pointwise energy fractions, opposing signs, wrong calls and synthetic closure. Use this as a best-case representation test with no prediction claim.

## Measured

Require preservation of the mean velocity to 1e−12 m/s and no gain in vertical anomaly energy above 1e−12 m²/s². For an adequate low-order representation require at least 90% anomaly energy, 95% of signed opposing detections and no more than 5 false calls per 100 measured events at each site, at 2 cm/s. Preserve all failures.

## Results

At CM24, CM31 and TOL the four patterns retained 98.914%, 99.258% and 99.080% of the depth-varying energy. They recovered 674 of 679, 438 of 446 and 72 of 74 signed events, with four, two and zero false calls. The maximum mean discrepancy was about 1.11 × 10⁻¹⁵ m/s.

One pattern kept 86.46%, 90.55% and 86.56% of the variation at those instruments. Keeping two raised all three above 95.4%.

Both simpler versions found 1,186 measured events but introduced 53 false calls, including ten at TOL where only 74 events occurred. This misses the per-site limit.

## Physics

Even cosine patterns average to the same value over each half of the profile. They can explain more of the vertical structure without improving the contrast used to call a reversal.

## Prediction

The four-pattern representation met the reconstruction requirements with knowledge of the full profile. That says how much can be retained when the measurements are already available.

## Decision

Keep four patterns for tests of compressed profiles. Check the forecast separately against the original readings.

## Limitations

Development replay only. Restrict USGS archive DOI 10.5066/P14QSDXY to the 27 already scored station starts in fortnight.py, including its masks, omitted windows and 2021–22 time limits. No new USGS test or 2023 profiles. Three sites have 15-minute profiles, two sampled half-depth means and an inland-positive axis. Keep the USGS cross-channel sign as archived. All estimates launched on the original dates use only the 28 preceding days and astronomical clocks. We lack original arrival times, datum revisions and a matched DSM2 forecast of layered speed. Point velocity cannot establish channel discharge or salt flux. No production change.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/modal-return-layers-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/modal-return-layers-20261229.json)
