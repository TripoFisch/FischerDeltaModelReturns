# Can the stem law predict flow between rows of large square obstacles?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-square-current-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The extra water moving above the stem tops matters. None of the 26 fixed calculations met the measured-flow requirement in France.

## Question

When nearly half a row is blocked, can a depth-limited force or a separate upper layer reproduce the four metered flows?

## Method

Transfer the steady Sturgeon balance and prior Dutch layer laws to the French flume. Compare square drag, blockage, fluid area and gap-speed alternatives without fitting.

## Measured

Discharge error, reported meter uncertainty, sensitivity to slope and depth and hydraulic limiting cases.

## Results

The four measured discharges were 1.6, 3.3, 3.8 and 10.3 L/s. Using interior slopes, the steady Sturgeon form with isolated square drag had 2.625 L/s root mean square error. Clipping drag at stem height lowered it to 2.085. The corresponding Dutch Huthoff form gave 2.629.

The logarithmic increment above the stem tips lowered the isolated-square result to 0.799 L/s. It predicted 8.78 L/s in the one submerged condition, up from 5.07 but still below 10.3. It missed each meter interval and had a worst relative error of 15.3%.

Using the circular-stem coefficient and logarithmic increment gave 0.698 L/s, but missed all four intervals and had a worst relative error of 25%. Reducing fluid area or imposing higher drag from blockage made the native calculation worse. Using gap speed in that force raised the error to 3.956 L/s.

No method reached three of the four ±0.16 L/s intervals or passed both sets of inputs. All zero-slope, reversed-flow, common emergent, continuous-submergence and empty-cover controls passed.

## Physics

A uniformly obstructed water column misses the extra flow at high stage. Multiplying isolated drag by a blockage factor made the already low simulated discharge lower. Weak wakes behind previous rows could matter, but discharge alone cannot establish their form.

## Prediction

These are steady discharges at measured stage and slope. No forecast or marsh response was scored.

## Decision

Do not transfer the isolated square, blockage or circular coefficients. Test flexible plants and measured within-array velocity independently of total flow.

## Limitations

The flume has one submerged condition. The square coefficient comes from isolated bodies. Inputs include observed depth and do not establish a forecast.

## Reproduction

Run python -Bu square_current.py with the linked source and law files. The results carry the explicit test order. The public flowmeter uncertainty is a comparison band rather than a complete model-error bound.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Tested every combination at measured and nominal hydraulic conditions. No fixed law passed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-square-current-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-square-current-20261229.json)
