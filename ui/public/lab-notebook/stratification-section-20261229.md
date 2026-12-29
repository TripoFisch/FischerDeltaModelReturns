# What water column do these gauges and current profiles actually sample?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-section-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Bay Point has a much deeper channel than the original five-metre transport assumption, and much shallower neighboring water.

## Question

Can one nominal five-metre depth represent Bay Point, Van Sickle and Toland when estimating salt stratification?

## Method

Replay the previous public USGS clock, heading and bin masks without altering them. Derive pressure heights on those rows. At each published conductivity gauge sample the California DWR 10 m bed grid along the profiler normal at 10 m spacing within a kilometre, also shifting the line by ±100 m along the axis. Keep original coordinates. Report bed elevations, the connected width within the section using a 1 m NAVD88 diagnostic surface, depth quantiles and the section fraction at least as deep as the fixed sensor heights.

For Bay Point compare the 4 and 30 ft sensor heights against pressure and velocity bins. Preserve the unlabeled secondary CM31 sensor and the unknown height of Toland upper as limitations. Preserve seasons without usable velocity, pressure or conductivity. No relocation by apparent agreement.

## Measured

Require exact counts and velocity rotation within 1e-8 of the pinned replay. Prefer the actual sampled range for velocity scores. Use pressure depth and sensor spacing only in separate geometry tests. Preserve original DEM elevations and distinguish the reference surface from any observed tide.

## Results

At the CM24 gauge the mapped bed is 10.78 m below NAVD88. Pressure heights above the profiler have campaign medians of 11.21–11.50 m. Only 8.1–8.4 m of bins were reliably sampled. The two conductivity meters are 7.92 m apart.

Only 46.6% of the sampled connected wet width could accommodate a 30 ft sensor at the assumed surface. The one-kilometre survey ends in water on one side. A 100 m shift downstream changes the central bed to −13.45 m.

CM31 median pressure was 12.43–12.46 m, Toland 7.90 m. Seven site-month records reproduced their original counts and rotations. Only five had sufficient paired coverage.

## Physics

A single nominal depth misses the deep channel and adjacent shoals. The terrain and instruments are different measurements.

## Prediction

This spatial and sampling check has no forecast outcome.

## Decision

Test sampled thickness separately from pressure and gauge spacing. Keep original meter locations.

## Limitations

The 2025 terrain compilation postdates all field windows. Sensor coordinates provide geographic context, not an acoustic mooring fix. Pressure above an instrument need not equal depth above bed.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Test sampled thickness separately from pressure and gauge spacing. Keep original meter locations.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-section-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-section-20261229.json)
