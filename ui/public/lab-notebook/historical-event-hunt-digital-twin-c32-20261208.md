# Blind real-world historical anomaly hunt with 32-core Digital Twin on 2021 False River, 2024 Yolo, and 2024 ice jams (C32)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/historical-event-hunt-digital-twin-c32-20261208.html) · Data assimilation and ensemble forecasting · 2026-12-09 · completed

Tested C27's 32-core Bayesian Self-Diagnosing Digital Twin BLIND on 3 real historical agency datasets (#223, #208, #170): (1) Without any air-temperature inputs, blind stage-discharge inversion pinpointed winter river freeze-up ice jams on both Yellowstone MT (2023-12-30, 0.799 m roof, stage RMSE -82.0%: 0.6505 -> 0.1172 m) and Aroostook ME (2023-12-08, 0.883 m roof, stage RMSE -79.5%: 0.7207 -> 0.148 m) with 0 open-water false alarms; (2) Withholding USGS 11453000 Yolo Bypass completely, Verona-to-Freeport stage-clamping tracked the withheld Feb 2024 Fremont Weir spill hydrograph at r = 0.6112 while revealing intervening American River inflow bias; (3) On 2021 False River daily EC alone (BET/BAC/FAL), RMSE dropped 301.73 -> 255.62 uS/cm in 70 ms while exposing daily-EC vs tidal-flow identifiability.

## Question

Can the 32-core parallel Digital Twin blindly detect and invert real historical river freeze-up jams, unmeasured weir spills, and barrier closures from raw USGS/CDEC gauges?

## Method

Ran 32-worker parallel Bayesian hypothesis inversion blind on 2021 False River measured.csv, 2024 USGS Verona/Freeport (withholding 11453000), and 2023-24 winter Yellowstone/Aroostook stage-discharge.

## Measured

DWR/EDI 2021 False River measured.csv; USGS 11425500, 11447650, and withheld 11453000 (Jan-Mar 2024); USGS 06329500 & 01017000 15-min stage/flow (Nov 2023 - Feb 2024).

## Results

2024 Winter Ice Jams (0 air-temp inputs): Yellowstone RMSE 0.6505 -> 0.1172 m (-82.0%, 0 Nov false alarms); Aroostook 0.7207 -> 0.148 m (-79.5%, 0 Nov false alarms).

2024 Yolo Fremont Weir (11453000 withheld): blind spill correlation r = 0.6112; unsubtracted intervening American River flow shifted absolute crest threshold.

2021 False River Barrier (70 ms): BET/BAC RMSE [301.73, 255.62] uS/cm; daily EC alone favored H3_unmetered_ag_return_drain, proving tidal-flow phase is needed for structural barrier separation.

## Physics

Winter floating-ice roofs and lateral weir stage-clamping leave distinct stage-discharge signatures; daily-mean interior EC freshening requires paired tidal-flow phase to separate barriers from return drains.

## Prediction

Cuts blind winter stage RMSE -82.0% (Yellowstone) and -79.5% (Aroostook) with 0 open-water false alarms, and tracks withheld 2024 Yolo spill at r=0.6112.

## Decision

Promote 32-worker operational stage-discharge ice/weir attribution (#223) and require tidal-velocity phase sensors when distinguishing Delta barrier closures from agricultural drains.

## Limitations

Daily-mean interior EC without False River tidal-flow amplitude is non-identifiable between structural barrier closure and local drain shifts; Verona-to-Freeport budget needs American River subtraction.

## Reproduction

python3 tools/validation/historical_event_hunt_digital_twin_c32_20261208/run_c32.py

## Record history

- 2026-12-09 · Pre-registered historical-event-hunt-digital-twin-c32-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for historical-event-hunt-digital-twin-c32-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/historical-event-hunt-digital-twin-c32-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/historical-event-hunt-digital-twin-c32-20261208.json)
