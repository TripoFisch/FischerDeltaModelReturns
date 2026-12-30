# Do two restored tracts contain repeated open water outside the basemap?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-water-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Satellite images support about 1,900 missing positions in Liberty and McCormack-Williamson. The first polygon export failed at its numerical boundary and was withheld.

## Question

Which missing positions in Liberty and McCormack-Williamson are reliably inside water in clear images across seasons?

## Method

Select the least cloudy Sentinel-2 Level-2A 10SFH scene in February, March, July and September 2025 by catalogue metadata. Use class 6 on all four dates, erode by one 20 m pixel in every direction and retain large connected interiors inside each pool's sample envelope. Keep holes. No scene substitution was needed.

Check original satellite pixels and newly covered seed locations on separate images from the same four months in 2026. Label only vegetation, bare ground or water as observed. Check converted polygons with the same TypeScript and Rust helpers as the other studies.

## Measured

Water classifications among usable seed-date and pixel-date pairs. Classifications on different dates are correlated. The map is derived from Copernicus Sentinel data for 2025 and 2026.

## Results

In UTM coordinates 1,082 Liberty starts were newly supported. Water appeared in 4,314 of 4,320 observed seed-date pairs and 99,631 of 99,724 observed pixel-date pairs. Eight seed-date pairs were unobserved.

McCormack-Williamson added 819. Water appeared in 3,046 of 3,104 observed seed-date pairs and 29,124 of 29,711 observed pixel-date pairs. July was weakest, with 610 water, 52 other and 157 unobserved at seeds. Both tracts passed the preregistered image tests.

After conversion to longitude and latitude the browser counted 1,903 extra supported seeds instead of 1,901. The paired walk recorded 60 dry step endpoints and one immobile guarded position in the Bay. The discrepancy led to a separate projection study.

## Physics

Open water seen on one pass can reflect stage, season, shoreline vegetation or a classification error. Repeated water inside a tract may support ambient symbols at existing positions.

## Prediction

A display reconstruction does not measure forecast skill.

## Decision

Withhold the initial mask despite strong classification agreement. Test a conservative inward boundary separately. No change to forecasts or production.

## Limitations

Clear images cannot establish permanent flooding, subpixel bank positions, hydraulic links or the water present at the viewer's selected time. The check uses new dates with the same sensor classification and is not independent field evidence.

## Reproduction

Run marsh.py without the hull option, then the first export checks in a disposable copy as described in the replay guide. Source IDs, times and checksums accompany the results.

## Record history

- 2026-12-30 · Registered after locating the two gaps and inspecting scene catalogue metadata only. No imagery or pixels yet inspected.
- 2026-12-30 · Withhold the initial mask despite strong classification agreement. Test a conservative inward boundary separately. No change to forecasts or production.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-water-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-water-20261230.json)
