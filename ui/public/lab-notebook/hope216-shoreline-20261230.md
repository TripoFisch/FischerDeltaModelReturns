# Does the missing wet margin reappear on later photographs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-shoreline-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Four-face access reduced April errors in the model margin. Virtually all the improvement lay along the first 30 m of the edge.

## Question

Can the current surveyed water boundary be extended into the actual district without permanently wetting land?

## Method

Keep the registered county RD 348 polygon and paired autumn dry views. Restrict the evaluation to survey-supported modeled gaps. Estimate the stage only from the 3,024 original cells in each scene, using the earlier majority rule. Verify the omitted area on 14 March, 6 April, 22 April, 8 May and 24 May 1986. Use 21 March solely as development. Repeat the result with 8-neighbour contact. Report inadequate support rather than inferring dry land.

Compare no extension with low ground reachable on the 3DEP survey from flooded cells in the model. Test ending water exactly at the first ridge or allowing only a single one-pixel interruption in the connection path. Use unrestricted equal level as an upper limit and an eroded source block as a stricter control. Another alternative uses one metre surveyed terrain with a footprint vote over supported land. Never extend a pool through permanent channels. Report unsupported areas and do not connect outside the district.

Compare with a persistence outline that carries the most recent broad view in the omitted region, only where that view is clear. Evaluate extent, missed water, false water and water intersection over union. Repeat outside a one-Landsat-pixel strip along the modeled edge to distinguish footprint ambiguity from missing land.

## Measured

Require a reduction against zero extension and unrestricted pond on both April dates with no worse May dry labels. Require at least half the omitted area measured per date. A new physical route needs mapped evidence beyond a numerical improvement. Test equivalent extra storage explicitly at observed stage, do not alter water in the running model.

## Results

There were 7,933 omitted pixel centres on supported ground, including 7,698 clear and dry on both earlier views. Only 4,054 were also clear on 14 March and 5,994 on 6 April. The other four dates had 7,698.

Across 14 March, 21 March, 6 April, 22 April, 8 May and 24 May, leaving the gap dry gave 255, 198, 124, 44, 10 and 1 wrong pixels. Connected four-face terrain gave 211, 136, 88, 24, 10 and 1. Unrestricted wetting produced 235, 186, 94, 28, 10 and 1.

Adding diagonal routes or bridging a single low barrier did not improve either April result. Eroding the source edge gained one pixel on each March view and tied in April. In the one-metre coverage subset the detailed route gave 77 and 22 April errors against 70 and 22 for the coarser connected route.

Away from the one-pixel edge, the March 21 test worsened from 87 to 89. The two April tests tied at 69 and 11. The far strip lacked sufficient clear support on 14 March. On the common overlap with the preceding image, holding that view tied at 88 on 6 April and lost 85 to 21 on 22 April.

The initial synthetic mask was integer rather than boolean and failed the connectivity test. Explicit mask checks and corrected date indexing preceded the final replay. The independent earlier event checks remained unchanged.

## Physics

An existing pond can plausibly reach some adjacent low fields. At the same stage that extension would consume about 139,414 m³ on 21 March. Optical and model-edge uncertainty remain plausible explanations.

## Prediction

Only original core pixels established equivalent water level. The omitted pixels are a spatial check using the same acquisition, not a forecast.

## Decision

Proceed only to a mapped, conserved storage calculation. No evidence supports a new distant crossing.

## Limitations

The held spatial pixels are independent of issue level estimation, not an independent event. These are same-time mapped reconstructions. They cannot establish timing, return volumes or breach operation. No protected windows or future inputs.

The terrain surface, current permanent-water mask and same-date interior levels are imperfect. Support near a model boundary can reflect the same image footprint on both sides.

## Reproduction

Use the separate survey and event archives described in the field guide, with the earlier event, partition and optical data beside each other. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_geometry_20261230/verify216.py SURVEY_CACHE EVENT_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T15:27:01.073074+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T15:41:43.648839+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-shoreline-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-shoreline-20261230.json)
