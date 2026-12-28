# Can faster particle drawing preserve the display?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/viewer-playback-20261226.html) · Whole-system quality assessment · 2026-12-26 · completed

Colour work for 30,000 particles fell from 11.81 to 5.42 ms. The duplicate transfer of a shared buffer was eliminated and trace cancellation checked.

## Question

Can the renderer avoid duplicate transfers and reduce frame time while preserving colours, trace cancellation and time playback?

## Method

Use the release review benchmark with repeated rendering, structured-clone tests and production builds in Chrome and Edge over all nine regions.

## Measured

See the measured quantities, checks and units in the result and attached evidence.

## Results

Colour work for 30,000 particles fell from 11.81 to 5.42 ms. The duplicate transfer of a shared buffer was eliminated and trace cancellation checked.

## Physics

This check isolates the stated mechanism or implementation. Other processes are held outside its scope.

## Prediction

No independent forecast skill is inferred.

## Decision

Keep the colour calculation, transfer deduplication and restored trace entry point.

## Limitations

These are local benchmark costs. They cannot be generalized to every graphics device or to solver speed.

## Reproduction

Use the linked report and checks for the specified revision. The retained source is an audit trail. Exact input files and the original browser session may be unavailable.

## Record history

- 2026-12-27 · Retrospective write-up on 27 December 2026 from preserved reports and evidence. The study date identifies the original review. This page was added later and is not evidence of advance registration.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/viewer-playback-20261226.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/viewer-playback-20261226.json)
