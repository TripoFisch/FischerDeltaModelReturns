# How far from Discovery Bay does the earlier salt discrepancy travel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-distance-20261229.html) · Discovery Bay · 2026-12-29 · completed

The local salt signal improved 11 of the next 13 affected periods. It also doubled a final-day error at Holland Cut. No tested wider spread passed all safeguards.

## Question

Do stations beyond the original five benefit from the same earlier signal without using measurements there?

## Method

Use frozen route distances, the preceding two-period signal and three spatial alternatives. Compare untouched outer sites separately.

## Measured

Every eligible station, the next five, all outer and held sites, individual lead losses and aligned competitor periods.

## Results

The original five lie within 13.27 km of the modeled openings by network route. Among the next five the same offset reduced mean error from 107.49 to 93.78 µS/cm across 28 total periods. Thirteen changed and 11 improved. The outer-station average over all 207 periods beyond the five nearest fell from 478.91 to 477.06.

Applying the signal to the next five brought the number beating a held reading from the unchanged 96 to 105 of 231. Eight lead checks lost over 5%. At Holland Cut on the November 19 final day error worsened 107%. At Grant Line Canal on days one and two of the same period it worsened 51%.

Exponential taper gave mean regional error of 428.83 against the unchanged 433.93 µS/cm. It beat holding 109 times and QUAL 15 of 21 times against 14 originally. At the common QUAL points its mean was 843.85 against 859.41. However 114 supported lead comparisons lost over 5%. Turner Cut on November 2’s first two days worsened 250%.

The undiminished negative control also reached 15 QUAL wins but incurred 164 lead losses over 5%. All three outward transfers failed on all four original hydraulic configurations.

## Physics

Shortest distance alone ignores flow direction, source history, switching pumps and different mixing paths. A common discrepancy can be useful at one site and harmful in a neighboring branch.

## Prediction

The better averages and some apparent competitor wins are offset arithmetic on conditional periods. The selected measurements and failed lead checks preclude a genuine forecast or model victory.

## Decision

Reject all three geographic extensions. Compare the contributing water at Holland Cut and Grant Line Canal with the donor routes before testing a physical alternative.

## Limitations

A minimum path length is a proxy. It contains no flow direction or seasonal travel time. The translated sensor predictions remain diagnostic.

## Reproduction

Run python inlet_memory.py followed by python inlet_distance.py. The latter checks the original route file by its digest, repeats the previous local result unchanged and compares outer stations separately.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Completed the independent spatial challenge. Kept full lead vetoes even where total competition wins increased.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-followup-distance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-followup-distance-20261229.json)
