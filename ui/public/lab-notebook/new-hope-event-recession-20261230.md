# Does a falling water surface explain where New Hope dried first?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-recession-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Terrain and a falling water level explain most of the broad retreat. The remaining small pools in May do not follow a single level.

## Question

Could a level reservoir on the real terrain explain the retreat independently of assumed pump operations? Does drainage over intact river banks have enough head to explain that retreat?

## Method

Retain the initial 90 percent scene threshold. Use all eligible post-breach scenes. Split the grid into alternating approximately one-kilometre squares by row and column. Use only the first half of tiles to infer a common water elevation by matching the count of water marks to the ordered present-day bed. Test the other tiles. Compare to a spatially uniform majority decision, all dry and all wet controls. Repeat with the halves exchanged and stricter 90 percent pixel-water labels.

## Measured

Report independent spatial errors, wet intersection over union, missing support, level ranges, number wet and bed area. Check that the inferred common level is below the lowest modeled intact bank when retreat occurs. Convert each diagnostic level to hypothetical stored volume by whole-cell integration. Compare adjacent scene inventories as equivalent net storage change only.

## Results

After fitting a level to one set of alternating tiles, the other tiles had 142 wrong water decisions on 21 March across both directions. The uniform majority control had 602. On 22 April the figures were 204 and 613. Both directions improved on 14 March and 6 April too.

A single level failed on the sparse tail. On 8 May the terrain version missed 27 classifications against 14 for the uniform control. On 24 May it missed 24 against 11.

The full-footprint equivalent level fell from 1.723 to 0.180 m between 21 March and 22 April. Equivalent storage dropped from 27.408 to 2.822 million cubic metres. Both levels were below the lowest modern intact crest of 4.155 m.

## Physics

An intact crest cannot drain that standing water by gravity at those levels. Multiple lower pathways or losses remain possible.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Test a volume-based recession for broad flooding. Withhold any prescription for small residual pools, pump flow or breach outflow.

## Limitations

The spatial holdout uses the same image date on both halves. Equivalent water levels are estimates from area and modern terrain. No contemporaneous interior depth was measured.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Run recession.py using the stored cell classifications. Compare both tile assignments and both water thresholds.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-recession-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-recession-20261230.json)
