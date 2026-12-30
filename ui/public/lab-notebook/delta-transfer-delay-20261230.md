# How much does a late or faulty thermometer change the prediction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-delay-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A missing day of local readings nearly doubled first-day temperature error. Replacing the latest reading by a recent median resisted an artificial spike but cost some accuracy on the original data.

## Question

Do the first-day gains survive missing the latest readings or a single distorted sample?

## Method

Use the water replay with both paired thermometers omitted. Withhold local history through three different delays and stress only the last pre-issue measurement.

## Measured

Supported histories, original observation errors, paired holding at each delay and the response to a controlled one-degree perturbation.

## Results

All 39 station histories and 50,345 verification times remained available at every delay. The target and its partner were excluded from the water initialization throughout.

With fresh data the local estimate scored 0.675 °C overall and 0.239 °C on day one. At one, six and 24 hours of delay the overall results were 0.682, 0.715 and 0.811. Day one rose to 0.255, 0.335 and 0.479 °C respectively.

Only the six-hour case passed the delayed holding comparison on all seven dates. Its day-one result was better than holding the six-hour-old reading at 0.364 °C, but worse than holding a fresh reading at 0.259 °C. September 18 at Rio Vista worsened from 0.370 with fresh inputs to 0.515 °C at 24 hours.

A one-degree error in the latest measurement moved the next estimate by up to 0.990 °C. Using the median reduced that to 0.083 °C. With unperturbed observations the median increased first-day error by 1.2%, from 0.239 to 0.241 °C.

## Physics

Delay affects the most recent water temperature and the age of the preceding cycle. A median can damp an isolated error but also suppress a genuine front.

## Prediction

The six-hour result benefited from a weaker comparison. Every delay made the estimate worse on average. The median passed the isolated error test.

## Decision

Keep fresh readings and test whether removing abrupt steps risks suppressing real water changes. Do not recommend delaying the feed.

## Limitations

Seven reused development starts with reconstructed hydrology and later retrievals. These are retrospective tests, with weather and water support through hour 334 or 332. No protected period was opened.

The imposed delays and one-degree changes are hypothetical. They establish neither actual telemetry latency nor thermometer precision. Other donor stations retained their original histories.

## Reproduction

Follow the linked guide from the project root. Use the frozen archive and trusted replays for numerical reproduction. The synthetic and table checks run without private inputs.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Keep fresh readings and test whether removing abrupt steps risks suppressing real water changes. Do not recommend delaying the feed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-transfer-delay-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-transfer-delay-20261230.json)
