# Could actual mapped canals connect the New Hope ponds?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-partition-lines-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Mapped ditch access made the April drawdown possible in the storage test. The mapped lines did not improve shoreline accuracy.

## Question

Do modern USGS canal and ditch lines relieve the storage contradiction left by the single low point?

## Method

The preceding display-line check had zero interior line support. Query public USGS NHD flowlines over the existing 3DEP box. Identify canal or ditch type 336 explicitly. As a separate generous sensitivity include mapped streams and artificial paths too. A line only identifies an ideal opportunity for drainage where it touches an interior terrain pixel. Preserve all surveyed ground, the previous principal low point, the same image filters, both spatial halves and the 21 March and 22 April volumes. No field, forecast or reserved data access.

Compare the actual placement with four negative controls shifted by roughly 200 metres north, south, east and west on the same terrain. Do not wrap clipped boundaries. A difference using invented offsets cannot justify a model parameter.

## Measured

Count source features and interior intersections. Withhold missing line cases. Require physically feasible April targets, lower minimum stranded volume than the single low point, fewer 6 April majority errors than the common surface in both directions, no pooled 22 April or stricter-label regression, stable improvement with diagonal contact and a better primary result than the median of the shifted controls. Test late May against minimum retained footprints. Use the unchanged balance tolerance and verified source receipts. Do not infer historical ditch service or drainage rates.

## Results

The first response stopped at 1,000 features. Four complete requests then matched all 1,933 source identifiers across the terrain window. Of these, 1,589 were canal or ditch segments. Their lines crossed 18,514 interior terrain samples in 1,414 of 3,024 ground cells.

Treating every ditch contact as an ideal drainage point lowered the minimum possible remaining water from 7.03 to about 0.096 million cubic metres in each half. Both 22 April volumes became reachable. Water balance errors stayed below 0.00000001 cubic metres.

On 6 April, the measured locations gave 110 mismatches against 103 with a common surface. The shifted alternatives gave 115, 105, 119 and 104. Their median was 110. On 22 April, ditch access missed 180 against 150. Adding streams and artificial paths gave 110 and 179.

With diagonal paths the ditch comparison missed 109 cells on 6 April. The stricter image sensitivity with face adjacency missed 193 against 180. None of the 32 minimum wet marks coincided with the 11 observed on 24 May.

## Physics

Access to a dense network of receivers changes the amount of water trapped behind divides. The same improvement in reachable volume can occur with misplaced receivers.

## Prediction

Historical reconstruction only. The 6 April comparison uses a later image. No forecast score or operating result.

## Decision

Keep the USGS geometry as evidence for investigating real drainage connections. Reject automatic drainage at all canal pixels. Leave operating settings unchanged.

## Limitations

Current canal and ditch lines can represent supply or drainage. No inlet, outlet, channel depth, pump history or 1986 network alignment is established. Shifts change line density at the clipped boundary.

Only the previously opened event was used. The comparison covers the published 2.1.4 ground cells. It does not establish historical discharge or a whole-district water budget.

## Reproduction

Obtain the public line cache with source.py. Verify all source IDs and pages, then run lines.py offline. Inspect the four displaced controls and both coverage definitions.

The replay guide documents the shared controls, sources and limitations. The first two experiments have a separate offline verification receipt.

## Record history

- 2026-12-30 · Registered after the first experiment found zero interior display waterway pixels. No NHD line query had been evaluated in this follow-up.
- 2026-12-30 · Initial query stopped at a service transfer limit. No spatial results were examined. Added an exact object ID completeness check and smaller requests over the same classes and region.
- 2026-12-30 · Completed and checked the historical comparisons on the research guest. No settings promoted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-partition-lines-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-partition-lines-20261230.json)
