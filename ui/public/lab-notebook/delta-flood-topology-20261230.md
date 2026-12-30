# Can old photographs fill the floodway without isolated water pixels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-topology-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Keeping every wet location attached to an upstream entrance lost much of the image-based advantage. Many apparently disconnected pixels were visibly wet.

## Question

Does requiring an uninterrupted path from the upstream edge retain the gains seen with historical water patterns?

## Method

At the same predicted volume proxy test a connected advancing front ranked by historical wet frequency, a dry-season supplement, strict prior winters and a terrain-only front.

## Measured

Measure disagreement, false alarms, missed water, unsupported pockets and activation across high ground over both camera screens and both reflectance alternatives.

## Results

An upstream-connected front using other winters missed 13.18% of visible locations. Terrain alone missed 14.90%, a connected elevation front 14.37%, the activation-crest variant 14.21% and unrestricted historical ordering 7.80%.

Of 2,313 visible predicted wet pixels without a path to the northern entrance in that unrestricted footprint, 1,668 were also flagged wet. Adding clearer views without measured flow gave 12.99% disagreement for a connected front and 7.89% without the path requirement.

Using only earlier winters for location increased unrestricted disagreement to 10.52%, still below ground alone. The earlier-only northern front missed 14.47% and the southern alternative 18.71%. Only one earlier image was available to place water in 2006.

## Physics

A single forced upstream path misses water associated with separate depressions, missing narrow connections or earlier inundation. Images alone cannot distinguish those possibilities.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Do not add openings or erase isolated water. Test narrow links and independent pockets separately.

## Limitations

The 30 m grid may miss narrow channels, crossing structures and vegetated water. Water outside the window could connect apparently isolated pixels.

Even in the prior-only location control, the fixed total area is retrospective. A prescribed fraction is not a volume or a routed hydraulic solution.

## Reproduction

Follow README.md in tools/validation/delta_flood_drainage_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all eight result files.

## Record history

- 2026-12-30 · Registered after seeing gains with unconstrained historical placement, before testing connected placement or using ungauged clear images to rank cells.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,531 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-topology-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-topology-20261230.json)
