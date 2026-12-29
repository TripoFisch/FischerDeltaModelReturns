# Can a Louisiana physical model independently test the South Bay gate result?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-source-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Recovered 24 paired head and discharge readings from a 1:4 laboratory model of one Black Bayou culvert.

## Question

Does the Calcasieu laboratory record give measured flow and head on the same hydraulic basis as the A3W field survey?

## Method

Use the [US Bureau of Reclamation laboratory report HL-2006-04](https://www.usbr.gov/tsc/techreferences/hydraulics_lab/pubs/HL/HL-2006-04.pdf). The abstract and method descriptions identify a 1:4 Froude-scale model of a rectangular 10 ft by 10 ft culvert under submerged conditions, different buoyancy inserts and small losses, including a cited maximum of 0.101 ft. Treat this background and the high measurement uncertainty as already known. Preserve the private original, timestamp, checksum, title and exact pages. Do not assume the quoted number is a full head difference.

Separate measured total head loss, isolated gate loss, water surface difference and velocity head. Qualify each comparison by location, scale and source. Use only paired gate discharge and upstream minus downstream surface levels if provided on the same support. If only local losses are available, compute the dissipation coefficient as the fallback test and do not report a field discharge score. Keep every unsupported setup and geometry difference clear.

## Measured

Require known units, scale, gate count, invert exposure, velocity basis and series labels or leave the affected claim unsupported. Numeric tables take precedence over digitization. Require at least six independently identifiable readings for a principal comparison, three per sensitivity case, and a field-relevant submerged flow. Do not combine curves or infer missing hydraulic quantities from the forecast itself.

## Results

The two outlet conditions, three buoyancy settings and four flows per setting are on a prototype-equivalent 10 ft by 10 ft barrel. The head measurement covers the whole installation.

The report describes an unreliable seal under four buoyancy inserts. A single opening law cannot certify that the gate reseats.

## Physics

The experiment can test whole-system head demand at known discharge. Partial exposure changes gate weight and a unique tailwater capacity curve is absent.

## Prediction

No field discharge or salinity skill is identified by this physical-model experiment.

## Decision

Keep all six cases for a system-loss diagnostic only.

## Limitations

A calibrated full-pipe law, a nominal series-loss model and the response of a hinged rectangular gate need not be interchangeable. Pressure taps and receiving-channel geometry matter.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Keep all six cases for a system-loss diagnostic only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-source-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/calcasieu-source-20261229.json)
