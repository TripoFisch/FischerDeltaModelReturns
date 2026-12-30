# Which outlets can explain the New Hope retreat?

The measured flood footprint contracted sharply between March and April 1986. **None of the 636 mapped canal and ditch segments touching active ground had an initialized direction.** A modern map of ditches alone cannot tell us which way floodwater went, whether it reached an operating pump, or when pumping began.

## What the records establish

- The [1986 event](../new_hope_events_20261230/README.md) followed a documented levee failure. The [San Joaquin LAFCo review, section 6.3 and Exhibit 6-3](https://www.sjlafco.org/files/bd11de692/selected-reclamation-districts---march-2018.pdf#page=101) describes a later drainage system with three pumping stations along the western Mokelumne River and one on Beaver Slough. A system can serve both irrigation and drainage. No 1986 intake locations, discharges or operating logs were verified.
- Public-domain [USGS National Hydrography Dataset flowlines](https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6) provide mapped direction and names. New requests verified identical coordinates, feature classes and all 1,933 object IDs in the [earlier survey](../new_hope_partition_20261230/lines-source.json). Of 1,589 canal and ditch features across the survey box, one carried [FlowDir code 1](https://www.usgs.gov/national-hydrography/creating-geometric-network-manually) for the digitized direction. It lies outside the studied land. Code 0 leaves the direction unspecified.
- The [area service](https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/9) returned 12 river polygons without names. Four of the 803 unique exterior ditch endpoints fell inside anonymous polygons that also intersect mapped lines for the Mokelumne River, its north or south branch or Beaver Slough. Some polygons intersect several names. [The contact counts](contacts.json) cannot identify four pumps, establish that any of these are pumps or assign a destination to every ditch.
- A different Delta tract offers two real emergency pumping rates. The [US Bureau of Reclamation and California DWR review of Jones Tract in 2004, page 1-24](https://www.usbr.gov/mp/nepa/includes/documentShow.php?Doc_ID=2435#page=46) reports an early maximum around 780 cubic feet per second and a later sustained rate near 300. [DWR Bulletin 132-05](https://cawaterlibrary.net/wp-content/uploads/2024/09/Bulletin-132-05.pdf#page=77) describes the mobilization of that fleet. We transfer each whole-system rate as a stress test, using 0.028316846592 cubic metres per cubic foot. The constant maximum is deliberately demanding. Neither rate describes an observed New Hope operation.

## Reconstructing the footprint

Use the [corrected source grid](../ground_projection_20261230/recheck.json), about 87,188.17 m per degree longitude. Rebuild both the image labels and terrain memberships. Preserve all prior records in their original frames. The current analysis checks the exact image receipts, model ground, USGS 3DEP heights and permanent-water mask. Ground area contributing to estimated volume is about 30.10 km² after mask exclusions. Only the 3,024 modeled ground cells are scored.

The [previous volume and pass calculations](../new_hope_partition_20261230/README.md) supply the controls. Fit a common equivalent level on alternate 10 by 10 cell tiles, then score the others. Swap and combine the two distinct sets of scored cells. Never add the two volume estimates, which describe the same land. Training labels use usable Landsat pixels. The main test classifies a cell as wet when a majority of those pixels show water. A second fit requires at least 90 percent in the observed image while keeping the prior model majority rule. No-data cells are excluded. The terrain is modern and cannot resolve every culvert, buried pipe, erosion event or historic canal bed.

The projected control changes the set of cells under each image. The 6 April comparison has 2,755 eligible cells, of which 1,763 were wet. On 22 April it has 3,024 cells, of which 599 were wet. Compare numbers within this study only. No old score has been replaced.

## How connections are tested

[Route tracing](route.py) uses only canal and ditch features for conveyance. Across features, only shared endpoints rounded to seven decimal degrees join the network. A geometric crossing or two traces within the same terrain sample do not join it. Split each line at terrain pixel edges and trace the occupied samples in digitized order. Skip intervals outside the survey. The exterior of the active area is distinguished from holes by a face-connected flood fill. The 172 distinct active-to-exterior pixel pairs are geometric transitions in either direction. Another 33 transitions cross internal holes. A transition by itself carries no observed flow.

For every contact with a possible receiving location, minimize the highest surveyed elevation along any allowed path to it. Then evaluate the least high point along a face-connected path over land to such a contact followed by its ditch path. The surface cannot fall below a pass in an isolated depression without an additional loss. Cap retained depth by initial inundation. Report the corresponding minimum stranded storage. If a requested withdrawal is larger than the accessible storage, leave that excess on the land and score the actual footprint.

- `directed` requires initialized direction and a shared receiving endpoint or an endpoint in an explicitly named receiving polygon outside the active area. `directed_edge` relaxes only the destination to an exterior sample. Neither had any usable path. `possible_named` permits uninitialized directions both ways but still lacks a direct named contact.
- `possible_water_route` allows indirect exterior contact through the anonymous river polygons described above. The lowest terrain pass to them was 3.36 m. The equivalent March surface was 1.70 to 1.73 m. The idealized gravity-only path could release none of this stored water.
- `possible_lift_route` requires an outward continuation to those polygons that stays outside the active area after the last crossing. It grants ideal lift after that crossing and preserves surveyed high ground along the internal route. Three interior sample locations met that geometric condition. These are hypothetical lift locations.
- `possible_edge_route` allows any exterior sample as a destination. The `_lift_every_contact` suffix instead grants ideal removal at every qualifying internal contact and ignores elevation constraints further along that route. These scenarios are bounds.
- `uniform` allows all terrain to share a surface. `all_ditches` permits removal at any mapped ditch. `single_low` and `all_ditches_and_low` repeat the old low-point controls, whose location depends on the fitted 22 April surface.

## One water budget

Use V₀ for the fitted 21 March volume, F for stranded storage, Q for a constant capacity, t for elapsed seconds from the acquisition and W for a requested remaining volume. The code compares multiple limits on the same withdrawal.

```
removed = max(0, min(V₀ − W, V₀ − F, Q × t))
remaining = V₀ − removed
```

The `linear` control interpolates volume between 21 March and 22 April training tiles, with no rate limit. It uses a future image to reconstruct 6 April. Its extension into May stops at zero requested storage. `cap_300` and `cap_780` also constrain that requested withdrawal by the indicated rate. The `run_300` and `run_780` cases set W to zero so that only the starting water, geometric access and finite rate determine progress. Only cases whose geometry is independent of 22 April have a March-only trajectory. No model withdrawal, farm return or water-quality transfer was made. Storage loss could include infiltration, evaporation, exchanges across the missing district fringe or other routes.

| Access and schedule | 6 April mistakes | 22 April mistakes |
| --- | ---: | ---: |
| Common surface, interpolation | 98 | 153 |
| Common surface, sustained 300 cfs from March | 100 | 161 |
| Common surface, continuous 780 cfs from March | 1,763 | 599 |
| Any ditch, interpolation | 100 | 186 |
| Any ditch, sustained 300 cfs from March | 100 | 179 |
| Ideal lift at the last crossing, sustained 300 cfs | 312 | 1,217 |
| Exterior edge, surveyed route, sustained 300 cfs | 181 | 498 |

The unrestricted 300 cfs comparison came close on the broad April footprint. The stricter observed definition increased the 6 April mistakes to 271 against 204 for the interpolated control. It left no simulated wet marks on 8 or 24 May, missing ten and five respectively. Different plausible access constraints produced much larger errors. No candidate passed the direction and performance requirements. Historical receiver elevations, drainage alignments and operations would be necessary to evaluate actual conveyance.

## Reproduction

Use the project environment with Python assertions enabled, [recorded dependencies](verified.json), the original private EVENT and LINES caches from the [preceding study](../new_hope_partition_20261230/README.md) and a private OUTLET directory outside the checkout. Only the first two scripts require public access to populate an empty OUTLET directory. The live service may change. Exact reproduction requires the pinned original responses. Original geometry, raw imagery and survey rasters stay outside the repository.

```sh
set -eu
D=tools/validation/new_hope_outlet_20261230
mkdir -p "$OUTLET"
python "$D/address.py" "$LINES" "$OUTLET" fetch
python "$D/receivers.py" "$OUTLET" fetch
```

Disconnect networking. For a complete replay from existing caches run the verifier. It builds temporary copies, reproduces every result hash, checks directed reachability and minimum passes independently, verifies the mass budget and perturbs 22 April training labels to check that the common-surface constant-rate trajectory stays unchanged. The other two commands repeat individual calculations and check against existing records.

```sh
python "$D/verify.py" "$EVENT" "$LINES" "$OUTLET"
python "$D/budget.py" "$EVENT" "$LINES" "$OUTLET"
python "$D/contacts.py" "$EVENT" "$LINES" "$OUTLET"
```
