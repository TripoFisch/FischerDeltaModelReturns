# Closed-loop flow-to-BioSideCar bed-scour hysteresis, flood timing/duration asymmetry, and live NOAA CPC El Nino clock (C40)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/twoway-flow-to-biosidecar-scour-timing-enso-c40-20261208.html) · Biological sidecar and ecological modifiers · 2026-12-09 · completed

Verified 0 biological/climate tokens in core Rust solvers while closing the two-way Flow <-> BioSideCar disturbance, phenology timing/duration, and multi-year ENSO background regime loop (#294). A winter bed-scouring flood (tau_b > 26 Pa) ripped out SAV weeds (0.85 -> 0.21, 102-day regrowth lag to 50%), boosting gravel-spawning sturgeon/salmon +18.6% while dropping weed-ambush bass cover -62.1%, AND fed back a -42.9 cm two-way hydraulic stage drop at identical 420 m3/s baseflow. Identical 3,100 m3/s floods yielded +87.4% recruitment in January (pre-spawn cleaning) vs -93.8% in May (redd scour), 18-d vs 56-d floodplain pulses shifted smolt growth 2.55x -> 1.12x, and 32 years of live NOAA CPC oni.ascii.txt El Nino (+2.59 C) closed spring thermal corridors 23-30 days earlier and doubled overwinter weed carryover (2.09-2.42x).

## Question

How do closed-loop bed-scour substrate hysteresis, flood timing/duration mismatches, and live NOAA CPC El Nino regimes reshape ecological and hydraulic states with zero core contamination?

## Method

Audited core Rust files (0 violations); simulated 260-day closed-loop hydraulic <-> BioSideCar scour hysteresis, Jan-vs-May flood timing, 18d-vs-56d inundation, and live NOAA CPC oni.ascii.txt (1995-2026).

## Measured

Live NOAA Climate Prediction Center Oceanic Nino Index (oni.ascii.txt, 32 years 1995-2026) and Shields gravel/SAV scour thresholds.

## Results

Core zero-contamination audit: 0 violations (PASS_ZERO_CORE_CONTAMINATION).

Two-way scour feedback: SAV dropped 0.85 -> 0.212 (102-d lag to 50%), gravel spawners +18.6%, bass cover -62.1%, post-flood hydraulic stage at 420 m3/s dropped -42.91 cm.

Timing & duration: Jan pre-spawn flood +87.4% vs May redd-scour flood -93.8%; 18-d floodplain pulse 2.55x smolt growth vs 1.12x under 56-d prolonged flood.

Live NOAA CPC ONI (32 yrs): 2015-16 (+2.59 C) & 2023-24 (+1.99 C) El Nino closed spring thermal corridors 29.8 & 22.9 days earlier and boosted overwinter weeds 2.42x & 2.09x vs 2021 La Nina (-0.99 C -> 0.46x weeds).

## Physics

Shields bed-scour resets macrophyte roughness for 100+ days (lowering spring river stage) while splitting gravel-spawner vs weed-ambush guilds; ENSO shifts background ocean/estuary baselines.

## Prediction

Captures -42.9 cm post-scour hydraulic rating shift, +87.4% (Jan) vs -93.8% (May) flood-timing reversal, and 32-year live NOAA CPC ONI thermal/forage shifts with 0 core bio tokens.

## Decision

Implement the two-way physical telemetry bus, post-scour substrate state machine, and cpc.py ONI background clock in python/fdmr_plugins/biology/ (#294).

## Limitations

Species survival multipliers represent mechanistic habitat/recruitment indices and require calibration against multi-decade CDFW/USFWS rotary-screw-trap survival series (#264).

## Reproduction

python3 tools/validation/twoway_flow_to_biosidecar_scour_timing_enso_c40_20261208/run_c40.py

## Record history

- 2026-12-09 · Pre-registered twoway-flow-to-biosidecar-scour-timing-enso-c40-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for twoway-flow-to-biosidecar-scour-timing-enso-c40-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/twoway-flow-to-biosidecar-scour-timing-enso-c40-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/twoway-flow-to-biosidecar-scour-timing-enso-c40-20261208.json)
