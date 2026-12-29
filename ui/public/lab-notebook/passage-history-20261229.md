# Does the backward-time repair preserve earlier movement and repeated handoffs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-history-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The temporary timing change matched the event-driven reference through six return circuits and through diffusion with equal active random steps.

## Question

Does the proposed entry timestamp behave correctly at the exact return time and after repeated exchanges, in a current that reverses and with diffusion?

## Method

Generate a unified text diff from the precise before and after files of the earlier backward-time experiment. Verify the copied original and rewritten source hashes before running the follow-up. Keep the actual solver files untouched. Exercise the original and the candidate in fresh temporary builds. The diagnostic test harness stays separate from the proposed patch.

Use the native straight 1,000 m mesh with a linearly reversing flow. Add more than one time of entry in a five-minute receiving interval, including the exact start, exact end and fractional seconds. Verify analytic displacement integrated from each actual return to each query. Take repeated calls at the same time and compare a coarse sequence with shorter intervals. Add new return batches after earlier parcels have already moved. Check the original tag, total mass and all expected parcel positions.

Independently run conservative parcels with positive diffusivity. A return exactly at the end of the receiving step must remain motionless through that time. Compare later movements with the same random sequence started at the actual return. Test simultaneous and staggered parcels without assuming a random displacement is repeatable under arbitrary changes in time step.

Use the real regional exchange loop to move a parcel from Bay to channel and back through repeated circuits. Compare to an independently scheduled reference that receives the channel transfer at its recorded event, only after bringing earlier Bay movement to that instant. Keep any separate mesh-to-channel waiting time identical. Require no hidden mass change or spurious duplicate when the same target clock repeats.

## Measured

Require exact in-water mass within 10⁻⁹ and no movement during a zero-duration return. Require every deterministic position within one millimetre of analytic or event-driven reference, unchanged tags, matching phase at each repeated handoff, and identical stochastic trajectories for the same active schedule and seed. Keep the old results and all mismatches. A failure disqualifies the patch from use on the affected path.

## Results

With a linearly reversing current, coarse and short calls had up to 25 m of excess movement. The modified calculation stayed within 0.000001 m at every one of 552 parcel-time checks across both schedules.

The original moved 11 of 21 parcel checks at the exact entry timestamp. The candidate moved none. All 18 simultaneous or staggered stochastic positions matched explicitly scheduled arrivals using the same active random sequence.

Across twelve successive five-minute regional calls and a repeated call at each timestamp, the unmodified loop returned 90 m too far six times. The candidate matched all 13 reference positions including the initial point. Both versions retained phase, tag, mass and transfer counts.

## Physics

The independent reference advances existing Bay history before inserting each return. Entries at the precise interval endpoint should consume no motion or diffusion time. The control deliberately reproduces the same queueing on the opposite side of the junction.

## Prediction

The fixture uses synthetic currents. It does not assess all receiving paths, operational cost, arbitrary random step histories or natural tracer movement.

## Decision

Preserve the two-file evidence patch and regression fixture for a code review. Leave the release unchanged and retain shorter exchanges as a separate timing issue.

## Limitations

The single fixture is a transport regression with known clocks. It cannot validate real material travel times, incoming gauge accuracy, or the decision to use five-minute exchange intervals.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Preserve the two-file evidence patch and regression fixture for a code review. Leave the release unchanged and retain shorter exchanges as a separate timing issue.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-history-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-history-20261229.json)
