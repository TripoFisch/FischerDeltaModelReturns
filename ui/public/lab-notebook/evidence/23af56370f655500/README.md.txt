# When a missing day moved a tracer

A pool can have valid measurements before and after a missing interval. The water it passed during that gap is unknown. In a controlled network, the map already suppressed the missing volume but the parcel calculation still drained **2,608 out of 4,096 parcels** in one minute of missing data. The same failure appeared in reverse when estimating where water came from.

A second problem depended on which files happened to be in memory. An older file lacking sediment or pool temperature could hide valid readings in the current file. Evicting the old file made the values appear without any change to the water or time shown.

## What changed

The [routing design](routing.md) and [field design](fields.md) preceded the reproductions. The [synthetic network](../../../crates/fdmr-compute/src/network/gaps.rs) has one channel, a pool of 60 m³ and a discharge of 1 m³/s. Each file has two rows on a 900 s grid. The next file starts at 1,800 s in the continuous control and at 2,700 s in the missing-file comparison. Only the node or link file is gapped in the routing checks. Channel data remain available.

For the continuous control a well-mixed pool retains exp(−1) of a pulse after 60 s, about 36.79%. The experiment follows 4,096 equal-mass parcels with a fixed seed. The grid resolution, random generator, discharge and parcel count were identical before and after.

| Test | Earlier engine | Corrected engine |
| --- | ---: | ---: |
| Continuous discharges, direct or by link | 36.33% retained | 36.33% retained |
| Missing node interval, direct export | 36.33% | 100% |
| Missing link interval, transfer through a junction | 36.33% | 100% |
| Missing interval while tracing a source backward | 36.33% | 100% |
| 40 supported seconds in a 60 s move, either side of the gap | 36.33% | 51.83% |
| Control run stopped after 40 supported seconds | 51.83% | 51.83% |

The [day reader](../../../crates/fdmr-compute/src/series.rs) locates the first boundary of missing support in either direction. The [forward](../../../crates/fdmr-compute/src/network/mod.rs) and [backward](../../../crates/fdmr-compute/src/network/backward.rs) parcel clocks stop there and process the remainder separately. Adjacent files do not split an ordinary step. The [routing calculation](../../../crates/fdmr-compute/src/network/routing.rs) omits unsupported transfers. A missing link does not stop a separately recorded withdrawal. A missing node interval leaves the independent channel motion active. Holding a passive tracer through missing exchange is a bookkeeping choice. It does not establish that the real flow was zero.

## Water-quality display

The network reads optional fields from the file at the requested time. An available quality field still takes precedence over a hydraulic field with the same name. A missing sample within the quality field stays missing. Valid channel sediment read 16 and interpolated to 18, and pool temperature interpolated to 10, with or without an older file lacking the field.

Eight of ten initial cases failed before the corrections. All ten then passed. An extended check found a remaining case. At time 1,350 s a quality file ending at 900 s and another starting at 2,700 s still produced 15 from values 5 and 25. The final network display requires actual adjacent support as well. Both 1,350 and 2,250 s now return missing and the 2,700 s sample returns 25. All 18 focused cases passed. [The receipt](result.json) preserves all four stages including the failed candidate.

These changes apply to the compute library's network paths. They do not replace the legacy interpolation API elsewhere, infer absent measurements, quantify a change in forecast skill or prove that a deployed browser already includes the correction. Sub-minute flow reversals, nonuniform pool mixing, missing records inside otherwise valid rows, tidal filtering across gaps and the numerical treatment of channel-only time gaps remain separate issues. No real forecast or protected validation record was used.

## Reproduction

Run from the project root with cached Cargo dependencies. The original environment used Cargo 1.100.1. Set the Cargo target directory outside the repository if required. Disable concurrent test output so diagnostic lines remain attributable to their tests.

```bash
export RUST_TEST_THREADS=1
D=tools/validation/delta_gap_checks_20261230
LOG=$(mktemp)
cargo test --locked --offline -p fdmr-compute --lib network::gaps:: -- --nocapture > "$LOG" 2>&1
python "$D/verify.py" "$LOG"
cargo clippy --locked --offline -p fdmr-compute --all-targets --no-deps -- -D warnings
cargo test --locked --offline --release -p fdmr-compute
```

For the original failure, use a separate disposable copy at commit `f3ad3be56097c5abd658e4a649dd38f228287645`. Add the first ten tests and their fixtures from the current network test file, stopping just before the test attribute for `boundary_times_are_support_limits_in_both_directions`. Put these in `network/gaps.rs` and register `#[cfg(test)] mod gaps;` in the network module. Repeat the focused command. The initial ten cases are independent of the new helper API.

The first unoptimized broad run reached its 150 s job budget during a separate river mixing test. The complete library was checked in release mode. The [verification script](verify.py) compares stored counts, source digests and the optional focused test rerun. Exact counts use this fixed seed and build environment. The statistical check in Rust allows finite-sample variation.
