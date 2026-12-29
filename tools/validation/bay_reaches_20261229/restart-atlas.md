# Salt inventory and tidal paths

These tests use the earlier launch histories, same water and measurements documented in [compound replay](compound-replay.md), [station support](western-replay.md) and [earlier location checks](check-cloud.md). Rebuild the earlier controls first. Include all modules used there in PYTHONPATH, including bay_montezuma_20261229 when checking the additional stations and the compiled hybrid library when running the tracer. The trial tag is the argument after the date. Every update is a salt analysis at launch. No station is consulted to nudge the later trajectory. Water is prescribed by the reconstructed channel solve. Nothing here validates as-issued boundary forecasts.

## Rebuilding the candidates

From this study directory, make the date list in chronological order. Do not use these experiments for protected years. In each group the first pass writes weights and digests. Keep the labelled observations outside this pass. Use private scratch for all simulation arrays. Repeated analysis of one case in multiple processes requires separate output names.

```bash
CASES="aug19 sep03 oct03 oct18 nov02 nov19"
run_group () {
  local study=$1 label=$2
  shift 2
  for c in $CASES; do python -B "$study.py" "$c" "$@"; done
  python -B region_review.py "$label" fixed "$@"
  python -B execution.py "$label" "$@"
  python -B new_stations.py "$label" "$@"
  python -B mud_error.py "$label" "$@"
  python -B compound_audit.py "$label" "$@"
  python -B western_scores.py "$label" "$label"
}
for script in safe regional admit passage; do
  for c in $CASES; do python -B "$script.py" "$c"; done
done
for trial in least sure short via; do
  run_group safe "stress" "$trial"{ref,up,low,swap,anti,fast,slow,map}
done
python -B repeated.py safe sure least short via
run_group regional reachstate anchored anchormed anchorhalf fluxunbound fluxshort fluxone fluxlong anchored_neutral fluxone_neutral
run_group regional priorflow fluxdown fluxup fluxmix fluxratio fluxboth fluxnoise fluxscale fluxcloud fluxrobust
run_group admit capregion caparea capflow capone capshort capped capjoint captidal capweak capedge
run_group admit loadregion loadpath loadblend loadnear loadsolo loadop loadzero loadcliff loadfront loadratio
run_group admit neutregion capflow_neutral capflow_paired nrelcapflow_neutral capone_neutral capone_paired nrelcapone_neutral capshort_neutral capshort_paired nrelcapshort_neutral
run_group passage floatage floatfast floathour floathalf floatmedfast floatmedhour floatmedhalf floatrelfast floatrelhour floatrelhalf
run_group passage pastage pastfast pasthour pasthalf pastmeetfast pastmeethour pastmeethalf pastagain pastlag pastshared
```

## How to read the tables

The 43 normal stations include eight withheld from initialization. The two extra marsh sites use separate rows. Their alternate positions, cadence and clock checks never increase the sample count. Conductivity is in µS/cm. Inventory in these runs is volume times tracer concentration, a model equivalent rather than a measured mass of chloride. A lower mean RMS error can coexist with a higher median percent change or several large individual failures. In the review, `worse5` counts all eligible station, launch and interval combinations beyond 5% degradation. Periods overlap. Do not count them as independent events. Extended results add recovered November readings on their original clock. Cross-check the verification tables, the two marsh positions, eligible hold-last counts and all DSM2 QUAL comparisons alongside the regional review.

The perturbations are sensitivity tests with no station-specific assertion of calibration accuracy. The same-scale case applies a sustained error to one instrument at both ends. Reverse-scale stress asks what happens if bias changes sign. A nominal observation time, phase, position or spatial support need not match the model sample. No excluded reading has been declared faulty merely because a prediction missed it.

The geometry graph uses section divided by length. The moving-water graph uses prior transported volumes and a reservoir drain assigned to each cell. A signal without a source or a connection is zero. The time-ordered alternative follows the sequence of transport operators from the earlier day. The transpose weights include the change in cell volume. In the repeated-cycle test the same concentrations are carried only by the lesser of the endpoint and starting volumes at the join. Flux, phase and pressure should be assessed separately against actual hydraulic observations.

