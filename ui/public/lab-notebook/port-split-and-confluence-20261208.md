# Split-dispersion outflow-port minmod and density-braked parallel-lane mixing

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/port-split-and-confluence-20261208.html) · Bay and coastal interfaces · 2026-12-08 · completed

Reserving diffusive exchange volume V_adv = V - (e_L + e_R) with an IEEE-754 128-ULP outflow-port margin keeps second-order minmod active under positive dispersion (-39.2% to -42.6% L2 error; 423/423 coupled Gate runs passing), while Munk-Anderson Richardson damping across parallel lanes stretches high-Ri confluence mixing 777x-3,327x.

## Question

Can conservative swept-volume minmod stay active under positive horizontal dispersion and at outflow ports without Picard boundary stalls, and can two coupled parallel lane blocks capture density-braked refusal to mix without a 3D mesh?

## Method

Reserve symmetric diffusive exchange volumes e_L + e_R before reconstructing advective donor strips on V_adv = V - (e_L + e_R), and clamp outflow-port half-slopes by 1 - 128 * EPSILON.

Audit 24 prescribed-carrier cases and 423 coupled stratified Gate runs (47 cases x 3 schemes x {0, 8, 25} m dispersion, 34,665,840 budget checks), retaining the pre-ULP Picard stall failure.

Couple two parallel layered blocks via EOS-80+SSC reduced gravity, Munk-Anderson Ri damping, and water-neutral lock-exchange underflow across 32 tidal-strait and 6 50-km confluence runs.

## Measured

At 8 m dispersion (where LimitedLinearMinmod falls back 100% to DonorCell), PortSplitMinmod reduces L2 error by 39.19%-42.57% with zero undershoot and 0.0 zero-dye velocity/salt drift.

Adding the 1 - 128 * EPSILON outflow-port margin cuts invalid_partition_fallback to 0 across all 282 candidate runs and resolves all 39/47 pre-ULP Picard stalls (423/423 pass).

Parallel-lane Munk-Anderson damping gives exact Ri = 0 identity, damps tidal-strait lateral mixing 777x-823x (dS = 1.86-3.87 psu), and stretches 50-km thermal+sediment confluence mixing 3,327.1x.

## Results

Opt-in PortSplitMinmod and Block::transverse_exchange / fdmr_math::confluence pass all conservation, positivity, and passivity checks while leaving DonorCell defaults untouched.

Mean 47-case coupled runtime is 39.65 s for PortSplitMinmod vs 32.53 s for DonorCell (+21.9% opt-in cost).

## Physics

Split-volume TVD advective-diffusive donor partitioning plus Munk-Anderson (1948) Richardson-damped Fischer transverse mixing and gravitational lock-exchange slumping.

## Prediction

Synthetic carrier, coupled stratified Gate, and analytical confluence regimes only; not yet scored against held-out field transects in a live regional cycle.

## Decision

Merge opt-in TransportScheme::PortSplitMinmod (#282) and parallel-lane confluence mixing (#279) with DonorCell remaining the production default.

## Limitations

Inflow open ports continue to use boundary donor concentrations; only outgoing port strips use interior upwind reconstruction.

Parallel-lane lock-exchange slumping transfers mass between top and bottom layers without solving full 3D transverse secondary-circulation momentum.

## Reproduction

Run `cargo test --release -p fdmr-math --features layered` and `pytest python/tests/test_confluence_and_port_split.py`.

Inspect `tools/validation/port_split_and_confluence/evidence/summary-compact.json` for both post-ULP and retained pre-ULP 423-case coupled matrices.

## Record history

- 2026-12-08 · Validated across 485 Experiment E1 v2 runs on fdmr-compute-32vcpu after catching and fixing the 1-ULP outflow-port rounding stall.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/port-split-and-confluence-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/port-split-and-confluence-20261208.json)
