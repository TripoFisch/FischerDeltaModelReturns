# Which parts of the Bay network have the leverage seen in the international field cases?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-bands-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The variance-based length and surveyed shelf apply to very different parts of this network.

## Question

International field geometries do not share a single mixing length. An observed tidal exchange range provides a transferable scale.

## Method

Compute amplitude relative to average volume, flow variance and mean absolute speed for every channel using only the last 25 hours. Use M2 frequency and equal mobile and immobile memory scales in the sense of an exponential residence time 1/omega. Report theoretical dispersion length compared with configured and actual wetted sections. Keep small channels and prescribed boundaries separate. No substitution by site error.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Of 553 channels per date, 452 to 512 reversed with more than one cell. Only 148 to 165 met the stricter surveyed section criteria, including 20 to 25 with simple geometry.

For the reversing set the median effective dispersion length ranged from 55.94 to 81.83 m across starts. In August the configured median was 109.73 m. The frequency-limited shear median was under 0.40 m in the survey subset at each start.

## Physics

The finite lateral response time changes a steady-shear estimate by orders of magnitude. Zero in an unsupported row is never a measured zero.

## Prediction

These are estimates from earlier modeled flows. Imported cross sections alone cannot identify a hydraulic storage area.

## Decision

Keep the support masks, reversal tests and length units explicit when transferring results.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested. September 18 has already been used by earlier experiments. It is disjoint from the main six, with no matched DSM2 comparison supplied here.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-bands-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-bands-20261229.json)
