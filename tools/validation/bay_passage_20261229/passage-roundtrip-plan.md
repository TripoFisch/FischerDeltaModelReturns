# Can a parcel actually get through the slough and back?

Which of the two continuous-channel representations passes both ways between the real Bay shoreline and the native network engine?

## Design

Run the unmodified Rust Region, MeshTracer and NetworkTracer in an offline temporary build. Keep both original proposals. One uses endpoints at handoff junctions, the other uses zero-network-length cuts on separate interface elements. Neither subdivides the submerged branch. Control is the historical unrepresented passage. Preserve old contact coordinates and include them in nearest-return tests. Any attempted wrong branch fails.

Use the mapped edge, triangle neighbors and launch at each end of the three qualified original-grid branches. A local patch may be used provided it reproduces these triangles and does not affect the first contact or exit. Seed a single conservative parcel just inside each entrance. Test steady flow of 0.5 m/s in the branch and synthetic current normal to each entrance. Match through-flow at both wet sections. Check both directions in forward and backtracking modes. Reverse the imposed current after the parcel has entered for a separate return test where supported. Track launch ownership, destination, elapsed transport, remaining mass and duplicate transfers.

Use native exchanges of 300 s and external calls at 60 and 15 s. Distinguish physical movement across one wet triangle from waiting for the receiving solver. An advective reference is the actual distance to the contacted edge over local entrance speed plus physical branch length over the given channel speed. A reverse trace follows the inverse velocity field. Keep intermediate observations and the two-direction comparison. A control with no added connection should not pass.

## Evidence and decision

Require the intended pathway on every supported deterministic forward and backward case, conservative mass within 10⁻⁹ per unit released, no unsupported or lost transfer and timing error within one exchange step plus one internal 60 s step. Report coarser clock effects even if within the limit. Keep isolated network success separate from full regional success.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

These are controlled dissolved parcel paths, not a test of sediment, oil, fish, or observed salt flux. Browser rendering, region wiring and physical station validation would still be required.
