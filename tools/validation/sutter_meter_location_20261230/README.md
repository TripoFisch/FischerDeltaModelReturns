# How much can the gauge location explain?

Use the [three catalog descriptions](../sutter_meter_coverage_20261230/README.md)
and the oriented axis from the hydraulic geometry. The station point is
projected along the closest part of its assigned reach. The across-stream
line follows a normal to the 50 m chord around that projection. Measure only
the contiguous mapped water containing the axis. The mapped station at
Sutter is just 0.51 m inside this polygon and the Steamboat point only
0.21 m inside. That precision describes the calculation alone. Shorelines
and surveyed mounts need not coincide. The CDEC Sutter projection is a
sensitivity test because the listed point falls outside the mapped bank.

The [paired evidence](positions.json) includes both weeks, the entire
interval, both ends and all three location assumptions for each model.
The strongest direction test requires the two measured signals to agree,
the observed discharge and both ends to exceed 5 m³/s in magnitude, and
the measured velocity to exceed 0.05 m/s in magnitude. A separate optimistic
bound clips measured discharge to the interval between the two end flows.
It is a lower bound for every convex interpolation of those ends. It cannot
describe a real sensor that moves from one point to another every 15 minutes.
Neither the bound nor a shared direction rules out finer unresolved flow
structures within the reach. Relative level errors remove a single mean
discrepancy per start. The archive comparison uses the same station
times and does not establish identical forcing between models.

## Reproduction

First follow the [meter protocol](../sutter_meter_coverage_20261230/README.md).
In the same shell run the following, keeping the source pages and private
hydraulic series outside the repository.

```sh
C=tools/validation/sutter_meter_location_20261230
export PYTHONPATH="$PWD/$C:$PYTHONPATH"
mkdir -p "$L/location"
python "$C/endpoints.py" "$L/broader" "$L/location"
python "$C/locations.py" "$B47/input/extract.zip" "$L/location" "$L/meter" > "$L/location/positions.json"
cmp "$L/location/positions.json" "$C/positions.json"
python -m pytest -q "$C/test_locations.py" "$Z/test_meters.py" "$J/test_forks.py"
```

The 18 channel, date and method combinations reproduced their archived
midpoints. The two full extractions produced identical scores and the 15
checks passed.
