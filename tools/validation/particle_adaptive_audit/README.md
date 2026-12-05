# Solver performance and input-contract audit

This is the code audit **after** the bounded adaptive-particle science experiment in `../particle_adaptive_step/`. The science source and results remain frozen. Nothing here is evidence of better agreement with observed currents or dye concentrations, and the production stepping default stays legacy.

## Changes and measured behavior

The adaptive path previously repeated day/time and field searches for each of three triangle nodes and allocated a temporary transport vector. It now locates the time once for a batch of `u`, `v`, and level, and samples compensated transport directly into a fixed three-node array. Arithmetic order, temporal interpolation, finite/wet checks, tolerance, fallback, random draws and all physical clocks are unchanged. The sampling representation is local to a call; there is no persistent cache to invalidate. Manufactured adaptive tests moved into `mesh/adaptive/tests.rs` to keep production code readable.

The declared 12-run comparison used fresh frozen and optimized binaries, identical forcing and specs, and exact **whole JSONL output** equality. No coordinate, mass, visit, handoff or numerical counter was excluded. Identity and process resources were always separate receipts.

| Matched case | Frozen CPU seconds | Optimized CPU seconds | Speedup |
| --- | ---: | ---: | ---: |
| Richmond, 4,096 parcels, 336 h, 1 mm | 628.145325 | 204.463988 | 3.0722× |
| Chipps, 4,096 parcels, 336 h, 1 mm | 636.892691 | 209.680279 | 3.0374× |
| Richmond, same cloud, legacy | 29.682964 | 28.824524 | 1.0298× |

All twelve outputs match the original scientific records byte for byte. The three one-parcel restart windows cost roughly 0.05 CPU seconds including process setup: their small differences are not a robust microbenchmark. The optimized Richmond adaptive run still costs **7.09 times** the matched legacy run. This improves the feasibility of research, not the admission decision or forecast accuracy. Two dense cases at one seed are performance coverage, not a general speedup guarantee. Per-case elapsed time and RSS remain in `audit-summary.json` and the raw receipts.

## Two actual module-seam defects

1. **Failed first field loads poisoned later retries.** A day with the wrong number of elements was inserted before the receiving mesh/network validated its shape. The caller raised an error, but the retained day then made a valid retry fail. Required element counts now validate before insertion; invalid input leaves fields and caches intact. Mesh files are parsed once. Native regressions cover mesh hydro/quality and all four network loaders. The actual Python binding's failed-first/valid-retry example is retained before and after. River quality now classifies a wrong element count as a format error rather than `WrongReach`; valid inputs are unchanged.
2. **WASM silently truncated incomplete flat topology.** `as_chunks` discarded a trailing triangle index or edge index, and mismatched handoff IDs were accepted. The constructor now rejects those arities explicitly, matching the existing Python input contract. Valid constructor calls have the same JavaScript signature. Native helper tests and the actual generated WASM constructor cover a valid mesh and three malformed examples before and after.

The final contract source is separate from the performance snapshot. It also includes the parent audit's comment-only math documentation corrections. A fresh compiled final source repeats the original 120 h restart and full Richmond cloud, comparing every raw output byte again. These **two** checks are additional to the twelve performance runs and are not additional physical experiments.

The final native gate is 241 tests: 112 compute, 11 format, 117 math and 1 WASM, plus strict workspace Clippy and a wasm32 target check. A first final-source attempt passed native tests but failed a test-only Clippy rule about a type alias after a statement. That source, failed log and subsequent corrected attempt are retained.

## Audit coverage and limits

Review covered mesh advancement, geometry/wet support, storage clocks, network/river loading and handoffs, sampling, native/WASM/Python seams, and related math contracts. Whole-workspace tests and lint cover core, math, format and bindings. The review found a separate missing-EC-to-zero-salinity publication defect; the Python audit handles that at publication boundaries while preserving the native helper's legacy contract. The UI audit and browser measurements are separate work.

This is not a proof that arbitrary malformed topology is safe: the bounded repair checks flat-array arity; established geometry/index assumptions still apply. Legacy shoreline traversal still has its existing finite traversal guard without a dedicated public exhaustion counter. Adaptive local endpoint estimates are not global trajectory error bounds. Existing physical limitations include prescribed hydrodynamics, whole-outer-step fallback at unsupported boundary/wet events, and endpoint storage exchanges. The earlier science's mixed/nonmonotonic accuracy results, stronger fixed-step comparator and decision against default promotion all remain valid.

## Evidence and reproduction

`plan.json` precedes the performance outcomes. `contract-plan.json` records the bounded subsequent checks before their final valid-path outcomes. `evidence/compute-manifest.json` maps every retained raw member to an archive and SHA-256. Each archive is below the notebook's 8,000,000-byte limit. Three source stages are distinguishable: frozen science, optimization, and final input-contract repair. Failed attempts are retained; build caches are omitted. Executed scripts, exact source trees, compiled identities, hashes for all 105 forcing files, raw output/reference/spec files, resource receipts and actual binding binaries are retained.

To verify archives, exact output parity, source identities, binding receipts and performance arithmetic without network access:

```sh
python tools/validation/particle_adaptive_audit/reproduce.py /tmp/fdmr-adaptive-audit-check
```

The output directory must be new. This reproduces the published audit from retained records; it does not rerun hydrodynamics. Fresh native replay needs the separately retained, hashed environmental inputs on compute. `run_benchmark.py` and `run_final_contract.py` retain the precise build/run procedure. Compute services used `fdmr-research-hour.slice`, at most 4 CPU equivalents / 12 GiB for the twelve-run batch and 1 CPU / 4 GiB for final checks, zero swap, one build/numerical thread, a 2 GiB per-native-process address-space cap and 1,200-second case limit.

For actual binding behavior, `check_mesh_arity.mjs` can be run with either retained generated WASM directory and expectation `accepted` (before) or `rejected` (after). The matching Python helper can be run with retained Linux native libraries and a compatible Python ABI. The standard reproducer validates their frozen receipts and hashes; it does not silently execute native binaries. The WASM package used the official pinned `wasm-bindgen 0.2.130` binary after a locked release wasm32 build; no `wasm-opt` or production deployment was performed by this audit.
