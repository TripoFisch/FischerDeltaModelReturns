# Find independent controls on resistance in a wet floodplain

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-vegetation-controls-20261229.html) · Suisun Marsh · 2026-12-29 · completed

France and Finland have independently metered flow to test the resistance laws. The large Korean floodplain offers one useful check on lateral redistribution.

## Question

Do larger channels and partial vegetation have enough measured flow and pressure data to test the Dutch resistance mechanisms?

## Method

Check three public laboratories for discharges, cross sections, bed and stem dimensions, driving slopes and independent observations.

## Measured

Physical observations and source coverage only. No fitted model.

## Results

The Korean channel carried 1.67 m³/s. Across 60 m of inundated floodplain with 1,407 stems the reported mean bench speed fell from 0.24 to 0.04 m/s while the main stream increased from 0.30 to 0.33 m/s. There is one forcing, despite six stations. A separate compressed archive outside the size and format limit was excluded.

In the French metre-wide flume the four reference depths range from 25 to 88 mm around a mean obstacle height of 59.22 mm. Metered flows range from 1.6 to 10.3 L/s with reported uncertainty 0.16 L/s. Each run has at least 23 measured depths along the channel. The local velocity profiles are not cross-section averages.

The Finnish and Dutch collaboration published 116 mixed-cover trials from Box and colleagues and 56 previous woody-plant cases. Of the first series, 28 use only the understory. Flow was metered independently. The reported friction losses include a velocity correction, so substituting that reported loss into a flow calculation would leak the answer.

## Physics

The square obstacles test a change from emergent to submerged cover. The flexible artificial plants and the other woody data are physically distinct from a field of rigid circular stems.

## Prediction

No model was scored. Forcing and response were checked for independence before transfer tests.

## Decision

Use the French and Finnish forcing sequences for separate tests. Preserve the Korean observations as a single case only and keep measured velocity out of the hydraulic drivers.

## Limitations

Some slopes and drag estimates can depend on the observed velocity. A profile in one gap can differ from a section average.

## Reproduction

Run python -Bu vegetation_files.py on the public records, then python -Bu vegetation_external.py on the digest-checked workbooks. Review Oukacine et al. Table 1 and Box et al. (2021), sections 2.1–2.3, https://doi.org/10.1016/j.jhydrol.2021.126593 for discharge metering, slope, vegetation and resistance definitions.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Reviewed the three external data collections and isolated their metered flow from their fitted or velocity-dependent resistance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-vegetation-controls-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-vegetation-controls-20261229.json)
