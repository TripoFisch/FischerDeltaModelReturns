# Elwha dam-removal two-speed sediment wave, decoupled BioSideCar alder locking, and salt-wedge ETM (C6)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/elwha-twospeed-sediment-etm-c6-20261208.html) · River budgets and transport · 2026-12-08 · completed

Tested a two-speed washload + Meyer-Peter-Muller coarse bedload sediment engine (with optional external BioSideCar riparian alder root cohesion) across 1,843 daily flows of the 2011-2016 Elwha dam removal (USGS 12045500), plus salinity-gated flocculation in 2-layer Layered (#277). Salinity-gated flocculation produces a 3.17x Estuarine Turbidity Maximum (142.8 vs 61.5 mg/L non-flocculating) at the salt-wedge null zone, and two-speed bedload captures lower-Elwha aggradation (+0.55..+0.59 m vs 0.04 m single-speed), while single-grain-size 18 mm MPM requires bimodal Wilcock-Crowe hiding/armoring to match the ~500-day mouth arrival lag.

## Question

Does separating suspended washload fines from a Meyer-Peter-Muller coarse bedload wave reproduce the 2011-2016 Elwha dam-removal aggradation and delivery lag, and does salinity-gated flocculation form an ETM at a 2-layer salt-wedge toe (#277)?

## Method

Fetched 1,843 daily discharges (2011-09-15 to 2016-09-30) at USGS 12045500 (Elwha River at McDonald Bridge, WA) and drove a 22-km (44 x 500 m) Exner river bed comparing single-speed washload, two-speed washload + 18 mm MPM bedload, and two-speed + strictly external BioSideCar bank_locker alder cohesion.

Coupled a 30-km 2-layer fdmr_py.Layered salt wedge (Q = 320 m3/s, M2 tide 0.65 m) to a 2-layer cohesive sediment budget comparing salinity-gated flocculation settling (0.08 -> 1.25 mm/s above 2.0 psu) against constant 0.08 mm/s settling.

## Measured

USGS 12045500 daily hydrograph (mean 42.9 m3/s, peak 387.9 m3/s) and Ritchie et al. (2018) / East et al. (2015) Elwha aggradation and coarse mouth-delivery benchmarks; bottom ETM SSC amplification ratio and null-point colocation.

## Results

Salinity-gated flocculation formed a 142.8 mg/L bottom ETM peak (3.17x the 45.0 mg/L river input) colocated with the bottom velocity null zone, compared to 61.5 mg/L (1.37x) without flocculation.

Two-speed MPM bedload produced +0.545 m (+0.588 m with BioSideCar alder) lower-Elwha aggradation versus +0.040 m for single-speed washload, and external BioSideCar alder retained +52.8% higher Year-5 bar elevation (0.081 vs 0.053 m).

Uniform 18 mm MPM transported 1 Mt of coarse load to the mouth only 21 days behind washload fines (observed lag 480-760 days).

## Physics

Salt-wedge null-zone ETM flocculation (3.17x trapping) and bedload aggradation (+0.55-0.59 m) supported; single-d50 MPM lacks bimodal sand/cobble hiding needed for multi-year gravel wave lag.

## Prediction

Captures lower-river aggradation order of magnitude (+0.59 m vs 0.04 m washload-only) and 2.3x ETM amplification, but under-predicts coarse mouth arrival lag (21 d vs 480-760 d observed).

## Decision

Promote salinity-gated ETM flocculation settling in 2-layer transport; upgrade #277 coarse bedload from single-d50 MPM to a 2-fraction sand/gravel Wilcock-Crowe hiding/armoring law while keeping alder locking inside BioSideCar.

## Limitations

Uniform d50 = 18 mm MPM omits cobble surface armoring and sand-gravel hiding exponents (Wilcock & Crowe 2003).

Strict low-flow bar-exposure gating kept Year-5 alder state modest (0.0619), slightly increasing Years 3-5 rework of thicker stored bars (+10.4%).

## Reproduction

python3 tools/validation/elwha_twospeed_sediment_etm_c6_20261208/run_c6.py

## Record history

- 2026-12-08 · Pre-registered elwha-twospeed-sediment-etm-c6-20261208 prior to execution.
- 2026-12-08 · Completed 5-yr Elwha USGS 12045500 and 2-layer ETM runs; documented Wilcock-Crowe hiding requirement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/elwha-twospeed-sediment-etm-c6-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/elwha-twospeed-sediment-etm-c6-20261208.json)
