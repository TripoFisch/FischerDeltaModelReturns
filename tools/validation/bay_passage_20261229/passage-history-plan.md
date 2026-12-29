# Does the backward-time repair preserve earlier movement and repeated handoffs?

Does the proposed entry timestamp behave correctly at the exact return time and after repeated exchanges, in a current that reverses and with diffusion?

## Design

Generate a unified text diff from the precise before and after files of the earlier backward-time experiment. Verify the copied original and rewritten source hashes before running the follow-up. Keep the actual solver files untouched. Exercise the original and the candidate in fresh temporary builds. The diagnostic test harness stays separate from the proposed patch.

Use the native straight 1,000 m mesh with a linearly reversing flow. Add more than one time of entry in a five-minute receiving interval, including the exact start, exact end and fractional seconds. Verify analytic displacement integrated from each actual return to each query. Take repeated calls at the same time and compare a coarse sequence with shorter intervals. Add new return batches after earlier parcels have already moved. Check the original tag, total mass and all expected parcel positions.

Independently run conservative parcels with positive diffusivity. A return exactly at the end of the receiving step must remain motionless through that time. Compare later movements with the same random sequence started at the actual return. Test simultaneous and staggered parcels without assuming a random displacement is repeatable under arbitrary changes in time step.

Use the real regional exchange loop to move a parcel from Bay to channel and back through repeated circuits. Compare to an independently scheduled reference that receives the channel transfer at its recorded event, only after bringing earlier Bay movement to that instant. Keep any separate mesh-to-channel waiting time identical. Require no hidden mass change or spurious duplicate when the same target clock repeats.

## Evidence and decision

Require exact in-water mass within 10⁻⁹ and no movement during a zero-duration return. Require every deterministic position within one millimetre of analytic or event-driven reference, unchanged tags, matching phase at each repeated handoff, and identical stochastic trajectories for the same active schedule and seed. Keep the old results and all mismatches. A failure disqualifies the patch from use on the affected path.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

The single fixture is a transport regression with known clocks. It cannot validate real material travel times, incoming gauge accuracy, or the decision to use five-minute exchange intervals.
