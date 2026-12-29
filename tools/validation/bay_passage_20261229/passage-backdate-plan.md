# Does a backward parcel on the Bay advance too far on its first step?

Can honoring a parcel’s incoming timestamp prevent a backward move over water it could not yet have occupied?

## Design

Read the region, mesh and network clocks in the current release. Build a temporary isolated copy of the same Rust crates. Keep every production source untouched. First reproduce all 288 clock outcomes under the copied source including the six approaches and both topologies. Compare the exact driver results before changing behavior. Keep all time, position, path, residual and duplicate checks. Apply only the documented arithmetic tolerance for the backward clock audit.

For a paired change, pass the recorded time of a network-to-mesh return to a dedicated backward handoff. The mesh may move a newly received parcel only during the overlap of that time and its own backward substep. Preserve whole mass, source, effects on ordinary parcels, forward timing and availability of unsupported phase checks. Use the receiving mesh time for other arrivals unless explicitly tested. Keep the same reverse steady and reversing cases, both directions, existing clocks including the first-contact experiment and a five-second reference.

Compare observed displacement with the independent solver's handoff time and local carrier direction when the path stays inside a single uniform triangle. Report the error against the independent event in metres and seconds separately, plus the observed clock error against the original synthetic travel time. Run the native region and backward regression tests in the disposable build. Do not call a changed movement clock an improved through-flow.

## Evidence and decision

Require no forward difference, no change of mass or destination, all native tests passing and position error below a millimetre in every eligible steady return. If actual handoff time or sampled arrival remains biased, keep the remaining delay visible and require narrower exchanges.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

The regional mesh-to-network delay is a separate issue. A steady controlled test does not establish backward accuracy under diffusion, weathering, active storage or real tides.
