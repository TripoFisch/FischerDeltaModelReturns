# Agreed direction: readable water, quantitative markers and explicit unknowns

December 4, 2026. Agreed design principles from the user discussion. This record
does not claim a viewer implementation or deployment. Preserve the existing map
controls while developing and testing these additions through the official
release workflow.

## What the marks should mean

The map should communicate useful physical information without requiring a
colored overlay. Each flow marker represents a stated water volume. Marker
counts and weights describe water quantity; weighted markers crossing a section
per unit of **model time** describe discharge. Their movement follows the model.
Screen-time animation acceleration must not be confused with physical time.

Use one symbol where the dynamic range permits. Where it does not, a larger
square can stand for a fixed bundle of small circles; ten-to-one is a design
example, not yet a chosen constant. A regional legend gives both quantities.
Bay–Delta and Columbia may choose different useful volume units. Within one
connected view, a symbol's meaning must remain consistent across river, Delta,
Bay and coastal boundaries.

Zoom may change the representation, but merging/splitting symbols must preserve
their represented quantity and update the legend. Avoid continuous scale changes
on every small pan, unstable flicker, or silently dropping quantities to meet a
rendering budget. Aggregation must not merge across a bank, disconnected water,
opposing flows or incompatible layers merely because points are close on screen.

Default whole-column volume markers require depth-mean transport. A surface or
near-bed current view needs a clearly defined represented layer; surface velocity
cannot silently be multiplied by whole-column volume. Computational pollutant
parcels remain a separate, mass-based scientific object.

## Channel visibility and flood condition

Show a thin, continuous white outline for supported waterway geometry, including
small side channels. This removes the need to invent extra flow dots just to
make a channel visible. A single **Show channel edges** toggle controls this
feature; the existing controls remain available.

Use yellow/red edge states where supported local flood-stage categories warrant
them. Thresholds need a source, valid datum and appropriate spatial applicability.
An unknown threshold is not proof of a normal flood stage. Existing
`flood_stages.toml` already records such limitations, including Bay model-level
datum gaps and waterways without published stages.

Distinguish the mapped channel banks from current modeled wet extent. Flooded
geometry can expand or contract where the model supports inundation; a stage
color alone cannot invent a flood polygon or a precise shoreline from a coarse
channel centerline. Retain geometry resolution and source provenance.

## Three visually distinct water states

| State | Appearance | Required meaning |
|---|---|---|
| Effectively dry | Tan riverbed | Supported depth/wet-volume evidence is below a documented practical dry threshold. |
| Unknown | Conspicuous hatching/pattern along the affected waterway | Relevant water or flow information is missing, unsupported or unusably stale. Unknown must remain visible. |
| Known wet | Normal waterway appearance, with supported stage-colored edges | Sparse or absent moving markers mean low/zero flow at the stated scale, not accidental display omission. Still water can contain stationary volume markers. |

The user explicitly accepts a practical “dead close to dry” threshold rather
than mathematical zero. Apply it to remaining water depth/volume, with a
documented tolerance and stable transition rules. Near-zero discharge alone
does not establish dryness: slack-tide channels and impounded pools can be deep.
A tiny reported stream flow can corroborate dryness where local geometry/rating
information supports that inference.

Hatching must be distinctive on both map themes and not depend on color vision;
orange/contrasting hatching is an example, with final colors still to be tested.
Do not use the same appearance for dry, missing and quiet water. Missing flood
stage and missing flow are field-specific gaps; retain any independently known
state rather than erasing it.

## Uncertainty is a separate visual quantity

A 14-day result is currently an exploratory outlook with uncalibrated predictive
uncertainty. Six-hour forecasts should generally be more useful, but observed
errors must establish that by location and variable. Current hand-selected
certainty curves are display weights, not probabilities.

Do not reduce represented water quantity when uncertainty grows. Density and
marker weights remain physical quantities. Give confidence, source horizon and
missing support a separate visual treatment. An uncertain but supported forecast
is different from a missing field; those states must not be conflated.

## Why the current dots cannot yet carry this meaning

At source baseline `b0f8f65`, `ui/src/compute/worker.ts` seeds roughly eight flow
particles per square kilometre of **surface area**, counts narrow channels as at
least 100 m wide, and has fixed-count fallbacks. The actual dots are drawn within
their real channel widths. `ui/src/ui/map.ts` additionally thins mesh dots by
screen area while drawing channel dots without that same rule. The resulting
crowding difference is therefore partly a display mechanism, not water volume.

Flow particles also renew during animation. They are motion samples, not yet
volume-carrying parcels with a consistent quantitative display contract. Merely
renaming the current circles or replacing some with squares would not fix this.

## Implementation and acceptance sequence

1. Add validated channel-edge geometry and explicit wet/dry/unknown states,
   retaining the existing map controls and supported flood-stage sources.
2. Define the marker-volume and layer contract, including source/storage changes,
   births/renewals, boundary transfer, zoom aggregation and model-time scaling.
3. Implement a common renderer policy across line networks and meshes. A known
   appreciable flow must not disappear because of thinning or an arbitrary
   rounding floor; do not solve this by assigning unreported extra water.
4. Check steady channels of different widths/depths with equal discharge,
   reversing tides, a wet still pool, a genuinely dry reach, missing/stale data,
   wetting floods and River–Delta–Bay transitions. Weighted section crossings must
   match modeled discharge within declared sampling/aggregation tolerance.
5. Compare readability on Bay–Delta, Columbia and a smaller river at several
   zooms and both map themes. Confirm every display simplification preserves
   semantics before official deployment.

This is the agreed product/science direction. Symbol ratios, precise visual
styling and local wet/dry tolerances remain implementation decisions to validate.
