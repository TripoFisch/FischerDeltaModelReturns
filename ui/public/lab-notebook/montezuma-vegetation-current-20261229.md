# Can a fast upper current coexist with drag among submerged stems?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-vegetation-current-20261229.html) · Suisun Marsh · 2026-12-29 · completed

A logarithmic current above slower stems reproduced the 48 laboratory speeds to 0.046 m/s. Resolving the full vertical profile reduced error against a single speed but failed the checks for dense stems.

## Question

Does a vertical balance of shear and stem drag match flume speeds more closely than a fixed roughness or a single velocity?

## Method

Compare six measured rigid stem geometries with fixed friction, three layer approximations, a published fit and four resolved vertical momentum profiles. Check bottom stress, first overtopping, resolution and independent discrepancies.

## Measured

Mean speed in metres per second under different depths and slopes. Mean absolute and root-mean-square error, bias, and percentages for each group.

## Results

Root-mean-square error was 0.278 m/s for the closest fixed roughness, 0.360 for a single velocity with cylinder drag, 0.135 for a volume-weighted upper increment and 0.046 for the unweighted logarithmic increment. Huthoff's relation, developed on this experiment, reached 0.035 m/s.

Omitting the two disputed archive records gave 0.044 m/s for the logarithmic method and 0.034 m/s for Huthoff. The logarithmic error across individual density and height groups ranged from 2.38% to 13.41%.

Four vertically resolved alternatives gave 0.084–0.154 m/s. Even the best one missed by 43.87% among the tallest dense stems. In some cases its cap on eddy size let increasing density increase speed.

The four profiles closed net momentum and changed by less than 0.7% on the finer mesh. These numerical checks did not resolve the physical failure.

## Physics

A fast upper current is physically plausible. The results favor a simple upper increment for further tests. Constraining eddy size solely by available space between stems can suppress the stress transfer too strongly.

## Prediction

Measured flume speed under prescribed forcing. The driving slope may partly reflect the observed current. The Huthoff result is in-sample and the fixed Bay coefficients are comparisons, not measured flume bed properties.

## Decision

Reject the four resolved profiles for transfer. Retain the simpler analytical laws as controls for other physical experiments. Leave the field model unchanged.

## Limitations

The driving slope may depend on observed velocity. The published Huthoff relation was calibrated using these records. Two speed values disagree across compilations.

## Reproduction

Run python -Bu vegetation_current.py with SciPy and NumPy. It verifies the geometry assignments, then reruns the vertical iterations and the source and roughness sensitivities.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Closed the eight settings and finer-grid checks. Separated the published in-sample comparison from the new mechanics and preserved the dense-stem failures.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-vegetation-current-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-vegetation-current-20261229.json)
