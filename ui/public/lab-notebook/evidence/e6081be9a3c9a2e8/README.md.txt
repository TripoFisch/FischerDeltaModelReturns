# When the floodplain runs out of water

**The river sometimes received credit for water still on the floodplain or already gone.** A shallow cell cannot release more than it holds. The river used the requested discharge while the floodplain used the smaller amount its cells could deliver. Repeating the river solve with the actual transfers closed the difference.

## Withdrawing only what can reach the opening

The [return-flow study](protocol.md) follows the earlier [dry entrance test](../delta_flood_native_20261230/README.md). Here a water level drives the transfer. Neither side receives a prescribed impossible withdrawal. A basin has three columns of two square cells, each 30 m wide. The water starts 2 m, 45 mm or 5 mm deep, or below the ground. One variant has a bank. Others split drainage over two openings, either sharing a donor cell or on opposite sides. A pair of 800 m channels joins at the basin in the river cases. The other tests prescribe the outside stage directly. A sine wave has 24 cm amplitude and a period of either 44,700 s or one hour. At the second boundary its start is delayed 120 s.

For each of 104 combinations, run the two solver implementations separately. The table counts each combination once. The 25,116 steps per implementation span the two grid schemes and 60 and 300 s river steps. No run failed. A mismatch means the amount the network booked at an opening differs from the face sum by more than 0.0000001 m³ on one step.

| Method | Tidal mismatches | Rapid pulse mismatches | Largest single difference |
| --- | ---: | ---: | ---: |
| Earlier coupled solve | 3 | 83 | 587.13 m³ |
| Bound by initial basin water | 3 | 79 | 229.84 m³ |
| Return the actual transfers to the river | 0 | 0 | Below 0.000000000001 m³ |

The initial-water bound divides the available basin water equally among openings. This misses the distinction between water somewhere in the basin and water that can arrive at a particular opening in time. Nor does it account for replenishment during a step. **The correction uses the paths the water actually took.** At a constrained basin, the [grid coupling](../../../crates/fdmr-math/src/saint_venant/flooded.rs) reports each delivered mean flow. For time weight θ, the required new discharge is the delivered mean less (1 − θ) times the previous discharge, divided by θ. This fixes all the basin's openings to one consistent trajectory. The [river solve](../../../crates/fdmr-math/src/saint_venant/mod.rs) resumes with those constraints. Other basins start their calculations again from the beginning of the step. No interval is counted twice.

The largest whole-system discrepancy was below 0.000000001 m³. All 80 cases without an original mismatch retained their scores, flows and iteration counts. Total Newton iterations rose from 65,175 to 65,311, about 0.21%. That measures iterations, not elapsed time. A separate [two-basin test](../../../crates/fdmr-math/src/saint_venant/tests.rs) reproduced a return of 201.84 m³ incorrectly booked as 402.48 m³ at step seven. Both solver paths now agree with the faces and channel storage.

This is an accounting result. With a uniform concentration of one mass unit per cubic metre, the same discrepancy applies numerically to the transferred substance. This identity does not test a concentration gradient, mixing, residence time or salt observations. The constrained basin no longer responds to the corrected river level until the next interval. More work is needed on that timing.

## How fast did the water actually rise?

In the [timing study](time.md), all 26 rapid-pulse configurations are compared at the same twelve five-minute marks against the corrected solver using 5 s steps. Each number is the average absolute difference in stored water in m³. The final column compares the maximum of the twelve samples, which can miss a brief peak.

| Treatment | 300 s | 60 s | 15 s | 5 s | Peak error at 60 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Current time weighting | 140.40 | 33.97 | 11.76 | Reference | 41.21 |
| Fully implicit river | 107.45 | 43.58 | 19.31 | 7.99 | 70.25 |
| Match the predicted mean at midstep | 119.34 | 33.82 | 11.75 | 4.30 | 59.29 |

Using the whole new discharge instead of a 60% new and 40% previous mixture helped at the longest step. Accounting for the previous discharge explicitly in the predictor also helped there. Both failed at one minute. In a deep basin driven directly by the stage, the explicit grid produced peak absolute end flows 8.41 and 24.17 times the ordinary values respectively. Storage alone would conceal this. The midstep calculation reduced one-minute storage error at the river junctions from 39.86 to 37.10 m³, while increasing it at the prescribed stages from 27.09 to 29.98 m³. Keep the existing time rule. Test smaller steps triggered by rapid changes against independent water levels and discharge. Shorter time steps here are numerical references, not observations.

## Reproduction

Run from the repository root. [Check the committed results](checks.py) with Python 3.11 or later. The full paired rebuild needs Rust, Git history containing the original network at 1194c3aae, and the matching source version in the checkout. The earlier network files at that commit were still unchanged immediately before the repair. Both cases use the same grid including the earlier entrance repair.

```sh
D=tools/validation/delta_flood_return_20261230
python -I "$D/checks.py"
scratch=$(mktemp -d)
python -I "$D/reproduce.py" "$scratch"
python -I "$D/checks.py" "$scratch"
cargo test --locked -p fdmr-math a_drying_basin_only_returns_the_water_it_delivers
```

The [driver](driver.rs) compiles directly with the native modules. The [reproduction script](reproduce.py) makes the variants only in temporary copies. [Hashes](sources.json) identify the assembled source files. [Opening balances](balance.json), [timing runs](timing.json) and [summaries](summary.json) preserve both failures and controls. No field data or reserved windows enter either test.
