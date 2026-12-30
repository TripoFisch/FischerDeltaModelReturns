# Can we distinguish a late satellite update from a broken OpenET feed?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-openet-refresh-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

The collector could skip a missing day permanently and report a week based on just five of six areas. The tested repair requires all six. The real 404 responses remain unexplained.

## Question

When all six OpenET requests return HTTP 404, how can we keep valid daily measurements and identify the last complete week without masking an outage?

## Method

Compare the request, time range and parsing in 2.1.4 with the provider contract. Check the latest completed source dates if available. Test a bounded update with explicit date support, including typical latency, missing rows, authentic errors, older stored observations, repeat calls and partial spatial coverage.

Use only public documentation and a disposable local store. If the isolated guest is already configured, permit a small authenticated read through its existing adapter. Never copy a credential or alter a production store.

## Measured

Require unchanged units in millimetres, valid timestamps, no invented days, complete daily support for a reported weekly estimate and no silent loss of genuine feed failures. The public release observation is fixed at 2026-12-30 00:35 UTC. Other diagnostics are independent of forecasts. No data from after an observation cutoff can enter a test window.

## Results

At the 2.1.4 release check all six requests returned HTTP 404. The retained 4.0 mm represented December 10 through 16. The provider still lists the same polygon route. Its public schema matched the December 28 copy exactly and gives no specific meaning for HTTP 404.

In a simulation with a missing day on December 25, the existing collector dropped the affected area from the weekly average. Starting the query before the first gap recovered the missing reading. Until that reading returned, the replacement summary used an earlier week with all six areas.

With a simulated four-day publishing delay that rejected later query ends, 294 control requests failed in 49 hours. The first trial made six failed calls and then six successful calls with an older cutoff. All six areas gained daily records through December 24, up from December 16. In a complete outage all 12 failed and the previous values stayed intact.

A single day of overlap still left one sample unsupported in a separate simulation with no new dates. The coverage experiment tests two further options.

## Physics

OpenET estimates the depth of water lost through evaporation and plant transpiration. Six small sample areas represent part of the Delta lowlands. These values support validation only.

## Prediction

No model forecast will be selected or evaluated. Leave issued forecasts, solver settings and protected dates untouched.

## Decision

Keep the gap repair, date checks and complete-week requirement locally. Replace the initial one-day overlap with the longer overlap tested in the coverage experiment. Leave the forecast model unchanged.

## Limitations

A successful simulated response cannot establish live delivery or the physical accuracy of the satellite estimate.

The isolated runner had no configured OpenET credential. No authenticated request was made. The controlled tests assess the collector only and do not establish that live delivery has resumed.

## Reproduction

Follow the attached plan against the private branch based on 1194c3aae756e811de8766539a78a645bff24d0e.

From the project root, run the two scripted replays and tests listed in the evidence notes. Use a separate store and one serialized runner per variant.

## Record history

- 2026-12-30 · Registered the satellite refresh diagnosis and acceptance criteria before checking current responses.
- 2026-12-30 · Kept the shared-week repair. Registered a separate test for residual coverage failures.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-openet-refresh-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-openet-refresh-20261230.json)
