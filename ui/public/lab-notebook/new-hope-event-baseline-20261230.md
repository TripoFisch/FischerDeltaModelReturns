# Can earlier autumn imagery provide a complete dry reference?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-baseline-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

An earlier control identifies 2,177 cells that were land before the storm, water after it and land again by late May.

## Question

Can the same 1986 ground cells be verified as land before, water after, and land at the end using a complete earlier scene?

## Method

The pre-storm section of the initial Landsat test had no scene with 90 percent usable ground. Keep that failure. Extend only the early endpoint back to 1 September 1985. Keep the exact grid, sensor, query, class masks and visibility gates. Select the last qualifying autumn scene independently of water content. Keep the first qualified March and final May dates from the prior test. Report separately what is visible in the limited 1 February view.

## Measured

Count strictly dry to majority water to dry transitions on matched supported cells. Repeat with 90 percent water labels and with fully supported dates. Report incomplete triads and the actual times.

## Results

Of six earlier Landsat views, 6 November 1985 was the last meeting the coverage requirement. It had 2,755 usable cells.

Across 6 November, 14 March and 24 May, 2,659 cells had mutually supported and untied labels. Of these, 2,177 followed the dry, wet, dry sequence. Requiring at least 90 percent water on the middle date retained 2,021.

As a separate partial check, 1 February, 14 March and 24 May gave 1,982 such transitions among 2,463 supported cells. The 1 February image still failed the tract-wide gate.

## Physics

The same cells lost their water signal again. That supports a temporary flooded footprint and rules out a permanent-water interpretation for those cells.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Retain the November control as a seasonal check, with the failed February tract-wide test still visible.

## Limitations

The autumn scene preceded the failure by more than three months. Crop rotation, winter rainfall, sensor classification and ordinary agricultural drainage can also alter water marks.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Fetch the autumn catalog separately. Run baseline.py with the autumn argument after generating imagery.json.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-baseline-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-baseline-20261230.json)
