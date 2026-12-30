# Sediment held between a tidal source and the active channel

This study uses the same offline environment, three archived origins and verification sites as the [source and sediment studies](../ssc216_memory_20261230/README.md). Read the [protocol](protocol.md) before interpreting the results. The flow and geometry are unchanged. The calculation modifies only the post-issue sediment input for a research replay.

## What the two layers mean

An upper and a lower continuous sediment estimate are available at Benicia. Their arithmetic mean supplies the reference experiment with predicted tidal variation. There is no direct observation of the associated velocity profile. The hypothetical storage volume uses half the modeled mean section of the channel adjoining the open boundary times an approximate distance. Actual exchange over this distance is unresolved. No water volume is added to the model and the calculation does not establish that there is a second feature of this size outside the mouth.

Every five minutes the filter moves half the absolute boundary transport volume in the direction of flow. Only a positive concentration excess at the lower sensor enters the filter. This is a tracer calculation. The other material continues to enter with the forecast. The well-mixed case integrates a stirred volume analytically over each interval. The reversible case displaces parcels in sequence, allowing the most recently received excess to leave seaward first on reversal. During ebb, no excess enters the filter from the modeled side. Outgoing model sediment remains fully counted by the solver.

The two accounting identities are

~~~text
start excess + gross flood load
    = load admitted to model + excess returned on ebb + final excess

start network sediment + start excess + gross flood load + other inputs
    = final network sediment + final excess + model exports + excess returned on ebb
~~~

The displacement diagnostic compares lower-layer transport in each complete flood or ebb with the nominal capacity. The partial tides at the start and finish remain in every sediment calculation.

The network total includes suspension, pools, flooded areas and bed. All model exports include the ordinary gross stage-boundary export, as well as withdrawals and other modeled external losses. The separate seaward export reading comes from the substep-integrated boundary tally. The second identity uses the actual admitted concentration and flow, and compares total inwards mass across the matched replays. Quarter-hour optical estimates cannot independently close a sediment budget. The ledger reports the full window and consecutive 84-hour periods with a shorter final period on the last date.

## Reproduction

Start from the project root with the same local native extension and Python dependencies as in the earlier guide. Use its private MODEL folder after its replay step. It must already contain the baseline, wake and upper-only arrays. No download is required. Use only the authentic, locally generated and pinned hydraulic archives. The scripts check digests before loading a private pickle. Never use a downloaded or unknown pickle file.

~~~sh
V=tools/validation
D=$V/ssc216_retention_20261230
B=$V/ssc216_benicia_20261230
E=$V/ssc216_memory_20261230
R=$V/ssc216_signal_20261230
export PYTHONPATH="$D:$B:$R:$E:$V/delta_ssc_field_20261230:$V/delta_ssc_checks_20261230:$V/delta_holland_mud_20261230:$V/delta_mud_age_20261230:$V/delta_mud_clock_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m pytest -p no:cacheprovider -q "$D/check_return.py"
for day in 10-18 11-02 11-19
do
  python -B "$D/return_flow.py" "$W" "$ARCHIVE" "$MODEL" "$day"
done
python -B "$D/verify.py" "$MODEL" "$OBS" "$W" "$OUT/return.json"
cmp "$OUT/return.json" "$D/results.json"
~~~

The inherited optical grades include the start and station exclusions, both weeks, omitted-maximum sensitivity and comparison with keeping the last gauge reading. A paired score on 17,128 readings cannot be compared directly with a full score on 17,745. All 617 extra observations belong to one sparse Old River period. Holding has no eligible earlier measurement for that period. The quantities above are sensor estimates, not direct samples of water mass. The observations used to set the incoming supply are excluded from these inland scores.
