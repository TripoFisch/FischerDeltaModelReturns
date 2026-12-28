# From the Martinez boundary to the north Delta

Two registered studies on December 27, 2026 UTC. Local Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` with earlier watershed changes. The Martinez tide itself was close in amplitude. The larger discrepancies appeared farther up the Sacramento. This study does not identify the cause.

## What entered the model?

The sole archived water-level boundary joins the downstream end of channel 441 at DWR node 361. The November 19 noon UTC issue ends December 3 at 08 UTC. The gauge supplied 986 of 1,328 quarter hours, or 74.25%. The largest gap was an hour. No stage substitution was run because the plan required 95% coverage.

The input exceeded the gauge by a median 11.12 cm. The common-clock RMS difference was 14.7 cm, or 8.6 cm after removing their means. The measured 12.4206-hour amplitude was 59.5 cm. The model input had 97.1% of that amplitude and peaked about seven minutes early. A 23.9345-hour component and a trend were fitted simultaneously. These are short-window tidal components.

## What changed upstream?

The second column below gives DSM2 water-level amplitude divided by measured amplitude at each gauge, using that gauge's whole record. The final column uses only the 802 quarter hours shared by all seven sites. It divides the local model-to-gauge ratio by the Martinez ratio on the same clock. One means that the local amplitude error, as a proportion, matches the boundary.

| Location | Local ratio | Local pairs | Relative to Martinez on shared hours |
| --- | ---: | ---: | ---: |
| Martinez | 0.971 | 986 | 1.000 |
| Antioch | 0.885 | 861 | 0.911 |
| Rio Vista | 1.033 | 861 | 1.066 |
| Delta Cross Channel | 1.552 | 1,327 | 1.615 |
| Georgiana Slough | 1.331 | 1,328 | 1.471 |
| Sacramento above the cross channel | 1.332 | 1,267 | 1.495 |
| Freeport | 0.951 | 1,325 | 1.169 |

Station availability affects the ratios. Relative to Martinez using just their paired hours the Sacramento and Freeport ratios were 1.440 and 1.100. At Freeport and above the cross channel the reference endpoints matched the [earlier water extraction](../bay_fork_water_20261227/README.md) exactly. Sturgeon's corresponding whole-record ratios were 0.951 and 1.333. No Sturgeon level was supplied at the other inland sites in that extraction.

The Delta Cross Channel had 934 discharge matches with a gap of 98.5 hours. Its reference discharge amplitude was about 35% of the small measured 6.64 m³/s component. Gate operation may change across a gap. Timing of such a weak flow signal cannot establish a gate schedule. The score file includes all discharge and stage results, holding where available and the missing stations. Only level variations can be compared inland because the datums differ. Some locations use existing conductivity station channel assignments. The endpoint average is a proxy for a specific gauge cross section.

## Reproduction

In the model environment run `PYTHONPATH=python python -B tools/validation/bay_martinez_head_20261227/verify.py`. Re-extraction requires `extract.py SNAP` in an empty bounded research folder using the original nov19-frozen archive and the earlier studies. Two initial checks stopped before writing output because the transport array index was confused with an external node number. The successful check reads the sole external stage node from the archive and confirms the entire assigned endpoint series directly. The numeric network slot is 364 and the external identifier is 361.

All 53 historical files passed verification before and after. The input manifest, native and driver hashes match the previous hydraulic study. Guest extraction took six seconds and peaked at 659,111,936 bytes. Both machines verified the scores. The second guest check included 91 regression tests in five seconds with peak memory of 100,298,752 bytes.