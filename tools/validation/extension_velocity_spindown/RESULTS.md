# Velocity anomaly spin-down in 2-14 day harmonic-wind extension (#236, #267)

Strictly causal rolling-origin hindcast audit across **723,714 held-out Days 3-9 velocity pairs**
(`570,439` coastal HF-radar pairs across `838` cells and `153,275` Bay/Gate pairs across `207` cells).

## Physical mechanism

In `fdmr_plugins.fvcom.extend`, carrying the 72-hour mean non-tidal offset (`extend.anomaly`) unchanged
for `level` preserves real multi-week seasonal steric sea-level stands (~0.3 m), but carrying transient
3-day subtidal velocity residuals (`u`, `v`) unchanged freezes short-lived coastal and outer-Gate eddies
into Days 3-14. Relaxing `u, v` offsets at each region's existing Csanady (1982) linear bottom-friction
slab timescale `memory_h = 12.0 h` (`extend.carry_anomaly(..., velocity_decay_h=fit.memory_h)`) introduces
zero free tuning parameters.

## Held-out rolling-origin Days 3-9 results (leads 49-216 h)

| Domain | Policy | Days 3-9 RMSE (m/s) | Skill gain vs static | Cells improved | Cells harmed | Worst cell harm (m/s) |
|---|---|---:|---:|---:|---:|---:|
| Coast (`570,439` pairs) | `static_hold_inf` | 0.32794 | +0.00% | 0/838 (0.0%) | 0 | +0.00000 |
| Coast (`570,439` pairs) | `tau_72h` | 0.31774 | +3.11% | 596/838 (71.1%) | 242 | +0.07547 |
| Coast (`570,439` pairs) | `tau_24h` | 0.31384 | +4.30% | 601/838 (71.7%) | 237 | +0.10913 |
| Coast (`570,439` pairs) | `tau_12h` | 0.31314 | +4.51% | 604/838 (72.1%) | 234 | +0.11387 |
| Coast (`570,439` pairs) | `tau_6h` | 0.31308 | +4.53% | 604/838 (72.1%) | 234 | +0.11421 |
| Bay & Gate (`153,275` pairs) | `static_hold_inf` | 0.22123 | +0.00% | 0/207 (0.0%) | 0 | +0.00000 |
| Bay & Gate (`153,275` pairs) | `tau_72h` | 0.21545 | +2.61% | 168/207 (81.2%) | 39 | +0.01503 |
| Bay & Gate (`153,275` pairs) | `tau_24h` | 0.21357 | +3.46% | 161/207 (77.8%) | 46 | +0.02118 |
| Bay & Gate (`153,275` pairs) | `tau_12h` | 0.21332 | +3.58% | 161/207 (77.8%) | 46 | +0.02205 |
| Bay & Gate (`153,275` pairs) | `tau_6h` | 0.21330 | +3.58% | 161/207 (77.8%) | 46 | +0.02212 |

## Per-subregion held-out disclosure at `tau_12h` (`memory_h = 12.0 h`)

| Subregion | Static hold RMSE (m/s) | `tau_12h` RMSE (m/s) | Gain (%) | Cells improved | Cells harmed | Worst harm (m/s) |
|---|---:|---:|---:|---:|---:|---:|
| `Bay_Inside_Gate` | 0.17852 | 0.17601 | +1.41% | 28/32 | 4 | +0.00339 |
| `Marin_Bonita_Nearshore` | 0.24847 | 0.24420 | +1.72% | 4/5 | 1 | +0.00087 |
| `SF_Bar_Outer_Gate` | 0.22807 | 0.21917 | +3.90% | 129/170 | 41 | +0.02205 |
| `Farallon_Outer_Shelf` | 0.34586 | 0.33851 | +2.12% | 428/659 | 231 | +0.11387 |
| `Southern_Shelf_Montara` | 0.25864 | 0.20589 | +20.40% | 176/179 | 3 | +0.01130 |
