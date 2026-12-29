# Chesapeake laboratory transfer inputs

USACE Baltimore District's [1984 Chesapeake Bay Study, Supplement C](https://www.govinfo.gov/content/pkg/CZIC-gc512-c45-c47-1984-supp-a-b-c/html/CZIC-gc512-c45-c47-1984-supp-a-b-c.htm) documents a fixed concrete bed covering 8.6 acres at Matapeake. It was built in 1974–76 using then-current NOS charts. The horizontal ratio was 1 to 1,000, the vertical ratio 1 to 100. The velocity and time scaling follow Froude similarity. The model represented the Atlantic seaward of the mouth, the tributaries and the Chesapeake and Delaware Canal. See the model scale and verification sections. The separate primary lunar verification tests with salt at 31 or 30 ppt are **not** the Nanticoke case.

## Frozen case

The Nanticoke experiment is in the section on testing for others, pages C-61 to C-63. The apparatus tested horizontal movement of a dye after stabilization. We test only a reported hydraulic response. The forcing and output figures below are in prototype units. We treat the web text as a transcription, including its unresolved inconsistencies.

| Quantity | Report |
| --- | --- |
| Ocean surface | Cam-driven repeating cosine, +1.3 to −1.3 ft about zero |
| Ocean source salt | 32.5 ppt |
| Canal generator | Inactive for this test, per Table C-10 |
| Total Bay river input | 70,000 ft³/s per table caption |
| Nanticoke, Marshyhope, Quantico in Table C-10 | 403, 249, 196 ft³/s |
| Seaford, Federalsburg, Quantico in text | 391, 253, 197 ft³/s |
| Vienna N-3A high to low | 1.9 ft |
| Historical tide tables at Vienna | 2.3 ft average, different forcing. Excluded. |

The primary test assumes the 12.4206-hour M2 period as in verification. We have not verified that period specifically for the Nanticoke run. The reported values have one decimal place. No independent laboratory uncertainty is supplied. The known answer was used solely to choose this published experiment. This is a transfer test without parameter estimation, not a blind forecast.

Our linear perturbation about a fixed mean is insensitive to steady, prescribed river discharges and source salt, because they have no nonzero frequency term and the equations have no velocity advection or density response. This does not make background river flow or salinity unimportant. Neither set of steady inputs is forced into the tide amplitude. The unknown mean velocity field can change friction and lateral structure. An inactive canal generator is approximated as a sealed end. The modeled Atlantic entrance differs from the unlocated historical cam. Modeling dye would additionally require a separate advection, mixing and detection experiment.

## Survey, datum and section

The [CBF bathymetry service](https://gis.cbf.org/arcgis/rest/services/Bay_Bathymetry/ImageServer) distributes a 2015 mosaic based on NOAA NOS M130 (1994) with soundings from 1859–1993. Its 30 m chart uses mean low water. Use three nearest-neighbor 60 m tiles in EPSG 32618, keeping only the negative elevations on the connected tidal side. The service fills unsurveyed area with zero. The observations of −10 to −11 m in open water corroborate the sign. Exclude nonnegative cells even in the +0.35 m datum case. Use a stricter >0.1 m wet depth in all cases. Treating the vertical adjustment as uniform is a sensitivity, not identification of a Bay-wide datum.

The [NOAA Vienna station 8571773](https://tidesandcurrents.noaa.gov/benchmarks/8571773.html) published coordinate 38.48333°N, 75.81833°W is a support proxy. It does not establish that historical N-3A was co-located. In the preliminary terrain check, the nearest connected channel was 117 m away. The 60 m raster reaches the vicinity of Sharptown. Neither the vicinity of Seaford nor Federalsburg was connected there. No upstream route is inferred past survey breaks. The operational Bay and Delta models and their input data remain unchanged.

Choose an entrance at UTM easting 410,400 m. The gridded historic survey has a connected vertical open section from about 4,087,680 to 4,117,200 m there with no branches until after 4,126,200 m. Retain no ocean pixels east of that section below 4,120,200 m northing. Verify the inland edge, width, area, disconnected pieces and closest Vienna point. Also check 411,600 m easting with the same north bound. The landward case at 409,200 m has a much wider reach. Reject any section with a connected open path around the landward wall or an incomplete inlet. Use two-axis reversal so the Atlantic enters from increasing grid column without changing the sign of rotation. Zero exterior perturbation transport applies elsewhere. See the registered tide plan for tests and mesh variations.
