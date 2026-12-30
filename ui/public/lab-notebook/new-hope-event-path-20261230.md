# Can water enter where the 1986 levee failed below an intact crest?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-path-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The historical failure lies close to the modeled Mokelumne River, yet more than two kilometres from any floodplain bank connection.

## Question

Does the mapped 3DEP block reach the Benson Ferry and Thornton side of the tract? Can a change in connectivity explain the historical flood pattern better than overbank flow alone?

## Method

Use the February 1986 Benson Ferry crest from NOAA as a local upper stage reference, with the station-specific conversion to NAVD88. Compare the nearest represented river reach and neighbouring faces to the full downstream range. Do not impose an upstream crest on all downstream nodes. Test minimum elevation paths from intact banks and the limiting open state on the reported Thornton side. This is a geometric feasibility test, independent of unknown breach dimensions and duration. Do not infer actual flows.

## Measured

Compute cell and face support, terrain threshold and longest disconnected parts. Only model ground cells are in scope. Compare with separate Landsat observations where supported. Test lower and upper bounds with the original published gauge value and the stated datum adjustment. Keep areas that the network omits separate from cells physically inaccessible by a specified path.

## Results

The documented slip lies about 76 m from the separate Mokelumne river line but 1,795 m from the tidal network line. The closest modeled ground centre is 767 m away. The nearest linked bank is 2,187 m away.

At node 257 near Benson Ferry the lowest intact bank is 6.949 m NAVD88, about 1.594 m above the corrected gauge peak. Omitting the required gauge conversion in a stress test did not reverse that comparison.

Starting at the nearest model ground cell with the missing strip already crossed, the minimum-elevation route reaches every modeled cell by 2.964 m. That includes all 2,422 majority-water cells on 21 March and 602 other cells. It does not explain the observed footprint by itself.

## Physics

Overbank flow at the nearest modeled gauge cannot explain the reported east-bank entry. The separate river and the low-area grid lack the intervening connection.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Retain the missing link as a geometry finding and test the unrepresented terrain before considering hydraulic changes.

## Limitations

The open-path bound begins inside the tract. It does not model a levee failure, a duration or a discharge. The Benson Ferry stage was not applied to downstream banks.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Run path.py with the two archived geometry files and observe the 2.1.4 centre convention. The minimum-elevation algorithm also checks a disconnected test graph.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · The initial plan was held in a private notebook mirror during the previous local checkpoint, then imported before evaluating the grid and water labels.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-path-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-path-20261230.json)
