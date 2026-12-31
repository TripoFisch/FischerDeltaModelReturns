# Can a tidal fork lose energy without a jump at slack water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-blend-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

Continuous mixing losses converged at every step. Five of the six supported flow gauges improved. Sutter discharge error rose slightly, even as the number of strong direction errors fell.

## Question

If irreversible mixing work is distributed across moving water instead of charging each arm as it changes direction, do the solutions converge and improve the flow?

## Method

Allocate the same total loss among moving arms using velocity or its square. Test both incoming-only and complete scattering, three mapped distances, fixed areas and the pair of upstream forks. Require equality to the intended total power and enforce the original pressure and conservation tolerances.

Keep all three starts, the older control and the newly recovered main-stem measurements. Compare the 25-hour flow bias at the exact same 200 October conflict times.

## Measured

Root mean square error against observed discharge in m³/s and centered water level in metres. Retain the seven-site control and an additional set with new Sacramento measurements. Strong slough signs require paired level, discharge above 5 m³/s in magnitude and matching index velocity above 0.05 m/s in magnitude. Report unresolved conflicts and the same previous 25-hour means at the original times.

## Results

All 24 cases completed with at most 12 iterations per step. The largest mismatch of head times discharge was under 0.000000001 m⁴/s. The maximum node imbalance was below 0.0000001 m³/s.

The primary scattering calculation reduced strong errors from 545 to 540. Sutter flow RMSE worsened from 37.052 to 37.201 m³/s while centered stage improved from 8.64 to 8.45 cm. At October's original conflict times the Sutter 25-hour bias improved from −13.09 to −11.74 m³/s.

Steamboat fell from 22.471 to 22.357 m³/s, Georgiana Slough from 13.358 to 12.847 and the Sacramento below it from 48.327 to 47.105. On the new pages Freeport improved from 42.384 to 41.688 and above the Cross Channel from 35.063 to 33.940. Centered stage above the gate rose slightly from 8.31 to 8.33 cm.

Using the shorter or longer turn distance kept Sutter errors between 37.204 and 37.213 m³/s. Fixed areas scored 37.207. With only the two upstream forks, Steamboat and Georgiana both worsened against the control. Incoming-only mixing lowered Sutter error to 36.922 and quadratic incoming losses to 36.920, both above DSM2's 33.249.

## Physics

Spreading the loss over moving water removes the pressure jump at zero flow. It cannot return work from a faster branch to a slower one because every arm pays a positive share.

## Prediction

The main river changes are promising. The primary mechanism hurt Sutter in all three starts, and no variant met the joint criteria.

## Decision

Keep the existing forecast. Try a signed exchange of work between arms with the same strict limit on total energy.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

These linear pressure responses use the existing three open development periods and share observed targets. The model provides endpoint flows but only one water volume per channel. Time-varying means approximate local section areas, as documented in the geometry amendment. The Steamboat November series has only 350 quarters and is excluded from pooling.

The alternative loss distributions are stress tests, with no field measurement of irreversible power at any of the three forks.

## Reproduction

Apply the instructions and private inputs from fork_inflow_20261231. Include fork_heads_20261231, fork_blend_20261231 and fork_work_20261231 on PYTHONPATH. FORKS and METER are the original lab216/forks and lab216/meter, SOURCE holds the six public input pages and OUT is a new output directory. Keep the three dated open inputs from lab48 and lab49. Generate before grading.

Run test_blend.py, blend.py FORKS OUT and grade_blend.py OUT SOURCE FORKS METER. See public_pooled.csv for the added main river stations and windows.csv for the original conflict times.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the existing forecast. Try a signed exchange of work between arms with the same strict limit on total energy.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-blend-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-blend-20261231.json)
