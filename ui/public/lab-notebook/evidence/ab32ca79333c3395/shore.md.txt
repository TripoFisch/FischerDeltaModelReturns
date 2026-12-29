# From the exposed coast through two narrows

A [NASA satellite image annotated by Matthew Trump in 2004](https://commons.wikimedia.org/wiki/File:Wpdms_nasa_photo_san_pablo_bay.jpg) shows two expansions. North of Richmond the entrance opens into wide San Pablo Bay, with Petaluma and Napa outlets on its inland margin. Farther east the Carquinez channel narrows, then opens into Suisun and Grizzly bays. A single propagation lag for these shorelines would miss both storage and differences in tidal deformation. The photograph is coarse, historical geographic context. It cannot tell us the current speed or present bed depth.

For the narrower urban channels, the [Port of Oakland’s turning basin review](https://www.oaklandseaport.com/wp-content/uploads/2025/06/OHTBW-Final-EIR-.pdf) distinguishes the inner and outer harbor approaches. [NOAA locates the Alameda tide house at the east end of Pier 3](https://tidesandcurrents.noaa.gov/benchmarks/9414750.html). The [Richmond tide station](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414863) is on a long wharf. A water-level observation at either site has different geographic support from a velocity measured in a dredged approach.

The [mapped footprint](../../../regions/sf-bay-delta/display_water.json) comes from OpenStreetMap contributors and Protomaps. It supports a geographic check only. We projected the original gauge and named NOAA model point into UTM zone 10N and crossed their straight segment with the wet polygons. The independent [state shoreline atlas](../../../regions/sf-bay-delta/shoreline_esi.json) adds distance to the nearest mapped shoreline segment, which can be incomplete. Each point stays at its original coordinate. [Station details](shore.json) and [map file hashes](geodata.json) are retained.

| Station | NOAA ID | Displacement, m | Dry segment, m | Model point inland, m | Mapped pools | Prism, m³ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Point Reyes | 9415020 | 326.9 | 0.0 | 0.0 | 0 | 0 |
| San Francisco | 9414290 | 149.1 | 0.0 | 0.0 | 1 | 27,748 |
| Alameda | 9414750 | 259.5 | 143.9 | 32.5 | 2 | 282,873 |
| Richmond | 9414863 | 26.5 | 0.0 | 0.0 | 1 | 40,259 |
| Redwood City | 9414523 | 131.1 | 0.0 | 0.0 | 23 | 6,062,670 |
| Martinez | 9415102 | 158.7 | 0.0 | 0.0 | 3 | 242,412 |
| Port Chicago | 9415144 | 175.5 | 0.0 | 0.0 | 39 | 11,417,764 |
| Golden Gate prediction | SFB1202 | 97.2 | 0.0 | 0.0 | — | — |
| Martinez current | s06010 | 60.0 | 0.0 | 0.0 | — | — |
| Southampton Shoal | s08010 | 124.0 | 0.0 | 0.0 | — | — |
| Oakland Outer | s09010 | 35.3 | 0.0 | 0.0 | — | — |
| Oakland Inner | s10010 | — | — | — | — | — |

Alameda’s straight line to its named model point crosses about 144 m of mapped dry space. The difference could include pier structures or a simplified bank. The wet path test removes that station entirely from a sensitivity panel. No correction to the observed level, forecast point or model geometry is inferred.

The [storage data](../../../regions/sf-bay-delta/marsh_storage.json) use [regional thresholds](../../../regions/sf-bay-delta/marsh.toml), mapped pools and USGS 3DEP. We aggregate each unit under the gauge assigned in the original table. A gauge can represent more than the local shoreline. Some units draw on a single gauge for distant locations. Their level-dependent volumes measure one mapped subset of intertidal storage, excluding the rest of the open-water mesh. Counting any unit twice would distort the tidal prism. The study never adds this volume to the hydraulic network.

## What NOAA measures

* [PORTS station list](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/portsstation.json?ports=sf) and [metadata documentation](https://api.tidesandcurrents.noaa.gov/mdapi/prod/) identify Golden Gate SFB1202 as a prediction point. A published current at this point supplies no measured truth.
* [CO-OPS API](https://api.tidesandcurrents.noaa.gov/api/prod/) and [response fields](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html) distinguish hourly verified levels, speed and direction, and tide predictions. Use metric units, local mean lower low water for stage and GMT for all target clocks. A larger recorded scatter is a warning about a reading. It cannot supply the uncertainty in the datum or the forecast itself.
* [Current prediction documentation](https://tidesandcurrents.noaa.gov/noaacurrents/help.html) and [depth conventions](https://tidesandcurrents.noaa.gov/noaacurrents/faq.html) explain why an instrument bin and a depth must both match. Station IDs alone do not establish that two velocities represent the same flow. A side-looking profiler at Martinez reports a range gate, about 65 m along its beam for bin 16. A prediction referenced to chart datum cannot be accepted as a match in depth from that distance alone.
* [SFBOFS documentation](https://tidesandcurrents.noaa.gov/ofs/sfbofs/sfbofs.html) describes the forecast horizon of 48 hours. Archived forecast files at [NOAA's public bucket](https://noaa-nos-ofs-pds.s3.amazonaws.com/?list-type=2&prefix=sfbofs/netcdf/2024/12/01/sfbofs.t09z.20241201.stations.forecast.nc) contain a time axis and names. A forecast timestamp can precede the public posting time. All tests track this distinction.
* [NOAA harmonic constituents](https://tidesandcurrents.noaa.gov/harcon.html?id=9414290) give speeds and local amplitudes. No amplitudes from this page enter the estimates. [Codiga’s Unified Tidal Analysis and Prediction](https://www.po.gso.uri.edu/~codiga/utide/utide.htm) supplies the astronomical method via [UTide 0.3.1](https://pypi.org/project/utide/0.3.1/). Our check against the library’s complete solver uses separate times, after the end of fitting.

The satellite image was inspected at its original size. Its SHA-256 was `799cf64f60331f3104f1ddc0cd227077343c670a455ed524086a7ae8b2333320`. No external image is redistributed here.
