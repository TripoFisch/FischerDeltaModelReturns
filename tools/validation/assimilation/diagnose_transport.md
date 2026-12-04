# Where the adverse salinity correction comes from

The November 17–December 1 conditional own-water replay identifies a physical
propagation mechanism. Port Chicago receives an initially helpful **+407.07
µS/cm** update. At **116.5 hours**, the initialized branch is **300.07 µS/cm
fresher** than the free branch. Most of that later freshening comes from the
initial negative increment more than 20 km along the network from the coastal
EC boundary, carried seaward by the unchanged transport model.

The fixed decomposition at that minimum is:

| Initial component | Effect at Port Chicago, µS/cm |
|---|---:|
| Positive, within 20 km of the coastal boundary | +26.5558 |
| Negative, within 20 km | −59.5376 |
| Positive, farther inland | +0.0021 |
| Negative, farther inland | −267.0923 |
| Full response minus the component sum | +0.0004 |

This is a diagnosis of the modeled correction, not proof that its transport
speed or dispersion agrees with nature. A local gain reduction cannot be
assumed to fix an adverse correction arriving from elsewhere. Equally, deleting
the inland freshening because it hurts Port Chicago would ignore the same
increment's benefits at Bacon Island, Middle River and Prisoners Point.

## Fixed experiment and numerical checks

`diagnose_transport_plan.json` was declared before the new component outcomes.
It partitions the **actual concentration increment** after the original log
analysis, rather than adding its log innovations. Four disjoint components
use sign and a fixed coastal distance of twice the existing 10 km localization
length. The 20 km boundary is an attribution convention, not a physical wall.
All branches start from the identical saved free origin state, retain
nonnegative EC, use identical water and prescribed incoming concentrations,
and perform no later assimilation. The original analysis uses only given-gauge
observations at or before the origin. All eight withheld gauges remain unused
by the analysis.

TVD van Leer is nonlinear, so the experiment explicitly measures the difference
between the full response and the sum of the four separate responses. It also
runs each perturbation at 1% amplitude. Port Chicago's maximum superposition
residual over fourteen days is **0.0432 µS/cm**, 0.0114% of the maximum full
response. At 1% amplitude, after normalizing back to full amplitude, it is
**0.00511 µS/cm**. Both pass the declared screen, as do all other withheld
stations. The four initial EC-volume inventory changes sum exactly to the
full update in the retained arithmetic. Each branch retains its full external
input/output and inventory budget; EC times water volume is not dissolved-salt
mass.

The new full-update and free predictions reproduce the previous November 17
quarter-hour arrays **exactly at every station and post-origin time**. Two
native regression tests verify partition conservation, state isolation,
nonnegative concentrations, linear upwind superposition, paired external
budgets and detection of a deliberately nonadditive result.

![All eight withheld station responses](diagnose_transport.png)

The figure includes the origin followed by hourly samples; summary extrema
and numerical checks use all quarter-hour records. All 3,099 ground cells
remain dry. These are mixed historical-boundary conditional experiments with
current frozen geometry and revised observations, not as-issued forecasts,
independent storm validation, or an inundation test. No assimilation setting
was promoted. Runtime was 201.97 CPU seconds, peak memory 1.11 GiB, within one
CPU and 8 GiB. Research worker 1 was restored; weather capacity was untouched.

## Reproduction

The frozen dependency closure and prior full November 17 JSON/NPZ are required
to reproduce the model run:

```sh
python tools/validation/assimilation/diagnose_transport.py \
  tools/validation/assimilation/diagnose_transport_plan.json \
  /path/to/frozen /path/to/storm_nov17.json /path/to/nov17-attribution.json
python tools/validation/assimilation/diagnose_transport_summary.py \
  /path/to/nov17-attribution.json /path/to/storm_nov17.json \
  tools/validation/assimilation/diagnose_transport_results.json
```

The compact result retains all fixed withheld station-day rows, coverage,
budgets, normalized small-perturbation checks and hourly component curves.
The receipt retains source, runtime, script, raw-result and trace hashes.
Regenerate the figure from committed inputs alone:

```sh
python tools/validation/assimilation/diagnose_transport_plot.py \
  tools/validation/assimilation/diagnose_transport_results.json \
  tools/validation/assimilation/diagnose_transport.png
```

## Next hypothesis

The existing covariance already uses along-channel distance; replacing an
imagined Euclidean kernel would change nothing. Its graph does, however,
ignore whether channel ends and pool openings were hydraulically isolated
during the analysis window. A separate preregistered check will inspect only
complete, finite pre-origin flows and distinguish true numerical zero from
missing data. Any candidate must preserve within-channel connections and open
parallel routes, demonstrate a material graph change, and be tested on fixed
transfer windows. These results do not select its parameters.
