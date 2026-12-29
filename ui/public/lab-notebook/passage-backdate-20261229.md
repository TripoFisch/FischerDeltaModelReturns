# Does a backward parcel on the Bay advance too far on its first step?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-backdate-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

In the temporary build, respecting the return timestamp cut the largest steady backward position error from 45 m to about one micrometre.

## Question

Can honoring a parcel’s incoming timestamp prevent a backward move over water it could not yet have occupied?

## Method

Read the region, mesh and network clocks in the current release. Build a temporary isolated copy of the same Rust crates. Keep every production source untouched. First reproduce all 288 clock outcomes under the copied source including the six approaches and both topologies. Compare the exact driver results before changing behavior. Keep all time, position, path, residual and duplicate checks. Apply only the documented arithmetic tolerance for the backward clock audit.

For a paired change, pass the recorded time of a network-to-mesh return to a dedicated backward handoff. The mesh may move a newly received parcel only during the overlap of that time and its own backward substep. Preserve whole mass, source, effects on ordinary parcels, forward timing and availability of unsupported phase checks. Use the receiving mesh time for other arrivals unless explicitly tested. Keep the same reverse steady and reversing cases, both directions, existing clocks including the first-contact experiment and a five-second reference.

Compare observed displacement with the independent solver's handoff time and local carrier direction when the path stays inside a single uniform triangle. Report the error against the independent event in metres and seconds separately, plus the observed clock error against the original synthetic travel time. Run the native region and backward regression tests in the disposable build. Do not call a changed movement clock an improved through-flow.

## Measured

Require no forward difference, no change of mass or destination, all native tests passing and position error below a millimetre in every eligible steady return. If actual handoff time or sampled arrival remains biased, keep the remaining delay visible and require narrower exchanges.

## Results

The disposable original build reproduced the unmodified 288-row trace byte for byte. With the change, all 144 forward cases were identical and every case retained the previous recipient, mass and timing.

Previously none of the 72 steady backward positions matched the recorded return within tolerance. All 72 passed after the change. Turning-current positions also changed, up to 75 m, but those displacements lack the same analytic check.

All 115 native computation library tests passed in the modified copy. The full study records the source identities, elapsed clocks and per-path position errors.

## Physics

The network had already stepped backward when the mesh began its sweep. A returned parcel could move for an interval before its recorded arrival in that sweep. Splitting the receiving step at entry and withholding only the waiting parcel removes that overtravel.

## Prediction

The change does not advance the actual network event or repair five-minute travel delays. No predictive score was collected.

## Decision

Preserve the exact diagnostic edit outside the release. Require repeated intervals, fractional arrivals, diffusion and a loop test before recommending any change to the engine.

## Limitations

The regional mesh-to-network delay is a separate issue. A steady controlled test does not establish backward accuracy under diffusion, weathering, active storage or real tides.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the exact diagnostic edit outside the release. Require repeated intervals, fractional arrivals, diffusion and a loop test before recommending any change to the engine.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-backdate-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-backdate-20261229.json)
