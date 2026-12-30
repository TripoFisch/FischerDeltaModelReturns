# Keeping suspended material aloft

The [registered question](protocol.md) tests whether the mapped confluence power could interrupt settling rather than increase erosion. The baseline is the same mass-conserving solver with the original threshold and a settling speed of 0.25 mm/s. With no available energy the effective speed must recover that value exactly. A separate slower control uses 0.15 mm/s everywhere after issue. We keep the original bed inventory and erosion even when the local settling speed changes.

The primary case uses only 10% of the power from incoming directions. The calculation asks what fraction could pay the gravitational cost of maintaining the nominally settling material at half-depth. It debits only the work actually used. Remaining energy goes to unrepresented dissipation. This describes a possible limit. It does not recover a measured turbulence spectrum. Counts of mass that stayed suspended are gross amounts from the successive steps. The same particles can contribute again.

The first trial stopped at the driver replacement because it referenced a temporary constructor in place of the original step function. The offline harness now captures the unchanged step before substituting the constructor. The corresponding check and both complete control runs verify that fix. This affected no deployed path.

## Offline reproduction

Begin with the [confluence study](../ssc216_confluence_work_20261230/README.md) and its environmental variables, including V, W, OBS, INPUTS and OUT. LIFT is a new empty private directory. Leave the original water, maps, field samples and previously computed files intact.

~~~sh
FL=$V/ssc216_junction_lift_20261230
export PYTHONPATH="$FL:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$FL"/check_*.py
for d in 10-18 11-02 11-19
do
  python -B "$FL/remix.py" "$W" "$INPUTS" "$LIFT" "$d"
done
python -B "$FL/grade_lift.py" "$OBS" "$LIFT" "$OUT/lift.json"
cmp "$FL/results.json" "$OUT/lift.json"
~~~

Both controls are independently simulated. Raw outputs for each start stay in private scratch. The linked results retain only aggregate errors, work, budgets and fingerprints. No observation from a scored location contributes to the incoming sediment.
