# Land-state continuation in the Python transport driver

The DSM2 transport driver now carries `salt-balance` and `soil-store` land
state with its Python `Transport` snapshot. Previously `run(start=...)`
rejected both laws. This repairs numerical continuation; it does not establish
better observed salinity or a closed dynamic land-water budget.

Use the existing `fdmr_plugins.transport.assimilate.snapshot` function, including
inside `tally` or `assimilate` callbacks. Snapshots copy the land arrays and
counters separately from the continuing run. They retain the salt-balance
window clock, previous ratios and current-window totals; soil stores retain
salt inventory, deferred initial concentration, fixed water volume, source
rates and cumulative taken/returned/added amounts. Channel, pool and flooded
cell state continues through the existing Python snapshot implementation.

```python
from fdmr_plugins.transport.assimilate import snapshot

options = dict(land="soil-store+groundwater", stores=stores, sources=sources,
               concentration_unit="uS/cm", every=1)
_, _, state, head = qual_driver.run(water, src, grid, first, split, stations,
                                    conc0=initial_ec, **options)
saved = snapshot(state)
_, _, state, tail = qual_driver.run(water, src, grid, split, last, stations,
                                    start=saved, **options)
```

Restart checks the time at `first`, actual transport grid and physical IDs,
channel/flooded-cell support, external-flow mapping, initial water inventory,
land-unit mapping, law/source names, timestep/window length, fixed-store
volumes, source rates, transport scheme/variance setting and concentration
unit. A same-sized reordered grid is incompatible. Changed geometry requires
an explicit conservative state transfer; this patch does not implement one.
Stateful branches cannot silently switch to prescribed drains. A legacy block
without land state remains usable for prescribed drainage, but cannot invent
the history required by either stateful law. `store_start` applies only to a
new stateful run and cannot overwrite restart inventory.

Land checkpoints are now **version 2**, including the exchange convention.
Version 1 checkpoints are rejected because their transfers were computed by a
different rule; reconstruct history with the intended code and exchange mode.
The research-only `land_exchange="legacy-lagged"` argument preserves that former
rule for comparison. A new version 2 checkpoint cannot switch exchange modes.

`concentration_unit` defaults to `uS/cm` for the existing QUAL EC interface.
For a different transported quantity, explicitly name its unit and supply all
concentrations and land source rates consistently; source rates are that unit
times m3/s. The label checks compatibility, not chemical equivalence: it does
not convert conductance, limiting-conductance proxy, chloride or dissolved mass.

The returned soil-store ledger reports transfers **within the requested run
segment**, while the checkpoint preserves cumulative counters. New fields
`land_salt_held_start` and `land_salt_unaccounted` expose the store inventory
balance. Existing full-run transfer values and `land_store_end` retain their
meaning. A zero-step fresh checkpoint leaves soil concentration uninitialized;
its held inventory/balance are `None` and its `land_store_end` is empty until
the first actual step, which preserves the original initialization convention.

The default stateful exchange now integrates each withdrawal using the actual
transport substep's mixture at that port's attached node. Diversion, seepage
and drain signs are handled separately, including reversals and simultaneous
inflow/outflow. Soil returns share the existing inventory limit across all
positive ports; new incoming salt becomes available next interval. The combined
channel/land ledger removes internal transfers from the exterior budget and
keeps analysis increments and land sources separate. It exposes the mismatch
in the old rule even when its separate channel and soil ledgers close.

The root-zone water volume is still fixed. Prescribed rainfall/ET/groundwater
and drainage flows are not reconciled into a new dynamic water balance here.
For EC, inventory is a conductance-times-water proxy, not kilograms of salt.
Prescribed drainage remains the driver default and keeps its original results.

## Reproducible checks

From the repository root, with test dependencies and the normal `fdmr_py`
import available:

```sh
python -m pytest python/tests/test_land_restart.py python/tests/test_land_exchange.py python/tests/test_transport.py python/tests/test_assimilation.py -q -p no:cacheprovider
python tools/validation/transport/land_restart.py --out /path/to/results/land-restart.json
```

The receipt uses the regression fixture: reversing synthetic flow, two
channels, a pool, and an exchanging wet flooded cell. It reports maximum
continuous-versus-split differences and land inventory residuals, including a
deliberately shortened salt-balance window to exercise rollover. An additional
soil-store sensitivity discards land history while preserving channel state;
this illustrates why history matters. **It is not the old driver's behavior:**
the old driver rejected stateful continuation. The tests also cover mid-run
snapshots, independent branches, Python object round trips, zero-step starts,
incompatible metadata/state rejection and prescribed-land compatibility.

These checks run Python transport on supplied water. They do not validate a
native hydraulic solve, drying/rewetting behavior, real flooded geometry or
forecast accuracy. The attached versioned state is an in-memory Python
checkpoint, not a newly specified portable checkpoint file format.

The predeclared historical comparison is in
`tools/validation/salinity_exchange/plan.json`. Its replay first verifies exact
baseline/current-legacy parity, then compares corrected exchange and prescribed
drainage at all eight fixed stations in all four reused windows. It uses archived
HYDRO water and fixed EC transport, with no assimilation or chemical retuning.
Observed error changes are separate from conservation and restart validity.
