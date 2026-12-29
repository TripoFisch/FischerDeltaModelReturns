# River meter experiments

These are point-output checks with observed USGS discharge in m³/s. Each pair uses the same station, issue and measurement times. Preserve the six clocks and all exclusions in [the main guide](reproduce.md). August 19 to November 2 are historical replays with revised external forcing. November 19 has a later start and ends at 332 h. This is neither six issued operational forecast skill estimates nor a comparison between simultaneous agency forecasts. The station history used by a separate local fit may not have been available to other methods.

## Reproduction

Use the same environment and scratch directory as the other replays. See [the verification notes](verification.md) for rebuilding the four original USGS station checks. Save only the public response bytes and their checksums in a private archive, never credentials. The pinned historical query URLs are in the receipt. Stop on HTTP 429 and respect provider limits. A changed response must be identified as a revision. Given the existing archived responses in the discharge subdirectory of SCR, run the following. Fetch and execution use separate stages.

```sh
sha256sum -c flow-frozen.sha256
python -B collect_meters.py 2026
python -B meter_tides.py 2026
python -B meter_pair.py 2026
python -B current.py $CASES
python -B current.py score
python -B -c 'from meter_pair import compare;compare("prism")'
```

Repeat the first three Python steps with 2024 in place of 2026 to check the meter-only alternative on a different season, after freezing scripts. Current.py requires the six 2026 controlled histories only. No 2025 water or temperature observations are used. Meter times are expressed in UTC. The sequence includes approved and provisional values with the original qualifiers retained. Require 80% of each evaluation period and a usable pre-issue fit. A station with a single missing reading cannot automatically participate in a tide-repeat test. A zero is counted as no agreement in the main direction diagnostic. A separate calculation checks the sign outside near-zero measured flows. Neither the imposed 3% perturbation nor one reading of clock shift is a published accuracy estimate.

## Interpretation

The score file contains per-issue errors. The comparison file takes their arithmetic mean after intersecting valid cases for each pair. Relative change and wins weight each station-start equally. Direction is the fraction of readings with the same sign, averaged across the same pairs. The first 24 h, weeks and final day use their own masks. The running 25-hour estimates for the model are centered on the prediction itself. Historical analysis subtracts only past samples and does not read a later observation. For the point tests we compare a prior tidal analysis, a centered derivative and a separate astronomical estimate. The derivative uses two adjacent **predicted** times, scaled by the lunar semidiurnal angular frequency. The fitted gains act on modeled anomalies. Any volume-neutrality test integrates over the native five-minute intervals before sampling at gauge times. A point correction does not revise advection.

The paired screen must clear the spatial limits before a candidate can progress. Fitting an estimated tide from the same gauge only tests how well a recent local pattern repeats. A successful local prediction says little by itself about water transports elsewhere in a branched estuary.

