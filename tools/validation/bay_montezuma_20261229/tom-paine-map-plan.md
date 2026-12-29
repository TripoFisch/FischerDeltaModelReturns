# Where does TPP actually sample the Tom Paine Slough?

Registered 29 December 2026 UTC after [the threshold test](tom-paine-switch-plan.md).
Sturgeon samples conductivity 53.95 m into channel 185, less than half
of one tracer cell. Its current operator interpolates the node's mixed
water and the first cell. The model's first channel cell is 196.60 m
long. The first 2026 development case shows numerical sensitivity to
that distinction. No measurements are used to pick a different location.
This is a physical audit only. Keep the previously frozen dates, all
operational settings, private records and production site unchanged.

## Sources to check

Retrieve only public station and physical documents, operational
metadata, orthophotos and existing geometry sources. Start with the
California Data Exchange Center TPP metadata and DWR water-quality
locations. Check for a station rename, station aliases, bank or bridge,
reported confidence in coordinates, sensor depth and observation period.
Check agency station layers and site lists where available. Resolve any
identifier conflicts before attempting to transfer a station.
Use the verified DWR 2026-04-16 axis archive, preserving both true GIS
paths and schematic endpoint extensions. Inspect the underlying terminal,
the riverward connection, gates, withdrawals and any separate channel
branches. Record survey years. Use a public color orthoimage and at least
one separate image or authoritative shoreline source when available.
Distinguish aircraft imagery and satellite imagery and separate visible
structures and flows inferred from names or labels. Favor public
satellite scenes with acquisition dates over undated mosaics where
resolution allows. Do not read protected hydrological observations.

## Location decision

Keep the existing 177 ft station as a mandatory control. Calculate
perpendicular offset and along-channel position in NAD83 UTM zone 10N.
Check all neighboring reaches, nearest true and schematic segments,
position on the water or bank, and whether any candidate crosses a gate,
barrier or island. Estimate offsets and position uncertainty from all
independent coordinates, precision, scale, imagery resolution, bank width
and observed channel changes. Test at least a 10 m horizontal interval
and a 50 m bracket for approximate locations. Compute the implied
finite-volume sampling weights and support. Do not infer bed elevation,
flow direction or salt from image color. Preserve links, visual excerpts
where allowed, measurement code, source hashes and station coordinates.

Require agreement on the reach and same side of any interruption for an
alternate physical sample. If evidence supports only the same first cell,
pre-register a cell versus point test with a fixed position uncertainty,
no fitted layer, movement or timestamp. If a station is on a separately
identified inlet or canal, require explicit confirmation before moving it.
A map alone cannot demonstrate skill. Do not overwrite station metadata.
