# What the two northern gauges actually measure

The [Sutter](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SUT)
and [Steamboat](https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SSS)
descriptions list Reclamation as operator. Their comments date the flow
handoffs to 19 and 10 December 2025 respectively. The 2026 water level,
discharge and velocity series are event sensors 1, 20 and 21, all
delivered through FlowWest. The separate hourly product 327 suppresses
tidal frequencies. We did not request it. The [earlier station crosswalk](SOURCES.md)
supports site identity but does not supply an independent 2026 meter.

The two current coordinates differ by about 183 m and 42 m from the
[earlier map points](../bay_channel_shapes_20261228/forks.py).
Use 111,200 m per degree of latitude and multiply by the cosine of latitude
for longitude. These distances measure catalog disagreement. A change
of hardware location is unproven.

## Support and time

Use the 14 days immediately after 08:00 UTC on September 3, October 3
and November 2, 2026. CDEC labels observations in fixed Pacific standard
time. The date-only queries returned a page beginning at 23:00 the
previous day for the first two starts and ending one hour before the desired
cutoff. Only exact quarter hours after each start through day 14 count.
The unused leading rows are discarded. Four trailing quarters per gauge
are absent in each early window. No times were shifted, joined to the
nearest measurement or filled in. Exclude nonblank flags and the documented
missing codes. Query timing and signs are checked in [the audit](paired.json).
Clock stress compares both one-hour offsets and zero offset over their common
intersection. Published velocity and discharge may depend on each other.

## Tests of the physical explanation

* [Flow and stage](../sutter_meter_physics_20261230/paired.json) use only
  simultaneous velocity, level and discharge pairs. Compute stage errors
  after taking out each start's mean discrepancy. The unadjusted bias is
  retained for inspection only. The two-gauge stage comparison requires
  both levels and can include more times than the flow comparison.
* [Head decomposition](../sutter_head_budget_20261230/paired.json) uses
  the complex 12.4206-hour oscillation after accounting for a daily term,
  drift and intercept. At each start, take simulated discharge divided by
  simulated stage and multiply this ratio by observed stage. Compare with
  observed discharge as a vector so timing errors count. Repeat for local,
  shared and differential elevation. Resolve the total mismatch into the
  change in stage and change in response, averaging the two product orders.
  One centimetre of elevation sensitivity is an illustrative input stress.
  This decomposition uses future measurements and cannot issue a prediction.
* [Velocity check](../sutter_velocity_rating_20261230/paired.json) trains
  once per gauge on the first seven days of September. Predict published
  discharge using a constant, a fixed multiple of velocity or a linear
  function of velocity, stage and their product. Later times, including those
  beyond the training range, remain visible. Measured velocity is a local
  indicator. Its ratio with discharge does not establish channel dimensions.

The coverage rule requires 1,008 of 1,344 pairs and samples in both weeks
for the primary comparison. November Steamboat flow remains too thin.
Inspect its sparse velocity record separately. The DSM2 runs have the same
dates and gauges but possibly different forcing. All methods are replays.

## Repeat from the original development checkout

First reproduce the three private northern projections using
[these commands](../delta_shear_transfer_20261230/README.md).
The public collector only needs the Python standard library. Use an empty
private input directory for a fresh download and compare its hashes against
the receipt. The site pages and provisional observations can change.
To replay a saved set, skip the collector and use the five original files.

```sh
D=tools/validation/turner_shear_20261230
P=tools/validation/delta_turner_pressure_20261230
T=tools/validation/delta_turner_transient_20261230
M=tools/validation/delta_turner_maps_20261230
export PYTHONPATH="$PWD/$D:$PWD/$P:$PWD/$T:$PWD/$M:$PYTHONPATH"

U=tools/validation/turner_shear_guards_20261230

F=tools/validation/turner_routes_20261230

R=tools/validation/turner_storage_scope_20261230

export PYTHONPATH="$PWD/$F:$PYTHONPATH"
J=tools/validation/delta_shear_transfer_20261230
A=tools/validation/bay_miner_seasons_20261227

K=tools/validation/delta_shear_attribution_20261230
V=tools/validation/delta_shear_alternatives_20261230
export PYTHONPATH="$PWD/$J:$PWD/$V:$PYTHONPATH"

Z=tools/validation/sutter_meter_coverage_20261230

export PYTHONPATH="$PWD/$Z:$PWD/$K:$PYTHONPATH"
O=tools/validation/bay_sutter_publication_20261227
N=tools/validation/bay_channel_shapes_20261228
Y=tools/validation/sutter_meter_physics_20261230
export PYTHONPATH="$PWD/$Y:$PYTHONPATH"
H=tools/validation/sutter_head_budget_20261230
I=tools/validation/sutter_velocity_rating_20261230
export PYTHONPATH="$PWD/$H:$PWD/$I:$PYTHONPATH"
mkdir -p "$L/meter"
python -I "$Z/get_meter.py" "$L/meter"
python "$Z/meter_audit.py" "$L/meter" "$L/broader" > "$L/meter/check.txt"
python "$Y/meter_phase.py" "$L/meter" "$L/broader" "$L/meter/check.txt" > "$L/meter/phase.txt"
python "$H/head_budget.py" "$L/meter" "$L/broader" "$L/meter/check.txt" > "$L/meter/head.txt"
python "$I/velocity_rating.py" "$L/meter" "$L/meter/check.txt" > "$L/meter/rating.txt"
cmp "$L/meter/check.txt" "$Z/paired.json"
cmp "$L/meter/phase.txt" "$Y/paired.json"
cmp "$L/meter/head.txt" "$H/paired.json"
cmp "$L/meter/rating.txt" "$I/paired.json"
python -m pytest -q "$Z/test_meters.py" "$J/test_forks.py" "$D/test_shear.py" "$F/test_routes.py"
python -m ruff check --select F,E9 "$Z" "$Y" "$H" "$I"
```

Only aggregate results, test code, metadata and receipts belong in the
notebook. The four aggregate files repeated byte for byte. All 24 regression
checks passed on the compute guest.
