# Channel routes and forecasts, 26 December 2026

The [predeclared checks](protocol.md) compared the ten looped routes with Git commit `b37cc673`. [Full results](results.json) include every December window, the flood check, file clocks, forecast pairs and input hashes. The accepted changes leave the 2.1.1 historical scorecard grades unchanged.

## What changed in the flow model

All 264 channel walks in the eight tidal networks pass the intersection check. Ten revisited vertices. Three more crossed between vertices at Saratoga North, Malamocco–Pellestrina and Chioggia–Pellestrina. A check at the stored precision of one millionth of a degree also caught a midpoint touch inside the Wax Lake loop.

We split the original segments where they intersect and took the shortest connected route between the existing endpoints. No station changed channel or section index. Display paths, junctions and independently routed rivers are unchanged. A shorter walk changes travel time, friction and storage if used as a solver distance. We adopted that change only for `atch-basin-cyp` and `wax-lake-outlet`, redistributing their existing synthetic sections. The other eleven keep their prior effective hydraulic lengths. The new `route_length_m` and `length_basis` fields on corrected walks make this distinction explicit. The builder rejects loops before sampling sections and on cache hits.

### Paired December replay

Root mean square error in m³/s, pooling the same readings across three seven-day periods.

| Downstream gauge | Readings | Original | Two changes together | Error reduction |
|---|---:|---:|---:|---:|
| Belle Chasse | 1,995 | 816.6 | 816.6 | 0% |
| Wax Lake at Calumet | 2,016 | 1,633.0 | 1,580.5 | 3.2% |
| Morgan City | 1,932 | 692.7 | 681.8 | 1.6% |

Both affected gauges improved in all three weeks. Large opposite errors remain at the two outlets. Test the distribution of flow between them against simultaneous measurements before changing the split. The 2011 Bonnet Carré replay was unchanged by the pair. It still overpredicts the opening response, including a model diversion peak of 23,894 m³/s. This check cannot validate spillway operation.

- Shortening the New Orleans and lower main-stem routes raised pre-opening Belle Chasse error by 2.7% and 4.3% respectively. Shortening Lower Atchafalaya raised one week’s Morgan City error by 10.8%.
- Pass a Loutre lacks an outlet check. The nearest independent checks for the Harlem River and Hood Canal are remote, with changes of about a millimetre or less in pooled level error. Shortening Skagit North Fork slightly worsened all three measured levels. Venice had no eligible independent interior pairs. The three additional crossings received only route corrections.

## What was actually forecast

The first comparison used four original issues with matching publication tokens, through 19:19 UTC on 26 December. Other snapshots at the same nominal issue time did not inherit their receipts. The archive has too little evidence to decide whether forecast skill improved.

- Mississippi had 21 USGS downstream flow matches. Venice had four [Lido radar](https://www.ioc-sealevelmonitoring.org/station.php?audience=exp&code=VE19) matches. The other exterior series are shifted copies. The earlier Lido readings drive the inlet.
- The old 120-second runs recorded every seven steps and advertised 900 seconds. [Recovery](recover.py) verified the original solver start, record count and daily anchors on both sides of midnight. It interpolated only between future samples of two verified issues. Recovered values stay outside every ordinary lead band, next-day result and benchmark. Humboldt had one NOAA North Spit match. It also uses the gauge’s history as input.
- [Istanbul](https://www.ioc-sealevelmonitoring.org/station.php?audience=exp&code=ista) had no matches. The [Şile](https://www.ioc-sealevelmonitoring.org/station.php?audience=exp&code=sile) and [Yalova](https://www.ioc-sealevelmonitoring.org/station.php?audience=exp&code=yalo) radars each supplied four one-hour changes for the recovered forecast. They are regional diagnostics about 40 km from the corresponding ends of the strait. Neither substitutes for Istanbul. Differences remove the unknown vertical offset. Both ends must follow publication.
- New files align all fields to UTC quarter hours by sampling the native solver. All eight publishers produced 96 records on each of 15 complete days, with matching headers for flow, quality, nodes and links where present. The test reads the generated field files directly.

## Reproduction

Use the project Python environment with the native bindings and Shapely. Run from the repository root with `python` and `tools/validation/scorecard_20261225` on `PYTHONPATH`. The offline input bundle contains the original publication and gauge snapshots. Keep it separate from the public results. The first two arguments to the checks are paths on the local machine. The flood driver uses the files listed in [the input manifest](flood_inputs.json) under `FDMR_EVIDENCE_ROOT`. Example in a POSIX shell with `inputs` and `out` directories prepared and the baseline commit fetched.

```sh
review=tools/validation/scorecard_20261225/twentieth
for r in mississippi-atchafalaya puget-sound ny-harbor venice-lagoon
do
  python "$review/routes.py" inputs/gauge.zip "out/$r.json" "$r"
done
python "$review/routes.py" inputs/gauge.zip out/selected.json mississippi-atchafalaya atch-basin-cyp wax-lake-outlet
python "$review/flood_check.py" out/flood.json
python "$review/flood_check.py" out/selected-flood.json atch-basin-cyp wax-lake-outlet
python "$review/check_clock.py" inputs/clocks.zip out/clock.json
python "$review/replay_scores.py" inputs out
python "$review/verify.py" inputs out out/results.json
```

The [live scorer](../../../../python/fdmr_runner/tidal_scores.py) never calls the offline recovery program. It archives the current public fields and keeps the separate radar cache in the regional score database. See the [viewer instructions](../../../../ui/README.md) for the available summaries.
