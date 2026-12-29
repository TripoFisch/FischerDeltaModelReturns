# A second location and a second mechanism

Keep all six starts and the [previous masks and units](verification.md). Complete [initialization](starting-salt.md), [penalty and clock checks](check-cloud.md), [the extra stations](western-replay.md) and the thinmid and deepstrip water cases in the [hydraulic study](hydraulic.md) first. Preserve read-only observations and use private scratch as in the [launch guide](reproduce.md). The weekly correction needs the full seven-day, five-minute lead-in to the same cutoff. A hydraulic case must reproduce the earlier water and salt arrays exactly, before any change in launch salt. Its freshwater and salt pathways still have the limitations of the numerical model.

```sh
carry="joinflat joinpair joinweek jointide joincyg joingain joinhalf joinpart joinmed pathpoint pathchan pathmix pathcyg pathsnc"
export PYTHONPATH="$RESEARCH/build/hybrid:$VAL/bay_montezuma_20261229:$PYTHONPATH"
export MC="$RESEARCH/build/montezuma"
python -B carry.py $CASES
for c in $CASES; do
  python -B carry_run.py "$c" $carry
  for g in bench margin; do python -B salt_coupled.py "$c" "$g"; done
done
score () {
  python -B region_review.py "$1" "$2" $3
  python -B execution.py "$1" $3
  python -B new_stations.py "$1" $3
  python -B mud_error.py "$1" $3
}
score carry fixed "$carry"
python -B compound_audit.py carry $carry
python -B western_scores.py carry carry
all=""
for g in bench margin; do
  arms=$(echo "zero inverse levelmean penhalf mudjoint")
  score "together" water "$arms"
  COMPARE="zero" python -B region_review.py "local" water $arms
  python -B execution.py "local" $arms
  python -B new_stations.py "local" $arms
  all="$all $arms"
done
python -B compound_audit.py bothbanks $all
for g in bench margin; do python -B western_scores.py "together" bothbanks; done
```

The local control is a *water* change with no extra salt analysis. Compare the combined results against that control, against the original release, and against the earlier fixed-water results. The inverse weights are frozen before the new water solve. They approximate where to add salt. They cannot describe changed cross-section transport exactly.

A conductivity error in µS/cm is one RMS error per launch and station. The average in physical units gives greater influence to the largest absolute misses. The percent results give each individual station and date equal relative weight. A negative percent means a reduction. The same gauge at two positions, two sampling cadences or two time shifts remains one gauge. Report outcomes by those alternatives. Never count them as separate successes. The clock and scale tests are sensitivity bounds, not estimates of a particular instrument's accuracy.
