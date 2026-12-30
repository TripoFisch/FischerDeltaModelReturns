# The water assigned to a dry opening must reach the basin

**The river could assign water to a floodplain and the floodplain could accept none of it.** In a controlled dry start, the semi-implicit pressure step predicted 0.438 m³ entering over a second. Replaying that same discharge as a river transfer delivered zero. With the correction the basin received the full 0.438 m³. This fixes accounting at plain openings. The size of any effect at New Hope remains unknown.

## 1. Test the hydrodynamics directly

The [original flume study](../delta_flood_field_20261230/README.md) implemented a reduced form of the two staggered schemes. Here we compile the actual [Rust grid](../../../crates/fdmr-math/src/shallow2d.rs) and call its water step. The clear-water observations are from [Vosoughi and coauthors, 2021, version 3](https://doi.org/10.17632/64sy6w5vkz.3), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [source receipts and geometry](../delta_flood_field_20261230/design.md). We convert the reported levels to water depths and linearly interpolate the simulated surface to instrument positions. We keep 17 locations at 15 times for each of three beds, 765 matches. The three positions closest to the crest may be obstructed. All 900 points also enter the secondary score.

The [native comparison](delta-flood-native.md) uses one row of square cells, scaling volume to the 0.30 m width. We also rotate the flume north and run it three cells wide. These are uniform-width checks. The experiments have no lateral inflows. We request outward discharge equal to the adjacent downstream speed times wet area, disallowing inflow. The depth threshold in the original solver occasionally withheld as much as 0.00000558 m³ cumulatively in a run. Counting the actual flux still gave conservation to roundoff within the flume.

| Average absolute error, mm | Flat | 45 mm obstacle | 75 mm obstacle |
| --- | ---: | ---: | ---: |
| Original native explicit | 15.64 | 21.98 | 23.71 |
| Original native semi-implicit | 13.94 | 19.99 | 21.98 |
| Earlier conservative calculation | 9.34 | 17.61 | 19.68 |
| Native semi-implicit sampled peak | 24.34 | 20.66 | 25.34 |
| Earlier conservative sampled peak | 13.79 | 23.98 | 26.32 |

Across 48 [original runs](bench.json), the independent reduction and the native step agreed to within 0.0045 mm in mean depth error, with identical counts of wrong wet labels and the same first wet sample error. Rotating or widening the grid changed sampled depths by less than 0.001 mm. With the 10 mm grid, the semi-implicit solver averaged 0.594 s error in the first sampled wet time. The earlier conservative calculation gave 0.123 s and worse peaks at both obstacles. Retain the comparison. No momentum scheme was replaced.

## 2. Test the interface between river and floodplain

The [river coupling](../../../crates/fdmr-math/src/saint_venant/flooded.rs) first predicts a flow by applying a water level to the basin. Once the network agrees on a discharge, the basin applies that discharge. The earlier implementation treated any face with less than 10 mm of water as unable to receive even an agreed flow. The river could lose water that never appeared in storage. A shallow face could also miss a prescribed withdrawal even when enough water was present.

The [controlled experiment](delta-flood-flux.md) uses two 10 m square cells. It includes fixed discharges, stage predictions, replayed transfers, limited withdrawals, banks, and wet and dry starts in both solvers. These are interface checks. The separate [network regression](../../../crates/fdmr-math/src/saint_venant/tests.rs) exercises the actual flooded element's prediction and advance with a fixed river level. It failed on the original code and passed after the repair.

| Initial depths | Transfer discrepancies before | After |
| --- | ---: | ---: |
| Dry | 12 | 0 |
| 5 mm | 18 | 0 |
| 5 and 20 mm | 16 | 0 |
| 300 mm | 0 | 0 |

Of 100 [paired checks](transfers.json), 46 originally missed by more than 0.00000001 m³. In a one-second test at 0.05 m³/s, the mixed opening originally took 0.04 m³. The missing fifth was the shallow face's share. The corrected fluxes matched expected amounts within 1.5 × 10⁻¹⁴ m³. No water could be withdrawn from a dry cell. Bank and stage controls preserved their delivered volumes.

The fix gives prescribed flow directly to the face ledger. A wet opening shares it by depth, including shallow water. If the opening is dry, positive discharge starts on its lowest faces. The minimum depth still bounds the velocity calculation and limits pressure-driven motion. Outflow remains limited to what a cell holds. The lowest-face rule is a physical assumption about where water first enters. It makes no claim to resolve the subgrid path. A prescribed withdrawal exceeding the whole available volume still requires the river coupling to reconcile its demand.

In the [repeated flume trials](corrected.json), the largest change in mean depth error from this correction was under 0.005 mm. No wet label error count or mean arrival error changed. The maximum water imbalance was below 1.3 × 10⁻¹⁵ m³. We also carried a synthetic dye from the upstream half of the original reservoir over the delivered face volumes. Dye balance stayed within 7 × 10⁻¹⁶ m³ of equivalent source water. This last calculation tests the face ledger independently of the operational substance transport implementation.

## Reproduction

From the repository root, read the evidence without native dependencies using `python -I tools/validation/delta_flood_native_20261230/checks.py`. For full numerical reproduction use the matched water.docx, files.json and apparatus.pdf from the [earlier measurements](../delta_flood_field_20261230/README.md). The earlier scripts pin the original module. Use their archived revision for exact historical reproduction. The following paired run validates the old module hash separately while compiling the corrected file from the worktree. It requires Python, NumPy, SciPy, pypdf and rustc. Use a fresh scratch directory OUT and a copy CACHE of the earlier inputs.

```sh
D=tools/validation/delta_flood_native_20261230
export PYTHONPATH="$PWD/tools/validation/delta_flood_field_20261230"
git cat-file blob 1e370299573e0d4b6c21936772104b9acbecbff1 > "$OUT/original.rs"
python "$D/reproduce.py" "$CACHE" "$OUT/original.rs" "$OUT"
for file in bench transfers corrected
do
    cmp "$D/$file.json" "$OUT/$file.json"
done
cargo test --locked -p fdmr-math
cargo test --locked -p fdmr-math --all-features
```

The blob is also the shallow2d.rs file from Sturgeon 2.1.4. Use that file if repository history is unavailable. The Rust module's original and repaired SHA-256 digests are recorded with the results. Do not compile untrusted source files. Tested on the research guest with rustc 1.100.1. The regular suite passed 146 tests. With all features enabled, 205 passed and three were ignored by the suite.
