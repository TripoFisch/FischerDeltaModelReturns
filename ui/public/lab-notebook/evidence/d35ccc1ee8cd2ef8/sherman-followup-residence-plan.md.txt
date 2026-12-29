# How much Sacramento water actually travels through the marsh?

Do storage, lateral exchange and the order of bank drainage change Sherman Lake passage on all six historical forcing periods?

## Design

Use the same ten reaches and five entry faces, including opposite flow on the western route. Carry a conservative last-entry label for each exterior port and the initial water, using sign-consistent, substepped finite volumes, complete junction mixing, no salt source and no additional groundwater. Retain the original reach volumes, external flow and all junctions. Carry first moments of time since last entry, and keep initial-water ages separate.

Compare no storage to a fixed fractional side volume in the two independently flagged reaches, a dynamic floodable fringe taking the excess above case minimum, and the dynamic storage replacing complete lateral mixing with ordered last-in first-out drainage. Use the inverse angular M2 frequency as an illustrative explicit exchange time for the mixed cases and bracket with a quarter and four times that memory. Include the limit of no exchange. An independent control applies the same storage law to the broader, well-mapped pool 297. No altered water can leave the inventory twice.

Keep the full 5 by 6 input-output matrix, retained source mass and ages. Repeat at one box per reach and two nested spatial discretizations based on mapped hydraulic lengths. Compare both directions of Sacramento and Donlon exchange, same-side returns and their travel times, Broad Slough and interior trapping. Cross-check the single-box baseline against earlier independently computed trajectories. Reject any failed water or label closure rather than hiding the row.

## Evidence and decision

All dates and directions must be present. Require nonnegative label mass and partition error below 10⁻⁶, closure by source better than 10⁻⁶ relative and agreement with the earlier single-box routing within 10⁻⁵ m³/s. Retain a numerical sensitivity as robust only if its paired sign agrees on five of six dates at both distributed resolutions, its median effect exceeds the change of that effect after refinement, and explicitly show whether the effect exceeds the raw baseline resolution change. Treat every other outcome as unresolved.

## Calendar and protection

Use only the six already examined development reconstructions, 19 August, 3 September, 3 and 18 October, 2 November at 08 UTC and 19 November at 12 UTC in 2026. The first five have 336 hours and the last 332. Preserve issue cutoffs and withheld periods. Static 2025 land and water survey evidence was already reviewed separately. It supplies no observation target. No new 2025, C97 or holdout data. No external fetches. No operations changed. Use the existing source revision ff65dbf725efdc0de619ea33758be256a3dae82b, record input and method identities, and run offline on one CPU of the local Proxmox guest with a 3 GiB memory ceiling.

## Limits

A last-entry tracer does not track repeated exits and returns. The case-end age distribution is censored. No passage observation, outside forecast or fish survival data enter the test.
