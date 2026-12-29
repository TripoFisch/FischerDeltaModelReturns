# Source tagging on unchanged Delta flows

The earlier [two-gauge experiment](../bay_supply_transfer_20261229/reproduce.md) found a persistent conductivity error at Bacon Island. At Hood, many readings got worse even when the average error looked slightly better. This follow-up asks what can actually arrive from the rivers and island drains.

## Evidence and limits

The research checkout for these records is c7528f391d6f34355248e2d72a330c2e25ad8f4c. The water and concentration driver use the previously generated development restarts and the Sturgeon 2.1.3 runtime. The receipts identify each water history, startup state and package separately. Native histories contain private inputs. They are not shipped with these public results. The field data and controls come from the [six-case research protocol](../bay_reaches_20261229/reproduce.md). These are reconstructed histories and some use later boundary data. They cannot establish issued forecast skill.

An incoming water label of one means all water from that source was marked. Starting from zero, advect and disperse those labels through the native concentration driver without changing water. Report a mean across the available 15-minute model samples within each time interval. These are modeled tag concentrations at the sampling positions, without applying a measurement availability mask. A tag of 0.01 indicates about 1% response to unit water from that source. It does not imply that 1% of the salt came from there. Independent runs of a nonlinear transport scheme need not sum exactly. The difference between the all-input tag and the sum of separate tags is reported explicitly when all groups are present. Do not renormalize the groups or assign any difference to the marsh.

- `sac` and `vernalis` tag the Sacramento and San Joaquin inflow records separately.
- `drains` marks positive water from the named `dicu_drain_` sources. The two special boundary records at nodes 150 and 151 are excluded. The concentrations associated with those drains are prescribed rather than observations of every drain.
- `ocean` marks the stage boundary in the model. The water entering there can include water that has passed out before. This label is not an estimate of oceanic salinity.
- `remainder` marks other external flow records, including the two special boundary records. This group can include inputs without a prescribed nonzero salt concentration.
- `incoming` marks every external inflow and the stage boundary together. One minus that result is a diagnostic of retained initial water, with small numerical error possible. It cannot identify where that water originated before the simulation.
- The separate week-before-launch tests mark only the preceding seven days. The two rivers are combined in this test. Incoming labels are switched off at issue. The marker can still move and disperse while the observation window unfolds.

For the loading test use the original guarded initial conductivity. Keep all water rates and all competing sources. Suppress one source concentration at a time after issue. These are deliberately extreme tests. Native salt budgets and direct output hashes are retained. A positive original bias means the model was too salty. Shift means perturbed minus original modeled concentration on the same observations. The experiment isolates concentration rather than freshwater flow or tide timing. A test involving an actual flow change would also require recomputing the hydraulics.

The six launch dates in 2026 were August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC. The first five cover 336 h and the last 332 h. Day 14 on November 19 consequently has 20 h. No held readings are added to the initial field. The public comparison uses 43 possible stations, eight excluded from the earlier initialization, and at least 24 accepted readings in each scored window. A station and start count once in a regional average. The paired QUAL support uses only the three previously released development comparisons, including the already published October 18 results. No new reserved intervals were opened. Contrasts with holding in the regional and paired tables are separate. In aligned rows the reference field named `hold` contains QUAL for consistency with the common scoring function. Do not count an unscored pair as a tie.

## Recheck the public tables

Use Python 3.11 or later, with assertions enabled, in a disposable copy of this folder. Use the same relative folder layout in tools/validation, or set VAL to its absolute path. The regional checks require only the two published comparison files `bay_montezuma_20261229/discovery-transfer-regional.json` and `bay_montezuma_20261229/discovery-transfer-competitor.json`. The command recreates the summary tables from the compact records, checks budgets and verifies the original hashes. It does not invoke the private solver.

```sh
python -B verify.py
```

The individual November 2 evidence files provide a compact first example. The full record tables contain the same rows for that case and all other completed tests. Station codes OBI, MDM and SRH stand for Old River at Bacon Island, Middle River at Middle River and Sacramento River at Hood. The summaries retain every adverse comparison with its actual error. Overlapping lead windows can count the same measurements several times.

## Recreate the native experiment

Use trusted histories generated locally from the earlier research protocol. Never load an arbitrary downloaded Python cache. Keep the earlier checkout and native packages read-only. Use a writable copy of just this experiment for scratch and the five scripts. In addition to the earlier protocol's environment, set VAL, ROOT, TR, BAY, RESEARCH and SCR, with SCR the working folder. Use the previously pinned PYTHONPATH for the Bay research helpers and installed native runtime. The scripts import those helpers rather than vendoring the private runtime. Run from the writable folder. Limit each worker to one thread.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
for c in nov02 oct03 nov19 sep03 oct18 aug19
do
    python -B source_tag.py sac,vernalis,drains,incoming "$c"
    python -B knockout.py "$c" control drains vernalis sac
done
for c in nov02 oct03 nov19 sep03 oct18 aug19
do
    python -B source_tag.py ocean,remainder "$c"
done
for c in nov02 oct03
do
    python -B pulse.py drains "$c"
    python -B pulse.py rivers "$c"
done
python -B summarize.py loading water
python -B verify.py
```

The control must reproduce every archived conductivity time and value before a score is claimed. The solver uses a 300-second step. Monitoring outputs are sampled every third step. Every source-tag run uses zero tracer as its starting concentration and the original station operator. The loading trials use independent copies of the same guarded restart. Water balance is inherited unchanged from the monitored trajectories. For concentration budget diagnostics we divide the absolute unaccounted amount by the larger of starting inventory, incoming amount or one. Only nonnegative finite sampled series with a residual smaller than one part in a million pass. Small differences in the combined water labels do not measure salt mass loss.
