# Western marsh checks from the fork to the instruments

Use [the shared environment](reproduce.md) and the validation paths from the earlier study. Append the Montezuma study to the Python module search path and point MC to its private cache, retaining the hashes of its CDEC observation archive. Sunrise Club on Chadbourne Slough and Cygnus on Cordelia Slough are designated SNC and CYG. Each meter can be sampled at the agency or station-card position. These locations have been studied previously. No result is counted as an independent Bay forecast.

## Order of operations

Use the original time axes in seconds UTC. The first sample is 15 minutes after issue. Missing readings have no score. The observation routines distinguish the public quarter-hour archive from hourly samples, which overlap.

1. Run blind_map.py with each launch name once to capture both zero and inverse inputs. Require identical original predictions for the 43 existing locations, and save checksums of the four additional traces before using blind_view.py for verification. These traces are never used for conditioning the starting field.
2. In an isolated public download step, run mud_download.py for the eight days ending at the original issue, keeping a buffer ahead of the seven-day analysis. Retain the data receipts. Run mud_history.py with earlier readings, then mud_past.py and mud_ground.py for each case. Check the incidence of duplicate and removed readings and station positions. The delayed case recomputes the screen with only the earlier data.
3. For each date run the [solver](mud_run.py) with the arguments below. Record predictions and salt ledgers. The 43 original locations are unchanged. Apply [the usual controls](directions.md) using the label westmud, then run mud_error.py without arguments.
4. Run mud_labels.py for each date and once with no arguments to aggregate. Follow the same sequence with mud_trace.py. Both use the original numerical flow, before any correction, and only describe the pathways available in that reconstruction.

```sh
export MC="$RESEARCH/build/montezuma"
export PYTHONPATH="$VAL/bay_montezuma_20261229:$PYTHONPATH"
arms="mudpair muds mudc mudearly mudweek mudlast mudtide mudsolo mudjoint mudjoint_neutral"
for c in $CASES
do
  python -B mud_run.py "$c" $arms
done
```

## Alternatives

The graph estimate uses channel area over distance as conductance. Measurement locations and exterior stages supply zero change except for the named marsh inputs. This is an initialization law only. No channel is opened by this graph calculation. The two single-site trials keep the other marsh sensor out. The separate inverse passes information only along estimated earlier trajectories. An extra station can improve the local start and leave the background far too fresh later.

The tracer ledger transports disjoint initial colors. The uncolored term tracks new arrivals, unidentified mixing at modeled nodes and fluid outside the tag graph. It is not a direct observation of pumping. At each substep the transpose turns the same mass fractions into the upstream weight of each section. The daily average is over available quarter hours, including the shorter final day in November. Check computed fractions against an independent forward sweep. The operator does not resolve dispersive, vertical or bank exchange.

## Geography

Obtain the source views with feeder_photo.py. Run feeder_fit.py using the pinned geometry and the recorded web map boxes. Channel length follows the map rather than a straight chord. Width marks are centered on the same projected route at eleven positions per reach. The image services can share photographs. Color, shadows and mosaicking seams cannot identify a wet cross section or gate state. The individual image URLs and the geometry tables preserve that distinction.

