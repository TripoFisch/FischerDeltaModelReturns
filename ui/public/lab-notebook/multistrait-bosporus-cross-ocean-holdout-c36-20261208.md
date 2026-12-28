# Zero-math-retune 5-strait cross-regime holdout: Istanbul Bosporus two-sill exchange, Puget Sound, NY Narrows, and Golden Gate (C36)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/multistrait-bosporus-cross-ocean-holdout-c36-20261208.html) · Salt wedge and vertical structure · 2026-12-09 · completed

Executed a strict anti-overtuning zero-math-retune holdout across Istanbul's Bosporus (0% tide, 20-psu density jump, two sills), Puget Sound Admiralty Inlet (PUG1501), New York Verrazzano Narrows (NYH1905), and wide Chesapeake Entrance (#293). Caught TWO major overtuning/math traps: (1) Blind Puget Sound and NY Narrows both had faster surface than deeper currents, proving Golden Gate's -2.5 m dip is a local headland eddy (a hardcoded GG dip artificially slows wide Chesapeake mouths by -11.4% vs -0.3% for H/W aspect scaling); (2) On Bosporus, frozen 2L Layered spontaneously reproduced bidirectional counter-flow (1.79 m/s south top, 0.86 m/s north bottom), northern interface depth (-44.05 m vs -44..-36 m obs), and 97% Lodos storm 'Orkoz' stall (38,100 -> 1,114 m3/s), while exposing 2.2x calm-day upper over-flow (44,000 vs 16,000-21,500 m3/s obs) due to missing map bend/squeeze form drag (-> fixed in C37!).

## Question

With zero math constants retuned (environment inputs only), does our strait solver transfer to Istanbul's zero-tide Bosporus, Puget Sound, and NY Narrows?

## Method

Ran untouched compiled 2L Layered on 31-km Bosporus geometry (Black Sea +0.33 m/17.8 psu vs Marmara 0.00 m/38.0 psu) and scored multi-bin NOAA PORTS PUG1501, NYH1905, SFB1201.

## Measured

Jarosz et al. (2011) NRL 7-month Bosporus sill ADCP moorings & Gregg & Ozsoy (2002); NOAA PORTS PUG1501, NYH1905, SFB1201.

## Results

Bosporus zero-retune: spontaneous bidirectional exchange (17.8 psu south at 1.79 m/s over 38.0 psu north at 0.86 m/s), north interface -44.05 m (obs -44..-36 m), South Sill G^2=0.86, Lodos storm choke -97.1% (38,100 -> 1,114 m3/s).

Bosporus calm upper discharge 44,000.6 m3/s (2.2x above 16,000-21,500 m3/s obs) pinpointed missing Yenikoy/Kandilli 80-deg bend & Rumeli squeeze form drag (-> fixed in C37).

Puget Sound PUG1501 (0.949 m/s at 2.7 m vs 0.738 m/s at 7.6 m) and NY Narrows NYH1905 (0.480 vs 0.376 m/s) confirmed surface-fastest profiles outside local headland eddies.

## Physics

Two-layer baroclinic hydraulics captures zero-tide Bosporus counter-exchange and Orkoz wind blocking out-of-the-box, while exposing missing map bend/contraction form drag.

## Prediction

Nails Bosporus northern interface (-44.05 m) and 97% Lodos wind choke; prevents -11.4% wide-strait surface bias; motivates C37 map bend/squeeze form-drag fix.

## Decision

Reject global Golden Gate velocity-dip constants; add pure map-derived bend & Borda-Carnot squeeze form drag in layered.rs (#293 -> verified in C37).

## Limitations

Straight-pipe Manning friction without map bend/contraction form drag over-passes discharge in sharp S-bend straits (resolved directly in C37).

## Reproduction

python3 tools/validation/multistrait_bosporus_cross_ocean_holdout_c36_20261208/run_c36.py

## Record history

- 2026-12-09 · Pre-registered multistrait-bosporus-cross-ocean-holdout-c36-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for multistrait-bosporus-cross-ocean-holdout-c36-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/multistrait-bosporus-cross-ocean-holdout-c36-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/multistrait-bosporus-cross-ocean-holdout-c36-20261208.json)
