# Can the tidal reconstruction avoid unsupported current spikes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/green-dye-gaps-20261229.html) · Duwamish measured reversals · 2026-12-29 · completed

Using neighboring currents where a record stops recovered the weak September arrival, but some August dye timing worsened.

## Question

Does a moving tide prior for missing information improve the joint reconstruction of water and tracer?

## Method

Replace the broad constant inflow prior outside each velocity record with spatial interpolation, travel-aware estimates or a hydraulically propagated residual. Reapply the exact projection and physical bounds. Compare left-out velocity, observed current direction, three versus two arrivals, censored September endpoint and all stations. Freeze all alternatives before scoring.

## Measured

Preserve all earlier water, tracer and meter criteria. In addition require a lower full eight-site September curve error, avoiding an apparent benefit from omitting the weak endpoint. Keep both dates developmental.

## Results

The gravity-wave prior improved the inclusive September curve error from 82 to 23 minutes. The August error rose from 47 to 67 minutes.

Left-out speed error fell from 0.128 to 0.111 m/s in August and 0.178 to 0.160 in September. Direct interpolation with the same travel assumption still gave 0.085 and 0.136.

## Physics

Recovering a missing stage-driven current and transporting dye require different physical support.

## Prediction

All arrival directions at Cherry were represented but neither date met the complete transfer criteria.

## Decision

Do not promote the gap rule.

## Limitations

Historical 1965 tracer experiments in the lower Green–Duwamish. Compare reconstructed methods under specified input support only. Do not relabel late observations as issued forecasts or count the same river releases in two publications as separate observations. Preserve prior studies. No operational change.

Two measured river releases with shared stations. Velocities and levels include endpoint assumptions. The shapes are normalized reconstructions from plotted point measurements. Test conditions can differ substantially from a section-wide signal.

## Reproduction

Use the pinned Caltech scan, matching native extension and isolated offline replay in reproduce.md. Run python -B verify_dye.py public for a receipt check without external files.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/green-dye-gaps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/green-dye-gaps-20261229.json)
