# Bay–Delta and Bay–ocean interfaces: what is connected, and what is validated

December 4, 2026. Source inspection at `b0f8f6534899b89f166c0e2260b6be4eb5fc0246`,
with prior numerical evidence cited below. This is an architecture and evidence
assessment, not a new simulation, forecast score or deployment.

The interfaces are useful and materially better after the crossing-current
repair. They do **not** yet make the Delta, Bay and coastal ocean one conservative,
two-way water, salt and heat model. A successful parcel handoff, a small displayed
concentration discontinuity and a closed water-discharge correction are three
different achievements.

## The actual information flow

```mermaid
flowchart LR
    MRZ["Martinez observations and tide boundary"] --> D["Delta hydraulic and transport paths"]
    SF["NOAA SFBOFS"] --> B["Bay fields and corrections"]
    WC["NOAA WCOFS"] --> C["Coastal fields and corrections"]
    D -->|"Hourly discharge and temperature/salinity seam"| B
    B -->|"Hourly discharge and temperature/salinity seam"| C
    D <-->|"Supported tracer parcel handoffs"| B
    B <-->|"Supported tracer parcel handoffs"| C
```

The arrows for ambient state are directional even though the water and tracer
parcels can reverse. Delta transport already receives incoming marine chemistry
through its prescribed Martinez boundary; it is not devoid of an incoming salt
source. What is missing is feedback from **our modified Bay/coastal state** into
that Delta boundary and its hydrodynamics. Solver domains and the clipped viewer
domains also differ: a map seam is not automatically a complete model boundary.

The repository's default Delta configuration remains `flows = "external"` in
`regions/sf-bay-delta/region.toml`. Our own-water path is separately evaluated
and published as a model variant. An own-solver experiment must not be described
as the source of every default Bay correction. Runtime issue/version receipts
identify what was actually used.

## Evidence by interface quantity

| Quantity | What exists | What it does not establish |
|---|---|---|
| Water discharge | Bay currents are corrected to each Delta crossing's hourly discharge. Coastal currents are corrected to the Bay's discharge in segments. | A simultaneous solution of momentum, sea level and storage across all domains; integrated water continuity over a storm or every interpolation/packing interval. |
| Ambient salinity and temperature | Each receiving field is adjusted toward the upstream model's value over a distance through water. Layer profiles are adjusted consistently with the resulting mean. | Conservative salt/heat exchange, density feedback or a flow-direction-dependent donor calculation. |
| Dissolved tracer parcels | Regional handoffs support outward and returning crossings, preserving carrier mass and weathering information; synthetic tests cover repeated crossings. | Correct real-world trajectories, return probabilities or arrival times through the Golden Gate. |
| Sediment-bound pollutant | Supported network joins retain phase. Unsupported mesh transfers are explicitly censored and make the run incomplete. | A completed sediment-bound spill prediction through Bay and coastal water, including settling, resuspension and bed storage. |
| Open-ocean departure | Mass leaving the outer model edge is accounted as outside the model. | Permanent safe removal or the absence of a later return from outside the modeled domain. |

The [crossing replay](bay-crossings.md) repaired a severe artificial current:
24.865 m/s became 0.461 m/s at the checked node. The November 26 replay's 600
crossing-hours had maximum pre-packing discharge error 0.000531 m³/s. The largest
decoded error was 1.8105 m³/s on a 5,287.131 m³/s target, or 0.03424% there.
Eight archived coastal source times on six segments had maximum pre-packing
crossing error 0.00455 m³/s. These are specific numerical checks, not an
observational validation of all local currents or the whole-system water budget.

## Why a smooth salinity seam is not salt conservation

`python/fdmr_plugins/fvcom/correct.py::seam` receives fields, geometry, nearby
source concentrations and a blending distance. It does not receive crossing
discharge, an exchange duration or paired domain salt/heat inventories. It adds
distance-weighted concentration differences to the receiving field. Salinity is
clipped nonnegative, and layers are adjusted to preserve consistency with that
field's depth mean.

`bay.seam_quality` applies this from Delta to Bay, with a default 2 km fade.
`coast.main` applies it from Bay to coast, configured over 5 km. The reported
diagnostic is the concentration jump before and after. Neither operation
subtracts an equal constituent amount from its partner. Neither switches the
ambient-state donor when discharge reverses. This can improve local agreement
without satisfying a conservative transport equation.

The velocity correction also changes a supplied field after the source model
solved it. It does not rerun NOAA's momentum, density or free-surface equations.
That distinction matters during wind setup, storm surge, stratification and
large changes in freshwater outflow. Locally conservative layer remapping is
valuable, but is not proof of coupled circulation or constituent conservation.

## Horizons and incomplete states

Bay and coastal extensions continue currents/level beyond the configured native
48/72-hour forecasts. Their source temperature/salinity are held after the last
native hour; later station/seam corrections can still modify the displayed
values. This is not a prognostic salt/heat response to a week-two storm. See the
[Bay/offshore assessment](bay-offshore-status-20261204.md) for wind, layers and
same-depth validation limitations.

Bay and coast correction failures are recorded in their problem lists, while
uncorrected source fields can still be published. A field being present therefore
does not prove that its coupling step succeeded. A whole-system experiment needs
to inspect those issue-specific receipts before claiming a complete exchange.

The mesh tracer's outer `ToSea` fate ends its in-domain trajectory. Supported
Bay–coast return is a different case: both sides are modeled. Existing repeated
handoff tests establish accounting, not the frequency of real offshore return.

## Focus for a whole-system improvement

1. **Audit an actual interval ledger.** On identical issue/time support, record
   signed water volume and constituent flux through every crossing, receiving
   and sending inventories, storage changes, sources/sinks, packing error and
   failed joins. Include both directions, slack water and wet/dry transitions.
2. **Make correction increments visible.** Record how much apparent constituent
   inventory each station/seam adjustment changes. Conductance-volume and
   practical-salinity-volume are diagnostic proxies; do not relabel them as kg
   of salt. Define the conserved chemical and heat quantities explicitly.
3. **Introduce a conservative local exchange experiment.** Use one interface
   and frozen forcing first, with a documented donor rule and matched opposing
   fluxes. Verify uniform concentration, reversal and boundary pulses before
   scoring observed salinity. Separate that from a later two-way hydraulic solve.
4. **Validate the complete coastal return problem.** Compare like-depth currents
   and tidal levels, then particle travel/return with suitable independent
   drifters or tracer evidence. Retain outer-domain departures as an unresolved
   later fate. Surface radar alone cannot certify a full return forecast.

These improvements can retain the current user interface and external model
inputs. They need explicit experiments and an official release, not a quiet
replacement of a boundary field after inspecting target errors.

## Source map

- `python/fdmr_runner/bay.py`: `correct_outflow`, `network_quality`, `seam_quality`,
  `extension_hours` and correction failure handling.
- `python/fdmr_runner/coast.py`: `bay_flows`, `extension_hours`, `main` and `publish`.
- `python/fdmr_plugins/fvcom/correct.py`: `match_crossings` and `seam`.
- `regions/sf-bay-delta/{region,bay,coast,dsm2}.toml`: configuration and source boundaries.
- `crates/fdmr-compute/src/region.rs`: repeated mesh handoff, Bay-to-Delta receipt,
  regional mass balance and unsupported-phase tests.
- `crates/fdmr-compute/src/mesh/mod.rs`: outer-boundary fate and record removal.
- [Material phase contract](transport-phase-interfaces.md) and
  [original whole-system plan](whole-system-attack-plan.md).

Older contract prose and block descriptors contain historical implementation
status. The actual code and issue/variant receipts take precedence when assessing
which backend is active; declared port quantities alone are not evidence that a
complete coupled solver exists.
