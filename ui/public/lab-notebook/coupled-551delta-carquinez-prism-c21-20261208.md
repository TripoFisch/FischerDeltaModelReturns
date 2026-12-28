# Upstream Delta tidal-prism SaintVenant coupled via Anderson AA(m=3) to surveyed -27.5 m Carquinez 2L/3L (C21)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/coupled-551delta-carquinez-prism-c21-20261208.html) · Delta salinity · 2026-12-09 · completed

Coupled the surveyed -27.5 m Carquinez-Suisun 2L/3L PortSplitMinmod + shoal block via Anderson AA(m=3) (3.06 iters/step) to an upstream SaintVenant Delta tidal-prism network (#289). Restored USGS tidal-flow correlation from r=0.07/0.00 (standalone C13-A) to r=0.89 at Rio Vista and r=0.95 at Jersey Point, more than doubled blind Port Chicago mean EC (1,756 -> 3,857 uS/cm, -24.9% RMSE vs standalone), and slashed 1D's Jersey Point over-intrusion bias by 93.0% (+939 -> +66 uS/cm on winA) and 86.7% (+2,923 -> +390 uS/cm on blind winB), while diagnosing that a 4-channel lump Delta supplies only 43% (1,234 / 2,875 m3/s) of full 551-channel tidal prism (-> C28/C37).

## Question

Does coupling surveyed -27.5 m Carquinez 2L/3L to an upstream SaintVenant Delta tidal-prism network resolve standalone Port Chicago under-intrusion?

## Method

Coupled surveyed -27.5 m Carquinez-Suisun 2L/3L + Grizzly/Honker/Sherman shoals to upstream SaintVenant Delta network via AndersonCoupled AA(m=3).

## Measured

USGS 15-min tidal flow & EC at Rio Vista (11455420), Jersey Point (11337190), Mallard/Port Chicago (11455508), and Benicia (11455780).

## Results

Tidal-flow correlation r jumped 0.0728 -> 0.8899 (Rio Vista) and -0.0005 -> 0.9470 (Jersey Point).

Blind winB Port Chicago EC rose 1,755.9 -> 3,856.8 uS/cm (RMSE 9,486.0 -> 7,125.3 uS/cm, -24.9% vs standalone).

Jersey Point bias vs coupled 1D fell +939.3 -> +66.2 uS/cm (winA, -93.0%) and +2,922.7 -> +389.9 uS/cm (winB, -86.7%).

## Physics

Upstream Delta tidal-prism sloshing drives gravitational exchange through Carquinez while Ri_g braking prevents interior over-dispersion.

## Prediction

Cuts blind Port Chicago RMSE -24.9% vs standalone C13-A and Jersey Point over-intrusion bias -86.7% to -93.0% vs 1D; 4-channel surrogate still under-pumps Port Chicago vs 1D.

## Decision

Follow up in C28 and C37 with full 18-branch/7-basin Delta prism ( separating deep ship channels from vegetated islands) and map bend/squeeze form drag.

## Limitations

4-channel lump Delta placed SAV roughness onto the main SJR channel, capturing only 43% of observed Jersey Point tidal flow std (1,234 vs 2,875 m3/s); resolved in C28.

## Reproduction

python3 tools/validation/coupled_551delta_carquinez_prism_c21_20261208/run_c21.py

## Record history

- 2026-12-09 · Pre-registered coupled-551delta-carquinez-prism-c21-20261208 prior to execution on runpod-bay.
- 2026-12-09 · Completed execution and blind verification for coupled-551delta-carquinez-prism-c21-20261208.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/coupled-551delta-carquinez-prism-c21-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/coupled-551delta-carquinez-prism-c21-20261208.json)
