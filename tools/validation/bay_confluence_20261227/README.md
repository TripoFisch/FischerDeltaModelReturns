# From Colusa to the head of the Delta

December 27, 2026 UTC. Four preregistered local studies. Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with preceding watershed repairs and [the experimental Wilkins calculation](../bay_wilkins_20261227/README.md). No model defaults changed.

## Two junctions, two different tests

At Verona, start with measured discharge. Add the change already moving down from Wilkins, then the contributions from the Feather below Yuba and the Bear, each delayed by its own path. Once the latest Wilkins observation arrives, the relay can also use the change from Colusa. It contributes nothing before then. Use the central wave speed and pre-April section fits from [the prior budget](../river_budget/README.md). No tributary flow fell outside the fit ranges. Gridley remains an old upstream proxy for the lower Feather. Storage, backwater, bypasses and diversions can alter the response.

At Freeport the instantaneous discharge can reverse with the tide. Take the last 100 quarter-hour readings including issue. For each upstream source add its delayed change from that same 25-hour mean to the next block mean. Compare only full blocks with all 100 observations. The 13 nonoverlapping blocks reach hour 325. No tide was added back. Neither target was present in the short upper-river provider file.

| Archive | Verona first transit pairs | Hold RMS | Wilkins only | Add Feather | Also Bear |
| --- | ---: | ---: | ---: | ---: | ---: |
| April | 719 | 38.48 | 31.75 | 15.90 | 14.60 |
| May through October | 10,748 | 6.28 | 5.63 | 7.76 | 7.76 |
| November through Dec 3 | 1,577 | 14.40 | 8.98 | 8.63 | 8.51 |

All values are discharge errors in m³/s. The warm-season tributary calculation increased RMS up to 67.37% against Wilkins alone. It fails the timing check. Carrying Colusa onward after the Wilkins signal reduced both RMS and MAE in the second transit with and without those streams in every period, including the warm one. Holding wins some individual comparisons. A gain relative to the same chain does not make its tributary inputs reliable.

| Archive | Freeport first blocks | Hold previous mean | Hold raw reading | Verona | Verona plus Fair Oaks |
| --- | ---: | ---: | ---: | ---: | ---: |
| April | 48 | 135.49 | 87.00 | 72.03 | 58.00 |
| May through October | 681 | 13.65 | 76.86 | 8.68 | 8.18 |
| November through Dec 3 | 82 | 40.85 | 98.56 | 29.98 | 30.11 |

These are matching local comparisons. Two and thirteen warm and November block predictions respectively carry a negative raw observation. All predicted net flows remained nonnegative. On the smaller common network panel, including Colusa raised late November RMS from 208.40 to 224.99 in blocks 7–13. Using Verona plus Fair Oaks alone reached 218.51, below the five percent loss limit. Across all blocks in November this local method worsened RMS from 154.52 to 159.33 even as MAE improved. Test the actual downstream response before adopting anything.

## Scope and verification

- Four issues per day, 72, 708 and 102 total starts in the three archives. Of these, 16, 652 and 46 respectively have time for all 336 hours. Complete records are rarer. For example 328 estimated Verona samples were rejected in April. See `assessment.json` for missing anchors, gaps, the paired counts in each panel, lead intervals, delays, means and all adverse results. Individual starts overlap and receipt times are unknown. Previously studied observations can include later revisions.
- Exact delayed knots preserved the six signed input pulses separately and together. The totals were 25,200 m³ at 900 seconds and 50,400 m³ at 1,800 seconds. Complete constant inputs, a missing interval and altered later measurements test zero response, gap handling and the cutoff. This is a change budget only.
- With the Python model environment from the repository root run `PYTHONPATH=python python -B tools/validation/bay_confluence_20261227/verify.py`. Keep neighboring bay_clock, bay_arrivals, bay_wilkins, river_budget and river_operations studies in place. Use `junctions.py /srv/fdmr-compute` and `sections.py /srv/fdmr-compute` in an empty isolated research directory with the original read-only archives for fresh extraction. The first local digest check stopped on different line endings. The exact stored reference and the research copy were identical after parsing, including every measurement. Restoring CRLF exactly reproduced the prior SHA256. The verifier checks that digest without changing the historical file.
- The guest extraction took one second with peak 33,124,352 bytes. The section check took under a second with peak 16,560,128 bytes. The calculation took four seconds with peak 69,529,600 bytes. Both machines recomputed both reports. The guest ran 82 regression tests and verification in 11 seconds with peak 124,719,104 bytes. All ran offline.
