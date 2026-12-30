# Keep the display out of the spill calculation

The [registered test](rng.md) held the water and physical step sequence fixed. Every visible dot is a marker with no mass. A spill parcel carries a share of the released mass. Drawing more markers cannot change where any parcel goes in a repeated, identically seeded run.

Before the change, pausing at 120 seconds and letting the dots drift changed 392 of the 1,025 final parcel records at a fork, even with exactly the same 32 markers at the start. In a pool it changed 305 of 1,024 records. The physical clock did not advance during this animation. After separating the random draws, all 15 comparisons matched the version without dots. The markers still moved.

## Setups

The [regression](../../../crates/fdmr-compute/src/network/animation.rs) uses constant flows, a 1 kg release split equally over 1,024 parcels, and physical calls ending at seconds 120 and 420.

* **Split** uses seed 7 and a 40 m³/s inflow split into 30 and 10 m³/s. Each branch is 1 km long. A cut at 95% of the smaller branch permits a visual handoff. A further 0.5 kg arrives as a single physical parcel at the junction at second 120. Dispersion is zero.
* **Spread** repeats that trial at 2 m²/s dispersion. Moving a parcel within the same channel counts as a change.
* **Pool** uses seed 9, 300 m³ held steady by 1 m³/s of inflow and the same export, a closed connecting link and no additional spill. At 420 seconds the expected remaining fraction from continuous complete mixing is exp(−420/300), about 24.66%. This is a repeatability check. A finite sample of parcels varies around that expectation.

Each setup compares no markers against 32 and 1,024 markers, another 32-marker run with 15 frozen 60-second visual steps, the same with the tidal average selected, and a 32-marker run taking a marker at a junction and, on the fork, at the cut. A separate plain 32-marker repeat isolates extra movement, display density and handoffs. The tidal setting exercises the alternate code path on constant water. The trial does not test tidal filter accuracy.

## Reading the results

The [receipt](result.json) shows differences from no markers and from the 32-marker plain run. Each difference counts an ordered parcel whose final location, fate or mass changed. The per-run test compares the entire physical balance and probes two integer draws and one normal draw from a copy of the final physical generator. The mass balance reconciled exactly in every run, including the failures. The problem was that different amounts of that conserved mass ended up in different places.

No-marker control counts are parcels ending in channel 1 at the fork, or still in the pool. Counts, water mass and subsequent random draws matched the earlier engine in all three controls. Across display variants the earlier pool retained 23.05% to 24.71%. All corrected versions retained 242 of 1,024 parcels, or 23.63%, identical to the no-marker control. This trial does not identify a systematic concentration bias or a change in field error.

The network keeps its original physical generator. A second generator seeded by a fixed offset via XOR serves markers during seeding, movement, renewal and incoming handoffs. Both use the same routing calculations. A zero dispersion coefficient cannot identify a marker because physical parcels can also have zero dispersion. Existing geographic pool drift keeps its own generator.

## Replay

Run from the project root with cached dependencies. The receipt used rustc 1.100.1. The invariant is equality within a build. Exact historical probe values can depend on the floating-point environment.

```sh
d=tools/validation/delta_parcel_rng_20261230
work=$(mktemp -d)
RUST_TEST_THREADS=1 cargo test --locked --offline --release -p fdmr-compute --lib network::animation:: -- --nocapture >"$work/after.log" 2>&1
python "$d/verify.py" --after "$work/after.log"
RUST_TEST_THREADS=1 cargo test --locked --offline --release -p fdmr-compute --lib network::
cargo clippy --locked --offline -p fdmr-compute --all-targets --no-deps -- -D warnings
```

For the earlier run use a separate disposable source copy at revision `e5bba70e6a377b2476980e8db70cbaa292af2289`. Copy only the new test `animation.rs` into its network directory. In that copy of `network/mod.rs` insert `#[cfg(test)] mod animation;` immediately before `mod backward;` and expose the test fixture as `pub(super) fn split()`. Run the same focused test there with output under `"$work/before.log"`. Expect 15 failed comparisons in its single assertion. From the corrected source run `python "$d/verify.py" --before "$work/before.log" --after "$work/after.log"`. Running the verifier without arguments checks the stored comparison table.

These are synthetic network tests in native code. They do not cover other solvers, changed physical step schedules or a deployed browser.
