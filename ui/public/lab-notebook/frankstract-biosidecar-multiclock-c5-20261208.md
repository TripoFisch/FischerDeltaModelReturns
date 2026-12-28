# Franks Tract 2D CSTARS SAV drag and isolated BioSideCar season/month/lunar multi-clock (C5)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/frankstract-biosidecar-multiclock-c5-20261208.html) · Delta: transport implementation and observation operators · 2026-12-08 · completed

Coupled 1,359-cell (100 m) 2D Franks Tract shallow-water hydrodynamics (surveyed bathymetry) to an strictly external multi-clock BioSideCar incorporating UC Davis CSTARS airborne SAV cover (mean 74.8%), calendar season/month, 29.53-day synodic lunar phase, 14.77-day spring-neap resuspension-clarity windows, and flow-relative fast triggers at 0.225% CPU overhead with zero biology in the core solver. Peak summer spatial SAV drag (state 0.8713) cuts excessive southward Old River export net flow by 26.5% (+295.4 -> +217.2 m3/s) and redirects +68.6% more flow northward via Old River at Quimby, while spring-neap neap clarity windows shift SAV emergence by -132 days versus lunar-blind mean turbidity.

## Question

Can regional vegetation cover, seasonal/monthly phenology, lunar spring-neap clarity & STST migration cycles, and flow-relative fast biological triggers be strictly encapsulated inside BioSideCar (<1% CPU overhead, zero core solver contamination) while improving 2D Franks Tract summer breach-flow partitioning (#41) and multi-clock fidelity?

## Method

Built a 7-day coupled 1D-2D Franks Tract model (1,359 wet 100 m cells, 13.59 km2, from regions/sf-bay-delta/bathymetry/franks_tract.json joined across 5 perimeter breaches to 7 surrounding tidal channels) receiving only pure numerical drag_per_m and cover arrays from BioSideCar.

Compared four arms after 48-hour tidal spin-up: (1) winter dormant BioSideCar (Jan 15, state 0.0944), (2) peak summer CSTARS spatial BioSideCar (Jul 24, state 0.8713, drag 0.06 1/m at full cover), (3) uniform scalar Manning bump (+0.025), and (4) bare bed.

Ran a 365-day spring-neap lunar clarity vs. lunar-blind SAV emergence test, a 30-day 5,000-parcel lunar-nocturnal STST benchmark, flow-relative fast triggers (diurnal Water Buffalo disturber, 36-h storm scour, Lazy Manager herbicide BOD pulse), and a 1,359-cell CPU overhead audit.

## Measured

UC Davis CSTARS airborne spectroscopy SAV map (regions/sf-bay-delta/vegetation/franks_tract.json), DWR/USGS sounded bathymetry, and measured summer open-tract net flows from regions/sf-bay-delta/experiments/false-river-barrier-2021/measured.csv.

Breach-by-breach Eulerian residual net flows, RMS tidal flows, tidal prism, e-folding flushing time, 365-day SAV biomass emergence day, 5,000-parcel STST estuarine retention, Streeter-Phelps DO response, and BioSideCar wall-clock CPU percentage.

## Results

BioSideCar multi-clock evaluation across all 1,359 wet cells took 0.0641 s over 7 simulated days versus 28.425 s for 2D shallow-water hydrodynamics (0.225% CPU overhead, zero biological state or taxonomy in SaintVenant/Flooded).

Summer spatial CSTARS SAV drag (Jul 24 state 0.8713) cuts West False River through-tract net jet by 47.6% (+317.6 -> +166.5 m3/s), reduces southward Old River (OSJ) export net flow by 26.5% (+295.4 -> +217.2 m3/s), increases northward Old River at Quimby outflow by 68.6% (-117.7 -> -198.5 m3/s), and outperforms a uniform Manning bump (+230.1 m3/s OSJ).

Coupling the 14.77-day lunar spring-neap cycle shifts SAV 50%-biomass emergence by -132 days (Day 233 vs never reaching 50% under identical annual-mean lunar-blind SSC), and lunar-nocturnal March STST raises 30-day estuarine retention from 0.0% (-286.2 km) to 100.0% (+75.7 km).

Flow-relative fast clocks verified 99.5% mat removal under a 36-h storm scour (0.90 -> 0.0041), diurnal herd wallowing blockage (32%) + 190 mg/L turbidity pulse, and a 7.96 mg/L acute BOD pulse from chemical spraying versus 0.0 mg/L for mechanical clearing.

## Physics

Supported: spatial CSTARS interior SAV mats redirect tidal flow around open perimeter leads (+68.6% ORQ, -26.5% OSJ), and 14.77-day neap sediment-settling windows unlock benthic photosynthesis (16.4% vs 1.0% bed light) missed by lunar-blind averages.

## Prediction

Reduces Franks Tract southward Old River (OSJ) net-flow overprediction bias by 26.5% in summer while naturally relaxing in winter (state 0.0944), at 0.225% CPU overhead; standalone idealized outer boundary stages still leave residual #41 gap.

## Decision

Promote season/month/lunar (lunar_phase + spring_neap_index) and multi-rate clock extensions strictly inside the optional BioSideCar plugin, maintaining 100% zero-biology isolation in core SaintVenant/shallow2d solvers.

## Limitations

Suite C5-A drove the 5 outer perimeter channels with idealized Central Delta M2+K1 harmonic phase/export-drawdown boundaries rather than a full 551-channel DSM2 tidefile; while spatial SAV reduces southward OSJ flow by 26.5%, it does not by itself reverse net flow direction (#41).

In the single-reach normal-depth diagnostic for MobileDisturber, 32% blockage + +0.055 Manning n on a 1.5e-4 slope overstates steady normal-depth backwater (+2.58 m) relative to a short 200 m transient herd wallow where backwater M1 drawdown spreads longitudinally.

## Reproduction

python3 tools/validation/frankstract_biosidecar_multiclock_c5_20261208/run_c5.py

## Record history

- 2026-12-08 · Pre-registered frankstract-biosidecar-multiclock-c5-20261208 as running prior to execution.
- 2026-12-08 · Completed 2D Franks Tract CSTARS SAV ablation, lunar spring-neap & STST multi-clock tests, and <0.25% CPU isolation audit.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/frankstract-biosidecar-multiclock-c5-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/frankstract-biosidecar-multiclock-c5-20261208.json)
