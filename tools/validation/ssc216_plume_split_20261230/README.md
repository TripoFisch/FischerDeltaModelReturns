# Separate time-step sensitivity from regional error

The [two prior implementations](../ssc216_plume_precision_20261230/README.md) established that a fractional energy debit avoids artificial negative traces. Another issue remained. The discrepancy after halving the time step reached 0.154 mg/L for erosion and 0.057 mg/L for inhibited settling at Holland despite small changes in the regional averages.

The new experiment splits the power input and decay over the start and end of each energy substep. First supply half the work and decay over half a step at the starting water volume. Debit the amount lost. Then transfer energy with the water, including exports. Repeat the half input and half decay at the final volume. Only the sum of those two losses can influence sediment. A synthetic source and outflow check shows that freshly added work can now leave the cell during the same step. The donor-volume advection remains first order. This comparison does not claim second-order convergence.

The main and refined transport use the same hydraulic replay, source assumptions, sediment inventory, sensor values and issue state. No gauge is used to steer the calculation. For each site, the reported refinement discrepancy is the largest absolute difference between the model time series at the original and doubled number of energy substeps. Regional scores use only the matched optical observations. For each metric the summary first averages the available starts within each station and then gives each station equal weight. The reported regional root mean square error is that average of station-period errors, so a station with a more complete record cannot dominate by sample count. The skill checks use the earlier thresholds for every station, week, conversion and omitted period. An improvement in numerical agreement alone cannot justify the physical model.

## Reproduction

Use the [precision setup](../ssc216_plume_precision_20261230/README.md) including the import paths and the pinned earlier results. Choose an empty PLUME3 directory and a new scratch report.

~~~sh
SPLIT=$V/ssc216_plume_split_20261230
export PYTHONPATH="$SPLIT:$PYTHONPATH"
python -B -m pytest -p no:cacheprovider -q "$SPLIT/check_energy_split.py"
for d in 10-18 11-02 11-19
do
  python -B "$SPLIT/energy_split.py" "$W" "$INPUTS" "$PLUME3" "$d"
done
python -B "$SPLIT/grade_split.py" "$OBS" "$PLUME3" "$OUT/split.json"
cmp "$SPLIT/results.json" "$OUT/split.json"
~~~

The report includes paired comparisons with holding the last available reading. Only those rows have the same timestamps and observation support for that reference.
