# Can smooth-wall drag, gate motion and kinetic head improve flood peaks over a sill?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-crest-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Adding gate motion, smooth-wall resistance and moving head reduced sampled peak error from 21.36 to 17.54 mm. Wetting came later and missed more labels. Explicit slot momentum restored arrival timing, but two extra wet errors remained. A camera-based surface check explained part of the local discrepancy without adding any water.

## Question

Can a moving-front model reduce the measured peak and downstream errors over both flume obstacles without giving back depth, timing or conservation?

## Method

Reuse three controlled releases with 20 sites and 15 times per bed. Compare each added mechanism alone and together to the previous hydrostatic HLL calculation. Retain the one-dimensional semi-implicit reduction as a second reference. No fitted timings, drag or offsets.

Use measured lift bounds, smooth rectangular wall stress and a Bernoulli-head reconstruction over raised faces. Check the no-motion equilibrium, exact moving states and volume closure. Evaluate mesh, opening and geometry sensitivity on all beds.

After the primary criteria failed, compare vertical slot momentum at two aperture contraction limits. Keep the release timing, geometry and water accounting. Evaluate a separate upper-surface envelope projected from the crest against the images. No hydraulic update uses that envelope.

After observing an apparent optical gain, test fixed crest clearance with the same timing and rotate the projected additions among wet samples as negative controls. Preserve the original decisions.

## Measured

Track observed and modelled sampled peaks, timing, depth and wetness over common stations, all locations and the four stations beyond the hump. Separate early and late errors. Require both raised-bed peaks and downstream depth to improve before recommending further transfer.

## Results

Across 765 matched station-times on three beds, combined depth error fell from 15.54 to 13.34 mm. Peak errors dropped from 23.98 to 20.45 mm and 26.32 to 22.17 mm on the smaller and larger humps. First wet error rose from 0.123 to 0.159 seconds, and wet errors increased from 23 to 38. All 27 arrivals were paired.

Wall stress alone reduced downstream error from 11.80 to 10.88 mm and wet errors from 23 to 21, with no timing loss. The moving reconstruction preserved steady subcritical and supercritical states to roundoff. Compared with gate and wall alone, it improved late upstream depth from 11.75 to 10.82 mm but worsened downstream depth from 10.90 to 11.37 mm.

Both vertical jet limits restored 0.123 seconds arrival error. Peak errors averaged 19.50 and 19.29 mm. Both still missed 25 wet labels and worsened the higher obstacle's downstream error. Only the 5 mm mesh passed against its own reference, which itself missed 27 labels. No grid was selected retrospectively.

At 2.57 and 2.62 m the projected free surface explained part of the image discrepancy. In the full-height jet trial all 20 affected samples improved. At the higher obstacle, however, a fixed uplift at those times missed by 19.60 mm and the trajectory by 19.42 mm. Shuffling the timing sometimes improved the comparison at 2.57 m. The optical proxy does not add stored water or provide hydraulic validation.

All 54 primary and 39 follow-up runs stayed nonnegative and closed volume within 3.9e-16 m³. The optical control repeated nine central cases. Numerical outputs matched on repeat, including the historical baseline after the native source changed.

## Physics

The lift history matters for peaks and the momentum through the opening matters for arrival. Conserving moving head at a rise maintains exact steady states but does not resolve the detached flow and pressure at a steep crest.

## Prediction

No forecast or operational model score was changed.

## Decision

Keep the original numerical settings. The combined and vertical-slot trials failed the central criteria. Seek independent gate timing, both visible jet boundaries and measured downstream discharge before changing the flood solver. Keep the optical approximation outside the water budget.

## Limitations

The same three releases supported the initial study. The gate trajectory, vertical contraction and wall drag were not independently measured for these trials. This isolated one-dimensional test cannot establish field or forecast skill.

Five measured wet times preceded an ideal Ritter front between the gate and barrier. Two still led with one extra camera frame. Unknown timing and three-dimensional motion make this an ambiguity. All observations were kept.

Only one of the two affected optical stations belongs to the off-obstacle primary set. There were six or seven wet times per receiver. A projected upper edge over air is not equivalent to depth.

## Reproduction

Follow README.md using Python, NumPy, SciPy, the earlier clear-water reader and the pinned pre-correction Git blob in private cache. Run replay.py, audit.py, jet_replay.py and support.py offline. All four verify earlier inputs and replay products or independent roll-ups.

## Record history

- 2026-12-30 · Registered the mechanical trials after the preceding measured comparison and review of the apparatus, before computing new scores.
- 2026-12-30 · The three mechanisms improved peaks but slowed the front. Registered explicit aperture momentum, optical support and early wave-speed checks before scoring those alternatives.
- 2026-12-30 · Registered height and timing placebos for the apparent upper-surface gain. Original physics decisions are unchanged.
- 2026-12-30 · Completed 54 primary, 39 slot and reference, and nine optical control runs. Repeated the full comparison using the pinned pre-correction equations and verified the station tables, source and output hashes. No operational changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-crest-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-crest-20261230.json)
