# How much storage does a moving shoreline contribute to one tidal cycle?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/intertidal-capacity-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

During the earlier calibration tides the Bay lost more effective area on drainage than it gained through new inundation.

## Question

Can a volume response measured over prior tidal phases recover the contribution of drainage and inundation without using any future water levels?

## Method

Use the existing 60 m survey and the same 300 m and 600 m pressure grids. Restore the exact 0.1 m connected depth support and every source patch before assigning additional landward area. Flood from these active pixels into adjacent mapped-water pixels with finite bed elevations using four-neighbour connectivity. For each destination choose the lowest pass through the intervening bed, with path length as secondary cost and stable source identifiers as tie breakers. Keep dry storage above the route threshold, without inventing trapped volume below a sill. Outer boundaries stay fixed. Report the original support outside the map separately.

On each grid use the existing compound-drag solution and its earlier eight-constituent calibration-year tide at every pressure cell. Estimate the incremental wet surface as covariance of tide with the cell's changing water volume divided by tide variance, using alternating hours and the skipped hours independently. For the known wet cells take local depth plus tide clipped at zero. For newly accessible parcels take the excess over their highest sill clipped at zero. Each parcel appears once. Preserve initial pressure paths, baseline depths, section areas, resistance coefficients, rotation and horizontal discharge support exactly. This isolates storage from transport.

Use the 2020 and 2022 training windows only. Make the phase integration explicit and report positive, clipped, finite, missing and unused contributions. Check each patch on present water and newly reachable area separately. Test constant submergence, permanent dryness, symmetric wetting, low or high saddles, repeated water heights, arbitrary ordering of phases and agreement with a direct water-volume calculation. Keep physical units and support at every step.

## Measured

Every fitted contribution must lie between zero and the parcel area to numerical precision. Require direct volume and equivalent storage calculations to agree within 10⁻⁸ relative, total alternative-phase effective area within 0.5% on each grid and no closed mobile pressure cells. Confirm the numerical method independently of any observed target levels. Retain the original control for any failed panel.

## Results

In 2022 the 600 m pressure cells retained 1,109.35 km² of the original effective surface and added 8.20 km². The 300 m values were 1,109.53 and 8.41 km².

The 2020 totals were 1,119.47 and 1,119.86 km². Shifting to the alternate hours changed total effective area by less than 0.002% in all four tests. Direct volume sums agreed within the registered tolerance.

## Physics

Prior-model stage and surveyed bed supply a linear approximation to tidal surface change, without resolving every wetting front.

## Prediction

The surface test uses no future observed levels and makes no new forecast claim.

## Decision

Retain the bounded capacity calculation for testing. Do not substitute the full mapped area as a tidal surface.

## Limitations

The cycle-equivalent law cannot forecast exact shoreline position at each instant. It represents the linear part of the storage signal on the earlier training tide.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the bounded capacity calculation for testing. Do not substitute the full mapped area as a tidal surface.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/intertidal-capacity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/intertidal-capacity-20261229.json)
