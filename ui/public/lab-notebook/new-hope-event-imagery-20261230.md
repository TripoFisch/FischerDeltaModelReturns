# Did Landsat see the wetting and the return to dry ground in 1986?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-imagery-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Landsat saw broad standing water on 21 March 1986 and very little on 24 May. The initial search lacked a clear enough pre-storm view.

## Question

How much of the present New Hope grid changed from clear land to water to clear land across the documented February 1986 failure?

## Method

Use public Landsat Collection 2 level 2 QA_PIXEL observations whose pixels cover the present New Hope ground. Request acquisitions from 1 December 1985 through 31 May 1986. Before 11 February take the last usable control. Exclude storm onset to breach day inclusive. Starting 21 February take the first usable wet-period view within 31 days and the last usable view after March. Publish all missing or cloud-limited support. Process all matching 30 m acquisitions separately. If unavailable, fall back to public Landsat imagery or the event map with weaker claims.

## Measured

Filter fill, cloud, dilated cloud, shadow and snow. Require at least half of each cell pixel footprint clear and at least 90 percent of cells usable per scene. Use a strict majority and at least 90 percent water among accepted pixels separately. Compare only the intersection of supported cells. Require dry-wet-dry at the same cell under all three selections for a full transition. Report cloud failures and long duration residuals.

## Results

Of 13 acquisitions from December through May, six post-failure views had adequate coverage. On 14 March, 2,358 of 2,863 visible cells had a majority of water labels.

All 3,024 New Hope cells were visible on 21 March, 22 April, 8 May and 24 May. The majority water counts fell from 2,422 to 613, 14 and 11. The corresponding 90 percent water counts were 2,223, 473, 3 and zero.

The 1 February scene covered 2,562 cells. This fell short of the required 90 percent, so a tract-wide three-date test was withheld.

## Physics

An independent satellite record locates the loss of standing water on the modeled ground after the documented failure.

## Prediction

Historical diagnostic only. No prospective skill comparison or public score change.

## Decision

Keep this observation sequence and its missing pre-event control. Seek a separate earlier baseline.

## Limitations

Landsat 5 does not resolve the instant of failure. Water labels do not measure depth, rate or mechanism. These counts concern only the published grid.

The analysis used the published 2.1.4 cell centres. Its constant longitude scale differs from the terrain builder's face coordinates. No protected observations were opened.

## Reproduction

Use the main Landsat cache and run imagery.py. Keep all catalog results and the recorded scene hashes.

The replay guide lists source URLs and commands. The verification receipt covers twelve reproduced result files from the private cache.

## Record history

- 2026-12-30 · Registration before analysis. No model decision.
- 2026-12-30 · The initial plan was held in a private notebook mirror during the previous local checkpoint, then imported before evaluating the grid and water labels.
- 2026-12-30 · Completed the local historical checks on 30 December 2026. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/new-hope-event-imagery-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/new-hope-event-imagery-20261230.json)
