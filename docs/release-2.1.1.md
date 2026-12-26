# Sturgeon 2.1.1

26 December 2026 · [GitHub release](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.1) · [Architecture](../ARCHITECTURE.md) · [Review and timings](quality/code-review-2.1.md)

## What changed

- **Release scenarios** follow every downstream river branch. The runner preserves the signed flow change through two measured outlets. It rejects cycles, incomplete branch data and inconsistent shares. The bay preflight now reports missing coastal configuration before a fetch.
- **Map playback** sends each shared buffer to the browser once. The **Where did this come from?** control is available under **Display → Water** for supported networks and meshes. Select a point to follow the water back through the published history.
- **Performance** improved in three measured operations. Preparing colours for 30,000 particles took 5.42 ms, down from 11.81 ms. Salinity frame construction and GeoJSON serialisation took 26.12 ms, down from 43.92 ms. Filtering 3,072 hourly series took 6.06 ms, down from 8.95 ms. These are local component timings. Actual frame rates and cycle times depend on the device, data and region.
- **Installation** includes 11 previously omitted biology and ROMS modules. Automated checks compare the Python wheel with the source and validate module boundaries, generated documents and local links.
- **Maintenance** now has an [architecture guide](../ARCHITECTURE.md), [documentation catalogue](catalogue.md), [regional timetable](regions/README.md) and [repeatable desktop browser checks](../ui/README.md).

## Verification and limits

The reviewed viewer ran on all nine public regions in Chrome and Edge using public forecasts. New York and Columbia each accounted for 4,000 backtraced parcels in both browsers. Seven sampled regions still displayed a geometry warning. The [review](quality/code-review-2.1.md) identifies them and describes the remaining validation work. The [Linux CI workflow](../.github/workflows/ci.yml) runs separately from the Windows checks.

The [2.1.0 field evidence](release-2.1.0.md) remains the calibration checkpoint, with 18 green, eight amber and zero red comparisons. No new field trial was promoted for this patch. Rotterdam, Benicia and Hurricane Sandy remain amber. The original replay inputs and validation archive are retained in the [2.1.0 downloads](https://github.com/TripoFisch/FischerDeltaModelReturns/releases/tag/v2.1.0).

## Using the package

Use the full source archive for the historical research tools and evidence. The compact runtime source, built viewer and Python wheels support the [runner setup](../runner/README.md) and [local viewer](../ui/README.md). Install both Python wheels together on compatible Linux x86-64 CPython installations. Other platforms can build the native extension from source. Check attached downloads against `SHA256SUMS`.

Forecast cycles, basemaps, provider credentials and external solver installations are separate. The version shown on a live forecast comes from its publication. A GitHub release does not change previously published cycles.
