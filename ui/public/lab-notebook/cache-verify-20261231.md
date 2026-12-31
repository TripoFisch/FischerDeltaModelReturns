# Will a correction for water already in transit help on later floods?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cache-verify-20261231.html) · River routing · 2026-12-31 · completed

Two stores improved 17 of 18 later storms against a 13-hour shift, bringing first-rise error down from 5.44 to 2.94 hours. The large earlier gain from representing tributaries shrank to 0.38 m³/s against two stores. It came with a worse first rise.

## Question

Do the two-store route and the revised outlet water account stand up on five later years with the same storm screen and thresholds?

## Method

We froze the code, field coefficients and input receipts before selecting the later floods. Of 349,912 USGS rows, 349,907 were approved readings retained for the screen. Fifteen nearby triggers and three incomplete windows were excluded. Eighteen storms remained, of which 16 had complete 15-minute observations. One crest was censored.

The initial control reproduction stopped on the rounding of a half-height tie before candidate outcomes were calculated or displayed. We reused the original first-crossing function directly. The two manifests show only this file changed. A synthetic tie reproduced the problem and all earlier event and score files reproduced exactly after the change.

A county report excerpt seen during the geometry search had described peak magnitudes for February 2025 and mentioned water years 2023 and 2024. We retained the full registered comparison and separately report the three storms from the first two years. No later time series or model scores informed candidate design.

## Measured

Pooled root mean squared error, mean absolute error in m³/s, event wins, signed and absolute timing error at four flood clocks, measured outlet water error in m³, internal budget residuals, support, native-resolution sensitivity and omission of each storm.

## Results

The 13-hour shift scored 25.56 m³/s root mean squared error. Two stores scored 20.23, improving 17 of 18 events, and one store scored 19.65, improving all 18. Peak error improved from 3.59 hours to 2.06 and 2.12 hours respectively. Mean absolute water error was 2.30, 2.28 and 2.28 million m³. The two-store gain survived each storm omission.

The five geometry-only alternatives all failed. Direct shape gave 32.04 m³/s and slow margins 27.86. The paired prior-day correction after two stores scored 19.74 but improved just six storms against its host. Distributed tributaries scored 19.85, improving 11. They cut mean absolute water error from 2.28 to 1.90 million m³ and peak error from 2.06 to 2.00 hours. First-rise error rose from 2.94 to 3.44 and common-threshold error from 3.28 to 4.33 hours. No new method met all requirements against the two-store host.

For the 16 native-resolution storms, the fixed shift scored 26.20 m³/s, two stores 21.06 and the distributed estimate 20.61. One store scored 20.18 but missed the peak-time requirement by an average of one minute. That small difference is below a single sample interval.

In the three restricted storms, hourly errors were 12.53 m³/s for the fixed shift, 12.22 for one store, 12.77 for two and 15.88 for distributed inflow. Only one store passed the hourly gates. At quarter-hour resolution two stores scored 11.74 against 12.64 for the shift. Three storms cannot settle the difference.

## Physics

Routing stored water improved the typical timing in a larger sample. The area-based tributary estimate can help during large runoff events but may add water at the wrong time. Independent rain and diversion measurements are the next way to test that explanation.

## Prediction

The two-store route passed the complete five-year comparison at both resolutions, yet the restricted hourly sample failed. The single-store route failed earlier peak and volume checks and the later quarter-hour peak check. No universal rule is established.

## Decision

Keep storage and timing-aware water accounting as research references. Do not promote them to live routing. Next replace the assumed tributary pulse with independently measured local runoff and check on unexamined events.

## Limitations

The study replays measured upstream discharge over every storm. It cannot establish operational forecasting skill. The restricted period has three storms, all in late 2021, and the later full archive has partial exposure to a public headline. The 18 events share a river and seasons. The field measurements and the discharge ratings can carry systematic errors.

## Reproduction

Follow the later-verification commands in cache_flood_20261231/README.md. Both source manifests and the arithmetic compatibility amendment are attached. The full station archive stays private.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep storage and timing-aware water accounting as research references. Do not promote them to live routing. Next replace the assumed tributary pulse with independently measured local runoff and check on unexamined events.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cache-verify-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cache-verify-20261231.json)
