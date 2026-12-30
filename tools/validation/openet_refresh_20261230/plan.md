# Can we distinguish a late satellite update from a broken OpenET feed?

Registered at 2026-12-30T04:10:53.163551+00:00 before evaluating the candidate.

The 2.1.4 check recorded six HTTP 404 responses on the Delta lowland samples. The weekly overlay retained 4.0 mm across six sites for the seven days ending 2026-12-17 00:00 UTC. Source revision 1194c3aae756e811de8766539a78a645bff24d0e.

Compare the request, time range and parsing in 2.1.4 with the provider contract. Check the latest completed source dates if available. Test a bounded update with explicit date support, including typical latency, missing rows, authentic errors, older stored observations, repeat calls and partial spatial coverage.

Use only public documentation and a disposable local store. If the isolated guest is already configured, permit a small authenticated read through its existing adapter. Never copy a credential or alter a production store.

Require unchanged units in millimetres, valid timestamps, no invented days, complete daily support for a reported weekly estimate and no silent loss of genuine feed failures. The public release observation is fixed at 2026-12-30 00:35 UTC. Other diagnostics are independent of forecasts. No data from after an observation cutoff can enter a test window.

A successful simulated response cannot establish live delivery or the physical accuracy of the satellite estimate.

Test the existing request first. Compare against the documented service if the route changed. If the provider publishes a delay or a last available date, try a window within available dates. If direct date support is unavailable, test a bounded overlap with previously observed dates and preserve genuinely unsupported outcomes. Stop before estimating any missing satellite observations.

## Original input digests (SHA-256)

- python/fdmr_adapters/openet.py 45a3409e4cbf904fb72f9970d84c2b0f460931bdd04f59cf575d61afaee58cfb
- python/fdmr_runner/soil.py 0aa8d10a3996b6b3ad9d1ebb8dd74520bfa0c6332ab38bf5c6141644df7af4aa
- python/fdmr_runner/fetch.py f211b37f0cc3729968fb6a84f2b799a972172f8136c2256342a67df06ea93f2e
- regions/sf-bay-delta/region.toml 0ad30041adc780f89cd523b6e70acc32c89939e7a18498e4a3f9c51e5699d21d
