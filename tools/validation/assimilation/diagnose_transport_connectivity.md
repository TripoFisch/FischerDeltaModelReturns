# Hydraulic isolation: correct graph mechanics, unvalidated covariance policy

The original analysis already uses **along-channel**, not Euclidean, distance.
Its static graph connects every channel end and pool opening, including across
gate-own nodes merged into a common transport junction. We tested an explicit
research alternative that splits individual inactive incidences while keeping
channel interiors, open neighboring ends and parallel routes connected.

The rule was fixed before outcomes: every one of the expected 25 hours of
pre-origin own-water records must be finite, and absolute flow must never
exceed 10⁻⁶ m³/s. Missing or incomplete coverage remains connected and is
reported unknown. A gauge within the neighboring half-cell of a closed end
would keep that end connected, because the current observation operator
interpolates to the shared junction concentration there. No post-origin flow
enters the decision. Kernel scale, ratio, cutoff, innovations and transport
remain unchanged.

This found 13, 12 and 12 zero-flow channel ends in the November 17, October 3
and November 2 windows, respectively. There were no unknown histories, closed
pool openings or triggered observation guards in these cases. The maximum
covariance-weight change was 0.645; some initial cells changed by 274 µS/cm.
The altered graph therefore had a real local effect, even though its effect
on the forecast errors was small.

## Predictive result

All three free and original initialized branches exactly reproduce the
retained reference quarter-hour arrays at every station and post-origin time.
Matched daily-mean errors are:

| Origin | Original MAE, µS/cm | Candidate MAE, µS/cm | Original relative error | Candidate relative error |
|---|---:|---:|---:|---:|
| November 17 | 538.75654 | 538.71566 | 12.847665% | 12.845986% |
| October 3 | 626.95239 | 626.96772 | 15.230101% | 15.230224% |
| November 2 | 514.46836 | 514.54077 | 13.738424% | 13.755611% |

The storm gain is only **0.0076%** in absolute MAE. Port Chicago improves by
only **0.00488 µS/cm**, which does not explain or repair the transported
interior freshening identified by the preceding attribution experiment.
Both transfer windows worsen the aggregate metrics. In October, Bacon Island
MAE worsens **2.37289%**, failing the fixed 2% station guard, although Prisoners
Point improves 4.00%. All station outcomes are retained.

The declared reserve gate fails. **October 18–November 1 remains unrun and
unscored**, preserving it for a later candidate; no threshold was retuned.
These reused historical windows are conditional on mixed measured, estimated
and reference boundaries. They establish neither issued forecast skill nor
untouched independent validation. All 3,099 ground cells stayed dry.

## Physical correctness is a separate question

The graph construction is a useful, tested primitive. A physically blocked
channel end should not create a hydraulic shortcut, and splitting its
incidence must not disconnect another open channel at the same junction.
Fixtures verify that behavior, preservation of an open parallel route,
independent pool openings, all-open equivalence and rejection of missing or
future flow as evidence of closure.

The **automatic covariance policy is less certain**. Zero flow during one
25-hour window does not prove a physical gate closure, and a closed gate does
not prove uncorrelated state errors: shared forcing and earlier exchange can
preserve correlations. A subsequent reopening is handled by the unchanged
transport, but the initialization policy still needs appropriate uncertainty
modeling. The observation-operator guard also leaves some barrier situations
unhandled. Thus the mechanically useful graph is retained as a research
opt-in; the zero-flow-to-zero-covariance policy is not a demonstrated default
physical correction. No production assimilation or physics setting changes.

## Evidence and reproduction

`diagnose_transport_connectivity_results.json` retains all withheld
station-day rows, station/lead/quarter-hour scores, flow coverage and incidence
identities, graph changes, budgets and exact parity results. Its receipt
retains declaration, source, code and raw-trace hashes. Three native fixtures
passed in 0.10 seconds. The storm run used 123.62 CPU seconds and 1.11 GiB peak
memory; the two transfers used 210.73 CPU seconds and 1.06 GiB. Every job was
capped at one CPU and 8 GiB; standard worker 1 was restored and weather
capacity was untouched.

For an explicitly selected exploratory case, using the frozen input closure:

```sh
python tools/validation/assimilation/diagnose_transport_connectivity_replay.py \
  tools/validation/assimilation/diagnose_transport_connectivity_plan.json \
  storm_nov17 /path/to/frozen /path/to/connectivity/storm_nov17.json \
  --reference /path/to/original/storm_nov17.json
```

The reference's neighboring NPZ must be present. Do not run the reserved case
as part of routine reproduction: its gate failed. Regenerate the compact
summary from the three full JSON results and neighboring hash-verified NPZs:

```sh
python tools/validation/assimilation/diagnose_transport_connectivity_summary.py \
  tools/validation/assimilation/diagnose_transport_connectivity_results.json \
  /path/to/connectivity/storm_nov17.json /path/to/connectivity/oct03.json \
  /path/to/connectivity/nov02.json
```
