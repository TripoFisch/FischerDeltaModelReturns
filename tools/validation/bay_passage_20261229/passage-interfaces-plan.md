# Can the six contacts use the existing Bay and Delta inputs?

Are both ends of each omitted slough reachable from the actual Bay triangles and represented by the existing hydraulic data?

## Design

Carry forward only channels 442, 464 and 528, the three qualified paths in the previous study. Use the original Bay grid first. Retain the full grid and refined shoreline as geometry checks. Rebuild all legacy contacts in their existing order and keep each old edge and crossing. Use the approved prior axis contact one metre into water, rounded as before. Check the actual boundary nodes, wet cross-section, contact depth into the mesh, adjacent triangle, centreline projection fraction and the fraction of hydraulic length retained. Keep the same source and ownership checks.

Inspect only the approved December 2026 archived model arrays ours-t, ours-area, ours-flow_up, ours-flow_down and their metadata. Verify the extract hash, source element identity and lengths. No observations or comparison arrays. Use all eligible times, preserve zero or invalid sections and report their frequency. Keep the exact two signs from the network perspective. A downstream-positive hydraulic discharge enters the upstream end from the Bay and exits to the Bay downstream. For a partial segment use linear interpolation between the two recorded hydraulic ends.

Compute ranges and quantiles of signed discharge, hydraulic velocities and reversal counts. Check the net difference of endpoint discharges against the change in channel storage predicted by reported area and length. Use trapezoidal endpoint flows, remove gaps and report the residual as a fraction of total absolute endpoint flow. Also ask whether the old whole-channel choice had zero modeled flow. This is a consistency check on a named archive, not a measured water budget.

## Evidence and decision

Require strict mesh containment of the old and added contact assignments as in the earlier study, and no reassignment of prior crossing faces. Do not assume a tube of constant area where a wet section disappears. Reject any estimate that substitutes a map length for hydraulic chainage or treats missing current data as zero.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

All three routes were selected with prior geometric knowledge. The archived model tables are development history. Tidal exchange at the actual contacts remains unobserved.
