# Reproduce the four waterway studies

The source before these experiments was [ff65dbf7](https://github.com/TripoFisch/FischerDeltaModelReturns/commit/ff65dbf725efdc0de619ea33758be256a3dae82b). This work uses the six earlier development starts in 2026. No reserved season entered the study. The November 19 run ends after 332 hours. The other five cover 336 hours. No measurement was filled in to finish day 14. These are retrospective comparisons. The archived river inputs may contain information unavailable to a forecaster.

## Required inputs

Use a disposable research copy and the [earlier setup](../bay_hybrid_20261228/reproduce.md). Use the compiled Sturgeon 2.1.3 extension, the [reach environment](../bay_reaches_20261229/reproduce.md) and the [original observation archives](../bay_reaches_20261229/forecasts-guide.md). Preserve the parameter and input checksums. Set `ROOT`, `VAL`, `FR`, `TR`, `HY`, `BAY`, `SCR`, `POOL` and `RESEARCH` as in those instructions. Here `BAY` refers to the previous bay_reaches_20261229 directory and `HY` to bay_hybrid_20261228. Set the thread count to one per worker. Use Python 3.13, NumPy 2.5.5, SciPy 1.18.1, pandas 2.3.3, pyproj 3.8.0 and Shapely 2.2.0. Place the disposable hybrid extension first in PYTHONPATH after rebuilding the six upstream inputs.

The historical packages and intermediate binary inputs are separate from the notebook. Recreate the six starts under `$RESEARCH/hypothesis/<case>` using `additional.prepare` for aug19 and oct18, and the earlier `make_fields.py` for sep03, oct03, nov02 and nov19. The last date uses the November 19 package. All 28 upstream cache files, including all six complete histories, matched their previously recorded digests in this run. Use only regenerated, verified inputs. The [case inventory](case-inputs.json) records the expected hashes. Use the two prior geometry inputs and the original discharge collection under `$SCR/discharge`. Raw instrument corrections, including late reports, can change an archive. Never combine later downloads with the frozen input receipt.

Copy the study Python files into a new empty working directory, preserving the earlier checkout separately. Copy `rigter.py`, `momentum.py` and `departure_build.py` from the preceding reach study alongside them, and copy its `momentum.cpp.txt` to `momentum.cpp`. Keep the 105 flume water arrays and the verified [Daniëls thesis](https://repository.tudelft.nl/file/File_2aa49ae9-355d-4a69-95ea-150ffdabcd8d#page=110) under `SCR`. Regenerate the prescribed flow arrays following [the flume instructions](../bay_reaches_20261229/tidal-mechanisms.md) if needed. An available C++17 compiler is required. Use an empty run folder for every repeat.

```sh
python -B memory_run.py 3
python -B reversal.py 6
python -B port_source.py
python -B fill_flow.py aug19 sep03 oct03 oct18 nov02 nov19
python -B fill_flow.py score
python -B front_point.py
python -B regional_scores.py points
python -B slow_front.py
python -B regional_scores.py levels
python -B front_bounds.py
python -B regional_scores.py bounds
for c in aug19 sep03 oct03 oct18 nov02 nov19
do
    python -B port_exchange.py "$c"
    python -B port_throat.py "$c"
done
python -B regional_scores.py physical
python -B regional_scores.py throat
python -B run_audit.py
```

The first flow calculation reconstructs the previous unmodified and corrected forecasts and checks each against its stored hash before scoring. The two storage time scales are one and six hours. The throughflow and its slope are projected out of each new signal before fitting. This keeps the competing signals from receiving credit for the same tidal adjustment. The actual and predicted turns use the same direction and a 90-minute allowance without crossing missing observations. This applies to the extended hydraulic runs. See the [short forecast study](../bay_grant_followup_20261229/README.md) for the separate onset test.

## Read the results

* The [salt evidence](source-receipts.json) identifies each original archive. The comparison uses the unchanged conductivity measurements, expressed in µS/cm. The six full station sets contain 43 locations, with at least 24 common readings required in a window. The five-site comparison omits Port Chicago and Prisoners Point because of uncertain positions. Emmaton remains separate in both competitor sets. Competitor observations are checked against the matched archive at the same timestamps. The controls in this folder use the earlier margin field. This differs from the later experimental calculation that averaged 431.81 µS/cm and the station estimate that gave 424.57. The earlier ramp results are also retained in the station files.
* The independent [station letter](https://www.waterboards.ca.gov/waterrights/water_issues/programs/compliance_monitoring/sacramento_sanjoaquin/docs/2019/zasso_reiker_ltr03132019.pdf) documents the Port Chicago relocation. Use the [station register](../bay_hybrid_20261228/west_field.md) for the measured and compliance locations. [USGS observations in Suisun Bay](https://pubs.usgs.gov/wri/wri014086/wrir01-4086.pdf#page=27) motivate separating tidal advection from slowly varying salinity. Those earlier field observations do not specify the depths or exchange rates in this study.
* The physical cases use the same network, water and initial salt for every treatment. The added exchange moves equal volumes past one another. For a paired jump, the salt mass gained at one end equals the loss at the other. The assumed haline slope and 5 or 10 m depths are sensitivity choices. They need a field check. We verify the original output at 43 sites every 15 minutes and sample the mapped position separately. The physical calculation sees no future gauge measurements. Its prescribed historical flow and boundary conditions are still reconstructed. Equal total salt alone cannot validate a route.
* The `points`, `levels` and `bounds` estimates change the predicted sensor reading only. They include previously measured local information. A method ending in `blind` restores the eight excluded sensors to the reference field. The scoring program also reports alternate meter scales and a one-day reporting gap. For the local estimates, adjusted counts mean that an estimate could be formed. A conservative update can still be zero.
* For the [laboratory checks](memory-aggregate.csv), 6 is the earlier density response, 10 transports the layer velocity, 14 retains the earlier turbulence limiter, 15 includes turbulent velocity at low shear and 16 extends the strong interface to adjacent layers. Positive `dmax` in the per-trial table means excessive upstream penetration in metres. Summary errors are absolute distances in prototype kilometres. The incoming water signal is fixed. No arm fits the measurements.
* The [bed-current trials](reversal-overview.csv) extend variant 14. The source check reruns one case from each of 6, 10 and 14 on each grid. Variant 17 uses the accepted bottom velocity as the speed driving turbulence, 18 uses quadratic drag with the previous speed and the new signed velocity, and 19 combines them. The flow signal and salt boundaries stay fixed. Treat the bulk Chézy value as an experiment in sensitivity. The flume data used here do not give a local bottom drag coefficient.
* Use the [summary](run-audit.csv) for paired error counts and first-two versus later-four sensitivity. The two groups are development dates. `harm` counts repeated windows including the entire period, the two weeks and shorter bands. It is not a count of independent stations. Method-specific CSVs give full data. Digests of simulated arrays and result tables provide checks on replay. Do not use the scoring output to adjust the same forecast retrospectively.

The [Sherman Lake](../bay_sherman_followup_20261229/reproduce.md), [Grant Line](../bay_grant_followup_20261229/reproduce.md) and [Discovery Bay](../../../docs/lab-notebook/entries/discovery-followup-memory-20261229.json) experiments have their own independent input instructions, support and decisions.
