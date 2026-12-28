# Self-diagnosing digital twin real-time Bayesian multi-hypothesis fault and BioSideCar/ice attribution on 32 vCPUs (C27)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/self-diagnosing-digital-twin-32core-c27-20261208.html) · Data assimilation and ensemble forecasting · 2026-12-09 · completed

Built and validated a 32-core parallel Bayesian Self-Diagnosing Digital Twin executing 32 compiled SaintVenant + BioSideCar + ice.rs hypothesis rollouts in 0.223 s (223 ms latency) across 60 blind noisy episodes (1.5 cm stage noise, 30 uS/cm EC noise, continuous off-grid severities) spanning 5 operational classes (nominal, unreported gate closure, unmetered siphon/diversion, SAV weed choking, frazil ice jam, #223). Achieved 100.0% (60/60) Top-1 root-cause attribution already at +3h, 0.0% nominal false-alarm rate, Brier score 0.0000, and continuous off-grid fault-severity inversion R^2 = 0.9597 (MAE = 0.0339).

## Question

Can 32 parallel compiled hydraulic/BioSideCar/ice workers attribute noisy multi-gauge anomalies across 5 physical root causes in sub-second real time?

## Method

Evaluated 32 parallel compiled SaintVenant + transport + BioSideCar + ice.rs rollouts across 60 randomized noisy 24-h episodes.

## Measured

60 blind noisy multi-gauge stage & EC episodes across 5 fault/environmental classes with off-grid continuous severities.

## Results

32-worker parallel diagnosis latency: 0.223 s (223 ms).

Blind Top-1 accuracy: 100.0% (60/60) at +3h, +6h, +12h, and +24h; 0.0% false-alarm rate; Brier score 0.0000.

Continuous off-grid severity inversion: R^2 = 0.9597, MAE = 0.0339.

## Physics

Distinct spatial/multi-variable signatures (upstream- rise/downstream-drop gate closure vs symmetric stage+EC siphon vs gradual reach drag vs winter roof) separate cleanly.

## Prediction

100.0% (60/60) blind +3h Top-1 accuracy, 0.0% false alarms, R^2 = 0.9597 severity recovery in 223 ms.

## Decision

Retain 32-worker Bayesian multi-hypothesis inverter and validate blind on real historical USGS/CDEC events (-> C32).

## Limitations

Synthetic Gaussian sensor noise; real-world historical non-Gaussian river/estuary rating anomalies tested in follow-up C32.

## Reproduction

python3 tools/validation/self_diagnosing_digital_twin_32core_c27_20261208/run_c27.py

## Record history

- 2026-12-09 · Pre-registered self-diagnosing-digital-twin-32core-c27-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for self-diagnosing-digital-twin-32core-c27-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/self-diagnosing-digital-twin-32core-c27-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/self-diagnosing-digital-twin-32core-c27-20261208.json)
