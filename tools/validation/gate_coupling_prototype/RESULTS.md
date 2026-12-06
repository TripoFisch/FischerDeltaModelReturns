# Layered strait experiment: results and decision

The salt transport defect is repaired, and the finite-storage interface can now finish its original 31-case matrix with reciprocal water, salt and dye transfers. The new scalar-guess safeguard fixes one rejected density case while leaving all 36 previously completed original/refinement cases bitwise unchanged. Spatial transport accuracy remains unresolved; there is no new measured Golden Gate score.

## Concrete repairs

The legacy layered solver let advection and dispersion independently spend the same donor inventory, then clipped negative salt. A manufactured cell initially holding 100 PSU m³ exported 125 in a full-drain test and 140 through four outflows in a partial-drain test. The common donor budget now exports 100 in both, with zero unexplained residual. Water closes in both old and new versions. These are numerical controls, not estimates of the Bay's salt error.

The new dissolved tracer shares the corrected transport coefficients without influencing density. Each native port has one finite-column owner, and one accepted integrated transfer is applied with opposite signs. Separate gross layer exchanges retain counterflow even when net section discharge is small.

The first matrix correctly rejected the two-layer density case at 4,380 s: an intermediate guessed Bay dye concentration would withdraw 6.148e-12 kg from a dye-empty layer. The correction retracts only that infeasible scalar endpoint guess, restores the native starting state and reevaluates within the same iteration limit. Actual accepted transfers and inventories are never clipped. Water exhaustion, unchanged infeasible guesses, failed budgets and exhausted iteration still refuse and roll back.

## What ran

All jobs used isolated sources and a private native extension on compute, inside the 8-CPU/22-GiB research slice. Individual matrix jobs were capped at two CPUs, 7 GiB and zero swap, with one numerical thread. They changed no installed runtime or production field.

| Retained run | Cases completed | Independent checks | Meaning |
| --- | ---: | ---: | --- |
| b: original protocol | 30 / 31 | 1,499,296 | Original failure retained |
| c: first refinement | 6 / 6 | 608,239 | Smaller steps and grids; anomaly retained |
| f: finer coupling steps | 3 / 3 | 882,418 | Separate predeclared follow-up |
| g: smaller native Courant | 2 / 2 | 330,919 | Separate predeclared follow-up |
| d: original protocol with safeguard | 31 / 31 | 1,516,152 | Previously failed case now finishes |
| e: first refinement with safeguard | 6 / 6 | 608,245 | All old scientific arrays unchanged |

These are repeated synthetic controls, not independent field events. A passing accounting audit is separate from simulation completion and predictive accuracy. Native verification passed 15 optimized Rust tests and strict Clippy checks. Final compute runs passed 45 Python tests; the retained native/plugin check also passed 11 tests. Moving and reversal in-memory checkpoint continuations reproduce all final physical arrays exactly.

The independent final comparison checked 138,225,984 common array bytes: all 36 previously completed cases, old accepted metadata/summary fields and checkpoints are identical. The originally failed case retains its exact accepted prefix through 4,380 s, then completes with exactly one scalar-guess retraction recorded. The finer-grid anomaly is still present; the safeguard has not hidden it.

## Accuracy limits exposed by refinement

At the same 15 s coupling step and four layers, the same 100 kg release gives:

| Cell length | Final Bay dye | Final Gate dye | Final coastal dye |
| --- | ---: | ---: | ---: |
| 500 m | 12.0877 kg | 73.1526 kg | 13.8208 kg |
| 250 m | 4.6177 kg | 88.6049 kg | 6.4754 kg |
| 125 m | 0.9304 kg | 97.1401 kg | 1.8786 kg |

The physical release occupies the same central 1,000 m and top 10 m in every grid. The strong change is consistent with reduced artificial spreading under grid refinement, but does not isolate numerical diffusivity or establish spatial convergence. Coastal storage is not cumulative unique export. The explicit external top-layer withdrawal also removes some dye, so the three inventories need not sum to 100 kg at the endpoint.

At 125 m, native Courant 0.7 with a 30 s coupling step produces an anomalous response: maximum speed reaches 0.3160 m/s and final coastal dye 7.1914 kg. At 15 and 7.5 s, speed is about 0.1191 m/s and coastal dye about 1.8786–1.8787 kg. Halving Courant to 0.35 at 30 and 15 s gives about 1.8812–1.8813 kg. The original 60 s run also lies near those smaller-step endpoints. This nonmonotone sequence localizes a timestep interaction; it is not a proof of unconditional stability or a reason to discard the anomaly.

On 125 m cells, 15 versus 7.5 s has owner-dye RMS difference 0.0001297 kg at Courant 0.7; 30 versus 15 s gives 0.0002317 kg at Courant 0.35. Those differences are small compared with the multi-kilogram spatial effect. Tightening the original coupling tolerances tenfold changes any final owner dye inventory by at most 2.667e-5 kg, so looser interface convergence is not the dominant explanation for the coarse-grid spreading.

Depth matters, but four layers are not established as optimal. Final top-release coastal dye is nonmonotone over 1/2/4/8 layers. Moving the four-layer release to the bottom changes final coastal storage by +1.1299 kg; that includes differing external withdrawal and is not a pure depth-response estimate. Both releases remain passive dissolved material, without settling or surface windage. Same-face opposing-layer flows are retained; they do not represent north/south lateral circulation.

## Decision and next experiment

Retain the donor-budget correction, passive tracer API, strict interface accounting, rollback and bounded guess safeguard. Keep the Gate/coast replacement in research. Do not tune dispersion to make this plume look plausible.

Next, isolate the grid/timestep interaction with manufactured transport and internal-wave controls, and improve the spatial advection only if it preserves positivity, constant concentration and all owner budgets. Declare a stable refinement envelope before using it on real geometry. In parallel, freeze two actual Gate cuts, bathymetry and parent-cell removal/overlap maps using the separately inventoried historical fields. Then compare depth and lateral structure against the Gate ADCP observations with the already documented support limitations. A one-way historical diagnostic is an intermediate step; a true replacement still needs responsive regional Bay/coast hydraulics.

The public evidence retains every matrix, source archive, declaration, failed attempt, raw witness, independent analysis and execution receipt. `reproduce.py` reconstructs and audits it offline. `plot_results.py` draws the summary from those retained controls. The original and follow-up reports are separate so later results do not rewrite earlier conclusions.
