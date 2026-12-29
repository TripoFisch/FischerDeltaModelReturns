# How much support does a cross-section improvement really have?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-confidence-20261229.html) · Cross-section flow · 2026-12-29 · completed

The site-grouped uncertainty spans no change against both hydraulic controls.

## Question

A station-rich flume or a controlled river with an artificial structure could determine the pooled score. Can a comparison survive grouping by experimental site?

## Method

Resample complete sites in 4,000 paired draws with NumPy seed 291993 for each physical group and the British rivers. Preserve the both-controls comparison for the 0.16 velocity law. Compare equal-site and visit-weighted errors. Report the direction and median size at each site, plus exclusions and the two weir sites. Do not interpret a small lab sample as coverage of the Bay watershed.

## Measured

Require consistent improvement against both matched controls and paired uncertainty intervals excluding zero before recommending transfer. Each source group remains distinct.

## Results

The velocity-gradient method beat two-zone exchange at three of eight field sites and became over 5 percent worse at five. The 95 percent interval for reduction in log error was −0.0445 to 0.0257. Against divided flow it was −0.0279 to 0.0253.

Merging the two Main sections left seven river groups for resampling. The measured reduction against exchange was −0.0184, with interval −0.0476 to 0.0263. With the local scale on upper stages the eight-site interval was −0.0059 to 0.0052.

## Physics

Repetition within a rating curve does not replace independent rivers. Even grouped intervals cannot account for every common experimental method.

## Prediction

The comparison offers no reliable general gain. A few better cases are insufficient.

## Decision

Reject a general deployment. Preserve the independent group checks for future alternatives.

## Limitations

Retrospective field and laboratory hydraulics from Wark's 1993 public Glasgow thesis. Only source metadata and a few example measurement fragments were inspected before registration. The earlier Wallingford, Myers and Newcastle laboratory trials are development evidence. Their published measurements are reused openly as such. British field rating curves are a separate cross-site transfer test without chronological claims. The author's roughness choices and stage-discharge values can be dependent. No 2025 or protected Bay periods, production edits or new observations of live rivers.

Isolated hydraulic research with measured boundary data. No forecast skill or production change follows.

## Reproduction

Use an isolated workspace and restore the separately archived published thesis and source receipt. Follow the offline instructions, then run python -B verify_lateral.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/lateral-rivers-confidence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/lateral-rivers-confidence-20261229.json)
