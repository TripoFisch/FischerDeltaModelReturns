# Are modeled storage pools missing atmospheric heat transfer?

Registered 2026-12-30T16:25:37.836461+00:00.

Which impounded waters exchange enough water with inland channels to matter, and can their wetted areas be reconstructed from the archived model?

In the current replay the atmospheric area lookup uses channel indices. A storage pool has its own water volume and heat content. A connected lake or flooded island can absorb solar energy and exchange sensible and latent heat before it releases water back to the network. The omitted potential forcing depends on the actual area and connection, not the number of pools.

Inspect the transport and atmosphere call paths. On the seven open replays use the model pool IDs, stored water volumes and positive and negative flows at registered openings. Keep any separately discretized basins apart. Use only monotone tabulated stage-volume relationships with unambiguous units to obtain the derivative of storage with respect to level. If only constant surface area is tabulated, verify agreement with the stored volumes and elevations. Measure missing or extrapolated coverage and dry cells. Report the aggregate predicted wetted area relative to model channels, volume-weighted residence proxy as storage divided by outward opening volume per time, and large connected pools by total modeled release. Cross-check a known table formula or finite difference and require positive support on at least one percent of total area with at least one returning pool before running a direct perturbation. Do not assume hydraulic area and irradiated open water coincide. This is a geometry and code audit without instrument-based selection. No use of protected periods.

See [shared controls and decision criteria](design.md).
