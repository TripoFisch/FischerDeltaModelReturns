# Split-dispersion/outflow-port `PortSplitMinmod` (#282) and density-braked parallel-lane mixing (#279)

Verified on `fdmr-compute-32vcpu` across **485 total runs** (`24` prescribed-carrier cases, `423` coupled stratified Gate cases audited across `34,665,840` independent budget checks, `32` tidal-strait 2-lane runs, and `6` 50-km river-confluence 2-lane runs). Production defaults (`TransportScheme::DonorCell`) remain unchanged.

## 1. `TransportScheme::PortSplitMinmod` (#282)

- **Mechanism:** Reserves symmetric diffusive exchange volumes `V_adv = V - (e_L + e_R)` before piecewise-linear `minmod` reconstruction (eliminating `LimitedLinearMinmod`'s 100% fallback when `dispersion > 0`) and extends upwind-bounded interior `minmod` to outflow port-adjacent cells.
- **Retained Pre-ULP Negative Finding & Fix:** In the initial 423-case run (`suite1b_pre_ulp_fix_aggregates`), un-margined `(2 * ci / v_adv) * (v_adv / 2)` rounded 1 ULP below `0` (`-1e-22`) on steep fronts, triggering `invalid_partition_fallback` jumps to `DonorCell` and stalling Picard boundary iteration on `39/47` coupled cases. Multiplying `max_half` by `1.0 - 128.0 * f64::EPSILON` reduced `invalid_partition_fallback` to **`0` across all 282 candidate runs** and passed **`423/423` coupled cases (`0` failures)**.
- **Prescribed-carrier accuracy (`dispersion = 8.0 m`):** Cuts $L_2$ error vs. fine reference by **42.47%** (`moving_water` uniform), **42.57%** (`moving_water` stretched), **41.84%** (`open_port_reversal` uniform; `-40.59%` port zone), and **39.19%** (`open_port_reversal` stretched), with zero undershoot and `0.0` zero-dye velocity/salt drift across all 45 passivity pairs.
- **Cost:** Mean 47-case coupled slice runtime is `39.65 s` (`PortSplitMinmod`) vs `32.53 s` (`DonorCell`) and `39.31 s` (`LimitedLinearMinmod` at `0 m`).

## 2. Density-braked parallel-lane transverse mixing (#279)

- **Mechanism:** `fdmr_math::confluence` and `Block::transverse_exchange` combine EOS-80 + suspended-sediment bulk density `rho(S, T, SSC)`, lateral bulk Richardson number `Ri = g' h / u_*^2`, Munk-Anderson damping `E_eff = E_t (1 + beta Ri)^(-n)` (`beta = 3.33, n = 1.5`), and optional water-neutral gravitational lock-exchange slumping (`lock_exchange_c`).
- **`Ri = 0` Identity & Conservation:** Isothermal uniform-density control yields exact `Ri = 0.0` and `E_eff / E_t = 1.0`, with water closure `<= 4.27e-4 m³`, salt closure `<= 1.27e-2 kg`, and dye closure `<= 5.12e-13 kg`.
- **High-`Ri` Lateral Refusal to Mix:**
  - **2-Lane Tidal Strait (`mean Ri = 1,350-2,009`):** Damps lateral exchange **777x-823x** (`spring_freshet` `Q_mix: 208.53 -> 0.297 m³/s`), sustaining `1.86-3.87 psu` lateral salinity contrast and `0.845-0.879` dye lane segregation with lock-exchange underflow active.
  - **50-km Warm/Clear vs Cool/Turbid River Confluence (`Ri = 68.46`):** Stretches mixing length **3,327.1x** (`E_eff: 0.62755 -> 0.000189 m²/s`), preserving `0.976` unmixed contrast (`0.865` with bottom underflow tilting) at `50 km` in `0.83 s` without a 3D mesh.
