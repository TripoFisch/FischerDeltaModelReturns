# Can a warning transfer to known disturbances on other rivers?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/budget216-injection-20261230.html) · Bay-Delta freshwater budgets · 2026-12-30 · completed

No single signal rule passed the cross-basin burden and detection checks. Three large imposed zeros at Freeport did not raise the relative warning.

## Question

How often do fixed, one-sided rules detect a controlled one-reading error on actual measured hydrographs, and what is their ordinary alert burden?

## Method

At four scheduled checkpoints per open station window, use the first new reading available within six hours. Compare reporting clocks. Alter only the number presented to the decision function in memory.

Keep outcomes for a tenfold reading, a zero, a half reading and a 25% high reading. Score ordinary triggers across every update separately. Never label the natural observations faulty.

## Measured

Log recovered and missed cases, insufficient context, by-station and grouped breadth. Verify identical decisions against the original screens when no perturbation is applied.

## Results

With simulated 15-minute latency, the relative movement rule identified 790 of 790 tenfold changes and 598 of 601 imposed zeros of at least 5 m³/s.

Only 25 of 28 imposed Freeport zeros were detected by that rule. Its natural alert count at station 11374000 was 2 of 199 supported updates under surviving writes.

The two reference level rules missed every imposed zero of that size. Only 56 of 856 scheduled checks had a timely new reading on the surviving clock.

## Physics

An input value of zero can be a tidal crossing, an ordinary low reading or an instrument problem. The tests controlled the artificial change, without assigning causes to the natural record.

## Prediction

These trials assess alert sensitivity, not forecast skill. Historical measurements and scores were unchanged.

## Decision

Reject automatic correction. Test the timing and cost of a review alert. The follow-up in budget216-misses-20261230 rejected the initial near-slack explanation.

## Limitations

These are controlled signal tests, not estimates of sensor failure rates. Instrument-specific precision and drift remain unknown.

The uniform latency sensitivity had 795 available opportunities. A small number of overlapping windows is not a field-independent sample.

## Reproduction

Follow the offline reproduction guide. Run the synthetic checks, rerun the analysis on the trusted archives and compare the resulting aggregate files exactly.

## Record history

- 2026-12-30 · Registered before evaluation at 18:48 UTC.
- 2026-12-30 · Closed at 18:50 UTC. Reject automatic correction. Test the timing and cost of a review alert and preserve the cases missed near slack water.
- 2026-12-30 · Editorial correction at 18:53 UTC. The original interpretation that the missed zeros occurred near slack water failed the separate budget216-misses-20261230 check. No protocol, result or detection changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/budget216-injection-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/budget216-injection-20261230.json)
