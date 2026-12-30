# Can direction-dependent shelter time an erosion pulse?

Use the [study design](protocol.md) and compare [all results](results.json). The original calculation and a new calculation with no shelter agree exactly. The half-share directional experiment is called lee. Low and full are its fractions of one quarter and one. The conventional isotropic calculation delays availability with no direction. The relax case combines delay with exposure on reversal, and direct gives exposure on a continuing current. Only new deposits can enter those inventories. The two output slots for each inventory correspond to the sign at deposition, positive then negative. The release ledger begins at issue, while the full bed ledger also includes the earlier spin-up.

## Offline reproduction

Start with the paths, matched data and Python environment of the [event study](../ssc216_old_river_20261230/README.md). Use the original W archive of trusted water cases and an empty private LEE_RUN directory. Do not load other solver files. Replays run in separate processes. The research intervention and all score checks are confined to the validation scripts.

~~~sh
LEE=$V/ssc216_wake_bed_20261230
export PYTHONPATH="$LEE:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$LEE"/check_*.py
for d in 10-18 11-02 11-19
do
  python -B "$LEE/shelter.py" "$W" "$LEE_RUN" "$d"
done
python -B "$LEE/score_wake.py" "$OBS" "$LEE_RUN" "$OUT/wake.json"
cmp "$LEE/results.json" "$OUT/wake.json"
~~~

All mass and concentration fields keep their original units. The optical observations are indirect estimates of water-column concentration. Matched-station scores average within each station and then across stations. An unavailable earlier reading cannot be used as a baseline. Earlier calibration multipliers stress the optical comparison only, never the sediment state.
