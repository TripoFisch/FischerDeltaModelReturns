# Is there enough information to judge the western tide at Discovery Bay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-west-20261229.html) · Suisun Marsh · 2026-12-29 · completed

No independent gauge was found at the western entrance. The modeled delay between entrances determines whether the apparently better opening law wins or loses.

## Question

Does adding momentum still help when the entrances receive different water levels?

## Method

Check nearby public sensor metadata and impose the original simultaneous difference in stage on all pressure and inertia alternatives. Repeat with alternate hydraulic gradients.

## Measured

Independent locations, predictions of western amplitude and phase, interior stage, head sensitivity, conservation and numerical convergence.

## Results

The California data-collection platform table had 4,282 locations. Six were within 6 km of the western entrance or node 198. None came within 500 m. DBI, the nearest, is 1.56 km away near the eastern route. Two similar water quality site names also failed the location test.

We drove all alternatives with the same measured eastern tide and added an estimated western difference from one network at a time. The original network put the western lunar tide 3.35 to 6.70 minutes later. Fully reversible entrances implied just 0.62 to 1.44 minutes. These are simulated differences.

Under the original network pressure difference the archived opening law gave 0.08393 ft mean interior error. Shared return capacity plus distributed inertia gave 0.08737 ft and lost all six dates. The minimum-equation gradient gave virtually the same result. Under the fully reversible network gradient the corresponding errors were 0.10408 and 0.10041 ft, with six wins. The shared-capacity gradient gave 0.10300 and 0.09955 ft.

Zero imposed gradient recovered the earlier traces exactly. The same pair then gave errors of 0.11139 and 0.10463 ft. No variant passed under every available gradient. The original first five days had too few samples after the startup exclusion. The 24–144 hour interval and week two were scored separately.

## Physics

The earlier gain depends on a boundary level estimated by the model under test. The physical entrance loss and time delay cannot yet be separated from that boundary uncertainty.

## Prediction

A measured future tide at one end makes this a forced hydraulic comparison. There is no independent test of the actual western tide or forecast skill.

## Decision

Reject a transferable opening replacement on this evidence. Prioritize synchronous levels and discharge on both sides and test inertia without changing the one-way assumption.

## Limitations

DBI is imposed retrospectively. Modeled gradients do not measure a real difference in level.

## Reproduction

Run discovery_west_locations.py and retain the public network snapshot digest. Compile the isolated variant with discovery_west_build.py. Run discovery_west.py once for each gradient source nbase, vmin, oopen and ototal after the original tank controls. The cases, budgets and reviews include all alternative pressures.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · All four network gradients and the zero-gradient identity passed the computational checks. Pressure uncertainty reversed the apparent gain.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-discovery-west-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-discovery-west-20261229.json)
