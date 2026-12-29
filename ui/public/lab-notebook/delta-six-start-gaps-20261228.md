# What keeps Dutch Slough and Emmaton behind a held reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-six-start-gaps-20261228.html) · Delta salinity · 2026-12-28 · completed

Dutch Slough lost all six full comparisons. Emmaton lost all six in week two for two different reasons.

## Question

After testing the prior-tide restart, where is skill consistently weak? At Dutch Slough over the whole interval and Emmaton in week two, how much of the miss survives averaging a tidal day?

## Method

Audit the 43 sites and separate the eight gauges excluded from these starting corrections. Use the six released-solver western starts, primary 25-hour mixed-pool trial and hold scores in the preceding work. Work at exact 15-minute matches. For full, week-two and day-14 windows, count RMSE wins against holding the last reading within six hours before issue. Report the median RMSE per start across matched starts with support. Partition squared errors exactly into the mean of each non-overlapping 25-hour block and deviations about that block mean. Repeat for 12.5 and 50 hours. Keep short last blocks and count missing observations. Decompose the excess over holding as well.

## Measured

Require 24 matched samples per site, lead and start for comparison. Count ties within 1e-6 separately. For the two highlighted locations only, prioritize background if the block means contribute more than half the total squared error at each block size on at least four starts. Also identify when the largest contribution to the loss against persistence instead comes from within-block variation. Verify both decompositions to 1e-9 relative. No refitting, timing shifts, weighted overall grades or causal claim from this diagnostic.

## Results

The 25-hour means explained 69% to 96% of squared error at Dutch Slough. They were the larger component of its loss against holding on every start at each of three block lengths.

At Emmaton, block means dominated four week-two misses. On October 18 and November 2 the means beat holding but the fluctuations erased those gains.

Port Chicago beat holding on all six full runs and Collinsville on five. Middle River and Bacon Island each won only once. The median Bacon error was 98.6 µS/cm versus 47.3 for holding steady.

## Physics

The separation of block means and deviations closes algebraically, including partial blocks. It separates persistent offsets from rapid variability without assuming a tidal phase.

## Prediction

This describes a paired historical component test. Gauges used to start the model are shown separately from eight withheld sites.

## Decision

Trace the salt supplied to Dutch Slough from both ends. At Emmaton isolate the persistent offset and the two periods of excess short-term variation before changing tidal physics.

## Limitations

Reuse frozen observations and controls for August 19, September 3, October 3 and 18, November 2 and 19 at their existing cutoffs. Both locations were identified from aggregate results. Emmaton was withheld from these starts. Operational gauge inputs can differ. No held-out forward data, activation or matched external forecast.

Missing samples limit the last start. Within-block error may reflect phase, amplitude or other short-term variation. Conductivity ranges differ across sites.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Trace the salt supplied to Dutch Slough from both ends. At Emmaton isolate the persistent offset and the two periods of excess short-term variation before changing tidal physics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-six-start-gaps-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-six-start-gaps-20261228.json)
