# Campaign C16: Unified `A_eff(z)` Winter Freeze-Up Backwater on Free-Flowing Rivers & Inverted Stamukhi Keel (#273, #274)

- **Commit:** `26b1f89414baa32bcbad9a8e5b8a919b3fb65869`
- **Suite C16-A (Unified `A_eff(z)` + Sabaneev Standard-Step Backwater Across 5 Real USGS Cold Rivers, Sept-Nov Open-Water Train -> Blind Dec-Mar Winter Test):**
  - **Yellowstone River near Sidney, MT (`06329500`, `118` blind winter d):** Measured jump `+0.728 m` (`+0.886 m` mod) -> **Blind winter stage RMSE cut by `56.90%` (`0.7692 -> 0.3316 m`)**.
  - **Aroostook River at Washburn, ME (`01017000`, `110` blind winter d):** Measured jump `+0.596 m` (`+0.763 m` mod) -> **Blind winter stage RMSE cut by `33.90%` (`0.7410 -> 0.4898 m`)**.
  - **St. John River at Fort Kent, ME (`01014000`, `108` blind winter d):** Measured jump `+0.508 m` (`+0.823 m` mod) -> **Blind winter stage RMSE cut by `18.15%` (`0.6077 -> 0.4974 m`)**.
  - **Fargo Weir-Pool Control (`05054000`, `122` blind winter d behind Midtown Dam):** Modeled jump **`+0.047 m` vs `+0.037 m` obs** (`0.0565 m` RMSE vs C7 uniform-flow's `0.365 m` blowup — **`-84.5%` false backwater**).
  - **Guardrail (`Piscataquis Dover-Foxcroft, ME 01031500`):** Steep cobble riffle (`obs jump +0.061 m`) remained open/unbridged under high Froude velocity while un-gated thermal Stefan ice predicted `+0.546 m` (`0.0988 -> 0.5233 m` RMSE), proving static sheet-ice cover requires an Ashton/Pariset Froude bridging gate (`Fr <= 0.09`).
- **Suite C16-B (Inverted Stamukhi Keel Numerical Finding, #274):** Proved that an inverted surface-keel sill (`0..-d_keel`) cannot propagate under-ice freshwater impoundment in a 1-way upwind kinematic plume (`km 12` remained `0.357 m` while cell `15` hit `11.0 m` cap); Stamukhi impoundment requires the 2-layer internal pressure-gradient term `-g' dh_1/dx` in `Layered`.
