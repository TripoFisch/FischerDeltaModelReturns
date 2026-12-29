# Do the bed, pressure height and sensor separation change the apparent stratification?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-depth-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Correcting the depth improves some velocities but leaves nearly all the missing salt unexplained.

## Question

What if the velocity range and the conductivity gauge pair are sampling different fractions of an eleven-metre channel?

## Method

Test the ordinary coupled vertical-moment law against five physical height conventions. Keep the original sampled thickness, 5 m network depth, depth at the mapped gauge relative to 1 m NAVD88, median pressure and time-varying pressure. For a linear sensor operator at Bay Point multiply the predicted jump by (30−4) ft divided by the separation between the modeled halves. For momentum compare restoring frequencies obtained from the layer-centered jump. Do not invent a CM31 or Toland separation.

As an alternative use an observation operator that projects full-depth lower and upper water speeds onto only those ADCP bins actually sampled, assuming a two-layer step at half the pressure height. Preserve the sampled velocity mean while attenuating its anomaly. Compare to a vertically linear velocity profile. No inference of an exact transducer offset.

## Measured

Report the paired bottom-minus-mean velocity RMS, counterflows, both reversals, vertical differences and first and second fortnight support. Prefer a depth convention only if both errors improve in each site-month and both timing scores are preserved.

## Results

At Bay Point a five-metre column gave 5.99 cm/s error and a mean jump of 2.74 µS/cm. Actual pressure and linear sensor projection yielded 5.34 cm/s and 23.65 µS/cm.

Sampling a step profile at the actual bins weakened the velocity result to 5.76 cm/s. In August 2022 at Van Sickle the direct pressure substitution increased ebb timing error from 4.66 to 5.26 minutes.

## Physics

Channel depth affects pressure, drag and sampled velocities. A larger sensor separation is insufficient to explain the observed gradient.

## Prediction

Results depend on whether the simulated velocities represent the full column or the observed bins.

## Decision

Retain separate observation and model supports. No simple depth substitution.

## Limitations

For the operator sensitivities the 0.84 m range is measured from the head of the profiler, while EC heights are measured from bed. Reference water level and mooring position are uncertain. A vertical projection alone is no evidence of a transport correction.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain separate observation and model supports. No simple depth substitution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-depth-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-depth-20261229.json)
