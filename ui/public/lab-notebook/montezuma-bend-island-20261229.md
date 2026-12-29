# Combine channel bends with five surveyed marsh entrances

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-island-20261229.html) · Suisun Marsh · 2026-12-29 · completed

On six replays the mapped marsh and channel turns together reduced National Steel flow error by 23% and regional conductivity error by 3.5%. Two marsh stations lost accuracy on November 2.

## Question

Can the mapped island and a fixed turn loss preserve the gains of both without harming conductivity farther away?

## Method

Combine the original bend calculation with the same three physical 45 m grids. Freeze the pilot screen before the additional three dates.

## Measured

Pressure timing, water level, National Steel flow, regional conductivity, last readings and matched historical DSM2 conductivity.

## Results

Each combination improved the timing of water levels and National Steel flow on all six dates. The shallow island cut mean phase error from 22.33 to 13.05 minutes and flow error from 78.52 to 60.28 m³/s.

Mean conductivity error fell from 433.93 to 418.63 µS/cm across 233 station windows and from 1,402 to 1,197 across the 17 marsh windows. The changes beat either ingredient alone. At Roaring River, error still rose 15.9% in the November 2 replay and 29.0% on days 3–5.

Beldon Landing improved in five of six supplemental windows. On November 2 error increased from 3,347 to 3,681 µS/cm. Newly recovered November 19 readings also showed losses at Roaring River and National Steel.

Sturgeon still beat DSM2 at 14 of 21 paired records. It averaged 853.07 µS/cm against 859.41 for DSM2 and 1,266.42 for holding the last reading. On the broader set it still beat the last reading on only 96 of 231.

## Physics

All five openings exchanged water under both bed assumptions, and the budgets closed within one part per million. Inlet depths and the bend resistance still have appreciable uncertainty.

## Prediction

Each combination missed the local salt checks. No evidence of a new operational advantage against DSM2.

## Decision

Keep the paired geometry in research and isolate the November salt losses. Leave released settings unchanged.

## Limitations

No untouched validation period. The data use reconstructed boundaries, and the gate operating assumptions are held fixed.

## Reproduction

Use the six unmodified development packages and the environment from the 45 m terrain trials. For each of oct03, aug19 and nov02 run python -Bu bend45.py CASE barct reedct deepct. Run python -Bu bend45.py pilot before the same three profiles on sep03, oct18 and nov19. Complete with python -Bu bend45.py review. Use a fresh output directory.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed all 18 paired hydraulic and salt replays, supplemental checks and both-floor decision.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-bend-island-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-bend-island-20261229.json)
