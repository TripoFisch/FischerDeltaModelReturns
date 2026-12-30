# Can erosion anticipate peak current?

Start with the [registered phase test](protocol.md) and the separate [numerical follow-up](residue.md). In all six physical variants the inflow, hydraulic solution, suspended and bed mass at issue, settling, sediment threshold and supply limits are the same. Only the near-bed stress used by the post-issue erosion calculation changes.

## Physical calculation

Assume uniform vertical viscosity K over a depth H during a single short step. Impose a depth mean current U, uniform streamwise acceleration and zero surface shear. For a rigid wall at the bed, the exact response of signed bed stress divided by density to U in the frequency domain is K/H times the dimensionless response F in the protocol. Its static limit is three. Its first derivative at zero yields an added H/5 times the local acceleration. Applying that approximation through a reversal is an extreme test. It can exaggerate stress at short periods.

The original model already supplies the static magnitude. Convert it to a signed stress, add only the time-dependent part and then use the absolute value for erosion. Use local velocity averaged from the channel ends as in the prior experiment. The word accelerating in the report means increasing absolute velocity in a wet cell with no direct sign change over a five-minute step. A direct sign change counts as reversing. No sign changes across a zero intermediate sample are counted as direct. Timing categories describe local model water, not an observed sequence of tidal currents.

The no-slip formula is exact only for a constant K. In the slab case, K follows the steady modeled friction magnitude. In the eddy case the characteristic K instead comes from depth-averaging parabolic eddy diffusivity. That case retains the original static stress independently. The average between the two ends of each step fixes the rate for that step. Derivatives are signed before constructing the final stress magnitude. The diagnostic trace of shear in the common replay remains the original hydraulic value. The timing ledger records actual exposure above the candidate threshold.

## Numerical result

The original short-memory approximation to unresolved modes failed a synthetic complex response check and two station-level resolution checks. The test now records that failure explicitly. The exact moment estimate near zero is one tenth for the first unresolved root sum before subtracting the resolved terms, and one three-hundred-and-fiftieth for the second. The [repaired calculation](residue.py) puts those unresolved moments into one positive relaxation. The original and corrected trial results are both available. No changes were made to any shared model equation or forecast.

In the original report the main names are phaseref for the control, lead for the derivative, mode for the first relaxation, slab for matching static resistance and eddy for the alternative vertical viscosity. The number is the count of resolved modes. In the repair, fixed and viscous correspond to slab and eddy. The extra partial relaxation is additional to that count. The reports distinguish original and comparison methods. Numerical criteria apply to the candidate methods in their own named report.

## Offline reproduction

Use the same [trusted inputs, native extension and grading rules](../ssc216_memory_20261230/README.md), including the original replay step in the private MODEL folder. W contains the three pinned water states. OBS is the earlier matched observation directory and OUT is new scratch. Do not load untrusted pickles. The replay checks hashes against the existing manifest first.

~~~sh
V=tools/validation
PH=$V/ssc216_phase_20261230
export PYTHONPATH="$PH:$V/ssc216_memory_20261230:$V/delta_ssc_field_20261230:$V/delta_ssc_checks_20261230:$V/delta_holland_mud_20261230:$V/delta_mud_age_20261230:$V/delta_mud_clock_20261230:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m pytest -p no:cacheprovider -q "$PH/check_modes.py" "$PH/check_residue.py"
for day in 10-18 11-02 11-19
do
  python -B "$PH/oscillatory.py" "$W" "$MODEL" "$day"
  python -B "$PH/residue.py" "$W" "$MODEL" "$day"
done
python -B "$PH/verify_phase.py" "$MODEL" "$OBS" "$OUT/phase.json"
python -B "$PH/verify_more.py" "$MODEL" "$OBS" residue "$OUT/residue.json"
cmp "$OUT/phase.json" "$PH/results.json"
cmp "$OUT/residue.json" "$PH/residue.json"
~~~

The original report checks sensor peaks on all supported sites as well as regional error. The second report compares both resolutions and earlier formulas. A single missed threshold remains disqualifying even if the regional score improves.
