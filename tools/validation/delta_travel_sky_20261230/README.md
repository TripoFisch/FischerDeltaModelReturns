# Combining travel-limited temperatures and local forecast weather

Read the [study registration](plan.md) and [forcing clarification](forcing-note.md). All seven cases are retrospective. Six were used to develop both methods. September 18 was previously used separately to check weather and temperature initialization. It is a transfer check for this combination only. No prospective claim is supported.

## Recheck the public evidence

From the repository root with assertions enabled, run the standard-library checks.

```sh
V=tools/validation/delta_travel_sky_20261230
python -I "$V/review_joint.py"
python -I "$V/checks.py"
```

The station rows in results.json contain counts, root mean square errors, absolute errors and signed biases in °C. Bias is predicted minus observed. Each site's error contributes equally in each window, and then each window contributes equally. All figures use measured times strictly after issue. The first day is hours 0 to 24 excluding zero. Days two through seven end at hour 168, and days eight through fourteen stop at the last actual archived weather timestamp or earlier hydraulic endpoint. The two-week simulation arrays can extend beyond the common scoring window. Beginning with the latest available reading, persistence is scored only on the common samples.

- Base is the earlier fallback without future forecast weather. T is a single temperature restart weighted by travel time, using that same fallback. L uses archived forecast air and wind with dew point and cloud cycles from the preceding week. TL combines the two changes.
- Eligible uses each reliable thermometer's own history when available. Paired omits one thermometer from each side of the Delta. A given gauge is scored only from the run excluding it and its partner. Holding the last reading always uses the target gauge's own history when supported.
- The extra date and the six earlier periods are scored separately. All three comparisons are reported before any research decision. There is no fitted switch by site, season, or lead.
- Heat updates in joules appear separately from subsequent heat exchange. Restarted water volumes and signed heat changes are checked against the earlier T study. Archived L and the combination use exactly the same drainage temperature calculation. There is no added riverbed heat component.

## Rebuild with private inputs

Start at local revision `d526ddebfeca48416349346f5a107d5dd560a468` with these experiment files added. Use the matching native solver, NumPy, SciPy and trusted hydrographic caches only. A hash is a consistency check. Never load a pickle from another source. Never publish the raw observation rows, reconstructed weather files or the solver caches.

Use W for the earlier six-control bundle, REF for the read-only gauge archive and X for the existing private studies assembled using these guides.

1. The [travel study](../delta_travel_heat_20261230/README.md) supplies the original T runs in `$X/travel` and the extra hydraulic cache in `$X/season/09-18`. Use X for P in that guide.
2. The [archived L study](../delta_sky_heat_20261230/README.md) supplies the six issue receipts in `$X/coastal`, the new date in `$X/transfer` and the corresponding private weather drivers in `$X/sky/driver.json` and `$X/sky_extra/driver.json`. The published driver receipts cannot substitute for the actual files.

Use M as a new private output directory. A single invocation owns one issue. The original run used at most two simultaneous invocations. Pairing and comparisons begin only after each issue is complete.

```sh
set -eu
P="$PWD/tools/validation"
V="$P/delta_travel_sky_20261230"
export PYTHONPATH="$PWD/python:$P/delta_thermal_memory_20261230:$P/delta_travel_heat_20261230:$P/delta_sky_heat_20261230:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$M"
for d in 09-18 11-19 10-18 11-02 08-19 09-03 10-03
do
    python "$V/experiment.py" "$d" "$W" "$X" "$REF" "$M"
done
python "$V/score.py" "$X" "$M" "$REF"
```

Compare `$M/summary.json` with results.json. The runner verifies the complete L channel digest, the original T warm-up budget, pre-issue observations and temperature adjustments. The scorer verifies T archives and both unadjusted controls at their common measured times. The independent review checks the aggregation and availability rules without any private inputs. Later retrievals and retrospective hydraulic forcing limit the conclusions.

The descriptive_seven table gives equal weight to all seven starts. It was added after the decision to describe combined performance on common observations. No selection rule uses that table. The separate September Rio Vista safeguard still applies.
