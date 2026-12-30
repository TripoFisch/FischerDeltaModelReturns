# Why a flooded cell could hold a parcel for the wrong amount of time

**A pool with one minute of water passing through each minute should retain about 37% of a mixed dye release after that minute. The old calculation retained none.** It estimated the chance of leaving as the fraction of the volume passing through and capped that fraction at one. In three pools in series, a different error worked the other way. A parcel could leave only one pool per step. All the dye was still inside the three pools when only about 68% should have remained.

## A test with known answers

The [residence protocol](protocol.md) uses one cubic metre per second of net discharge. For a mixed volume V and discharge Q, removal is proportional to the amount of dye still there. With constant V the surviving fraction is exp(−Qt/V). In identical pools in series the number of departures follows a Poisson distribution until the last pool. With constant volume rate r, the integral of Q/V over time is Q log(Vend/Vstart)/r. We draw one value of that integral from the unit exponential distribution and solve for the departure time. The parcel can move on during the rest of the step.

The [actual engine](../../../crates/fdmr-compute/src/network/routing.rs) runs 20,000 marks per case, at three fixed seeds, over a minute in one, four or twelve intervals. We test chains of one, three and ten pools with individual residence times of 5, 30, 60 and 300 seconds. Changing-volume cases include a late release, a rise, a fall and complete drainage. The routing controls include a closed pool, backtracking to a source, recirculation and two unequal outlets. A case fails when any final share misses by more than 1.5 percentage points or five binomial standard errors, whichever is larger.

| Method | Failed constant-volume cases, of 108 | Failed changing-volume cases, of 45 | Failed routing controls, of 36 |
| --- | ---: | ---: | ---: |
| Original fractional exit | 69 | 30 | 22 |
| Exponential probability only | 52 | 21 | 6 |
| Sample time and continue, fixed volume within each interval | 0 | 21 | 0 |
| Sample time, continue and follow storage through the interval | 0 | 0 | 0 |

The mean difference in how marks were distributed among pools and outlets fell from 20.28 to 0.32 percentage points for the constant-volume cases and from 6.41 to 0.19 for changing storage. This difference is half the sum of absolute differences in category shares. Individual shares missed by at most 0.95 percentage points after the change. Repeated seeds reproduced all counts. The regression tests built from day files failed before the change and passed afterward.

The [network](../../../crates/fdmr-compute/src/network/mod.rs) uses the two stored endpoint volumes, in the direction of motion, and holds the flow at its midpoint value. This also applies to [reverse tracing](../../../crates/fdmr-compute/src/network/backward.rs). A frozen display keeps a constant volume. The earlier eight-crossing limit on channel travel remains. The combined limit is 64 moves per step to prevent endless recirculation. A ten-cell chain with five seconds per cell exposed the one-move problem. This test does not establish accuracy for 64 or more moves, unrecorded changes of direction, intermittent flow through a completely empty cell, or poorly mixed pools. This is a correction to motion under a stated mixing law. It does not calibrate a field residence time.

## Why the first release missed the bank

The [timing study](phases.md) uses the [prior synthetic river](../delta_flood_tracer_20261230/README.md), an hour-long rise and fall. A release puts 1,000 particles on each side of a junction four metres from it, with no dispersion. For each release time, twelve trials span two hydraulic schemes, two record intervals and three seeds. Counts below use the revised browser engine through its native binding. This is a numerical test of the shared movement code, not a browser rendering test.

| Release after start | Trials with later positive bank inflow | Trials with particles over the bank | Most present at one minute mark |
| --- | ---: | ---: | ---: |
| 0 min | 12 | 0 | 0 |
| 5 min | 12 | 2 | 1 |
| 10 min | 12 | 12 | 83 |
| 15 min | 12 | 12 | 86 |
| 20 min | 6 | 6 | 86 |
| 30 min | 6 | 0 | 0 |

**The initial release missed water that crossed later.** At ten and fifteen minutes every release put particles in the banked area. The original and revised calculations both showed entry in 32 of 72 banked trials. The total number of particle-minutes there fell from 34,936 to 34,510. The water flow itself was unchanged. Positive volume here counts the two inward bank face transfers over later solver records. It does not guarantee a parcel arrives at that time.

All 72 closed controls stayed closed in each version. Across all 720 releases, mass stayed at one within rounding. No particle was found in a cell holding at most 10⁻⁹ m³ at the sampled minutes. This check could miss shorter visits. We made no change to the bank elevation, geometry or particle seeding.

## Reproduction

Use the repository root and Python 3.11 or later. Only the second set of commands needs a Rust compiler and the local Git history at 1194c3aae. The [rebuild script](reproduce.py) compiles temporary copies of the routing code with a [counting driver](driver.rs). It runs each version twice. Output columns are case, pool count, seed, initial and final volume of one pool, number of steps, final counts by pool, then numbers leaving from the main and secondary outlets.

```sh
D=tools/validation/delta_flood_parcels_20261230
python -I "$D/checks.py"
scratch=$(mktemp -d)
python -I "$D/reproduce.py" "$scratch"
for method in old exp clock moving
do
    cmp "$scratch/$method.txt" "$D/$method.txt"
done
cargo test --locked -p fdmr-compute --lib -- pool
```

The phase runs also need NumPy, SciPy, the source package and the native binding. Use the same current hydraulic solver for both. For the earlier motion, build from the local revision immediately preceding this change, 7123a3440, or restore only the prior routing behavior in a separate source copy. The public 2.1.4 binary predates the hydraulic corrections and cannot supply that control. Run the [phase driver](phases.py) once with each binding installed in its own environment.

```sh
PYTHONPATH="python:tools/validation/delta_flood_tracer_20261230" python "$D/phases.py" "$scratch/phases.json"
```

[Full summaries](summary.json), [old counts](old.txt), [probability only](exp.txt), [fixed-volume clock](clock.txt), [changing-volume clock](moving.txt), [old releases](phase-old.json) and [revised releases](phase-new.json) are recorded.
