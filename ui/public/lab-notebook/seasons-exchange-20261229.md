# Can two nearby gauges reveal a slowly changing shared water temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/seasons-exchange-20261229.html) · South Bay seasonal temperature · 2026-12-29 · completed

Keeping the local water anomaly longer explained the pooled gain better than rapid exchange between stations.

## Question

Would a two-reservoir prediction of the shared temperature and the feeder difference improve either near-bed thermometer?

## Method

Keep only paired issues with at least 80% common historical support and a final common reading in the last hour. Use no temperature at or after launch. Decompose the two common histories into the arithmetic mean and half the feeder minus slough difference. Fit the same daily and tidal components to these two series. Exact recombination with identical 48-hour decay times must match separate fits using the same common mask within 0.000001°C.

Test a deliberately high-risk reduced heat exchange model. The shared residual relaxes over seven days and the contrast over 12 hours. This corresponds to two equal effective capacities with a common background relaxation and conservative symmetric exchange that damps their difference faster. Analyze the common mean and contrast first, then recombine for each instrument. Recover each available reading on the same per-site test bins as the single-site controls and compare also on simultaneous target bins.

Keep two distinct alternatives. Delay the contrast decay to 48 hours without changing the slow common mode, or retain 48-hour common memory while damping the contrast over 12 hours. Report departure from the same-mask control separately from mask effects. Require the exchange component to conserve instantaneous mean to numerical precision. Compare signed contrast error, excess warm/cold degree-hours and days 8–14.

## Measured

Require the registered seven-day and twelve-hour case to lower the common-mask pooled error and contrast error in each of the two seasons, lower full-site error compared with independent mixed_relax in both seasons and avoid any station/issue or late-lead degradation exceeding 0.1°C. Keep all unpaired support explicit. A lower pooled RMSE alone does not identify exchange.

## Results

The seven-day and twelve-hour split gave 2.3231°C against 2.4753°C for the paired 48-hour control. At the individual-site level, simply retaining the anomaly for seven days gave 2.3230°C.

Error in the temperature difference between the two sites rose by 0.0010°C in autumn and 0.0123°C in spring. The largest single site and issue loss was 0.215°C.

Common seven-day memory with 48-hour contrast gave 2.3227°C. A 48-hour common mode and 12-hour contrast gave 2.4757°C.

## Physics

The arithmetic conserved the shared signal. Worsening the contrast leaves the proposed mechanism unsupported.

## Prediction

The two seasons failed the registered contrast criterion despite lower full-site pooled error.

## Decision

Reject the fast-exchange interpretation and retain the independent one-week control.

## Limitations

Both gauges are on the slough side. This two-reservoir contrast has no measured capacity, direction of propagation or direct gate velocity. Its decay times are hypotheses. No storage or connection can be inferred from a fit alone.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the fast-exchange interpretation and retain the independent one-week control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/seasons-exchange-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/seasons-exchange-20261229.json)
