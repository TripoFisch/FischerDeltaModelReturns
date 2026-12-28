# Elevation-zoned adjacent terrain and land-cover profiles across steep canyon hillsides, Amazon varzea, and odd floods vs blind AI (C39)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/terrain-profile-gorge-amazon-overbank-vs-ai-c39-20261208.html) · Cross-region generalization · 2026-12-09 · completed

Validated one unified map-driven elevation-zoned adjacent terrain & land-cover profile Profile(z) across steep canyon hillsides, Amazon varzea jungle flood stage, and real unseen USGS overbank floods vs a blind gauge-trained AI emulator (#295): (1) In a deep 38-deg gorge climbing +10 m into boulder talus and hillside conifers (width growth only +18.2%), wall-edge vortices slowed the core -27.09% and multiplied longitudinal shear dispersion 4.62x; (2) At Amazon +10.5 m flood stage across 42 km of submerged varzea jungle, width expanded 12.02x, damping wave celerity -91.64% and trapping 67.93% of fine silt; (3) On 942 real USGS Sacramento days (trained strictly <P75 in-bank, tested blind on top-10% odd atmospheric-river floods), Physics + Mapped Land Profile cut unseen odd-flood stage RMSE by 34.01% vs Blind AI (2.0922 -> 1.3807 m)!

## Question

Does integrating mapped adjacent terrain and land-cover profiles Profile(z) capture both steep canyon hillside climbs and floodplain breakouts while beating blind AI on unseen 'odd' floods?

## Method

Solved Knight-Shiono 2-zone momentum + Chikwendu shear dispersion on 38-deg boulder/conifer gorge and 42-km Amazon varzea; trained 64-unit Tanh AI vs mapped-profile physics on <P75 USGS Sacramento days (2021-2024) and scored blind on >=P90 floods.

## Measured

USGS 11425500 (Verona stage), 11447650 (Freeport flow), and 11453000 (Yolo flow) across 2021-10-01 to 2024-05-01; Amazon Manaus-Obidos flood benchmarks.

## Results

Steep Canyon Hillside (+10 m, width +18.2%): core/edge velocity 4.161 vs 1.211 m/s, dispersion jumped 4.62x.

Amazon Varzea (+10.5 m): width expanded 12.02x (forest u=0.102 m/s vs core 2.437 m/s), celerity damped -91.64%, silt trapped 67.93%.

Unseen Top-10% USGS Sacramento Odd Floods (n=95 d): Blind AI RMSE 2.0922 m (worst peak error 5.795 m) vs Physics+LandProfile 1.3807 m (worst 1.847 m, -34.01%).

## Physics

Knight-Shiono lateral vortex shear and mapped bank/floodway geometry predict out-of-sample regime breaks at tree-lines and weir crests that in-bank-trained AI cannot extrapolate.

## Prediction

Cuts unseen top-10% real USGS Sacramento odd-flood stage RMSE by 34.01% (2.0922 -> 1.3807 m) vs blind AI.

## Decision

Extend network_build to extract elevation-zoned adjacent terrain & land-type profiles up to +12 m above bankfull (#295).

## Limitations

Daily-averaged Sacramento flood waves smooth sub-daily flood-crest phase; 15-min SaintVenant dynamic routing with DEM profiles (#295) will further sharpen arrival timing.

## Reproduction

python3 tools/validation/terrain_profile_gorge_amazon_overbank_vs_ai_c39_20261208/run_c39.py

## Record history

- 2026-12-09 · Pre-registered terrain-profile-gorge-amazon-overbank-vs-ai-c39-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for terrain-profile-gorge-amazon-overbank-vs-ai-c39-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/terrain-profile-gorge-amazon-overbank-vs-ai-c39-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/terrain-profile-gorge-amazon-overbank-vs-ai-c39-20261208.json)
