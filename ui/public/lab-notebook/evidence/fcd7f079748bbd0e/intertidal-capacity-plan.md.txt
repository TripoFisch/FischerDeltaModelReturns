# How much storage does a moving shoreline contribute to one tidal cycle?

Can a volume response measured over prior tidal phases recover the contribution of drainage and inundation without using any future water levels?

## Design

Use the existing 60 m survey and the same 300 m and 600 m pressure grids. Restore the exact 0.1 m connected depth support and every source patch before assigning additional landward area. Flood from these active pixels into adjacent mapped-water pixels with finite bed elevations using four-neighbour connectivity. For each destination choose the lowest pass through the intervening bed, with path length as secondary cost and stable source identifiers as tie breakers. Keep dry storage above the route threshold, without inventing trapped volume below a sill. Outer boundaries stay fixed. Report the original support outside the map separately.

On each grid use the existing compound-drag solution and its earlier eight-constituent calibration-year tide at every pressure cell. Estimate the incremental wet surface as covariance of tide with the cell's changing water volume divided by tide variance, using alternating hours and the skipped hours independently. For the known wet cells take local depth plus tide clipped at zero. For newly accessible parcels take the excess over their highest sill clipped at zero. Each parcel appears once. Preserve initial pressure paths, baseline depths, section areas, resistance coefficients, rotation and horizontal discharge support exactly. This isolates storage from transport.

Use the 2020 and 2022 training windows only. Make the phase integration explicit and report positive, clipped, finite, missing and unused contributions. Check each patch on present water and newly reachable area separately. Test constant submergence, permanent dryness, symmetric wetting, low or high saddles, repeated water heights, arbitrary ordering of phases and agreement with a direct water-volume calculation. Keep physical units and support at every step.

## Evidence and decision

Every fitted contribution must lie between zero and the parcel area to numerical precision. Require direct volume and equivalent storage calculations to agree within 10⁻⁸ relative, total alternative-phase effective area within 0.5% on each grid and no closed mobile pressure cells. Confirm the numerical method independently of any observed target levels. Retain the original control for any failed panel.

## Calendar and protection

Local numerical research on Sturgeon 2.1.3. Use only the previously archived Bay terrain and 2020, 2021, 2022, 2023 and 2024 tide and velocity data from bay_prism_20261229 and bay_shoal_20261229, with their existing clocks, survey masks and unavailable records. No 2025, C97, new historical requests or other protected holdouts. One CPU and 3 GiB on the designated local research guest. Use a separate run directory, keep private inputs outside Git and preserve all earlier files.

## Limits

The cycle-equivalent law cannot forecast exact shoreline position at each instant. It represents the linear part of the storage signal on the earlier training tide.
