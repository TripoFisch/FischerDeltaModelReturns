# Bay surface wind experiments, 31 December 2026

The only operational candidate in this study is the WCOFS coordinate correction. The GFS forecast continuations are private experiments. They have not replaced any forecast.

## Source and version evidence

The [NOAA Operational Forecast Systems FAQ](https://tidesandcurrents.noaa.gov/ofs/ofs_faq.html) describes the conversion of ROMS local winds to true east and north. The local XI direction makes the supplied angle θ counterclockwise from east. The orthogonal transformation is

    east  = Uwind cos(θ) − Vwind sin(θ)
    north = Uwind sin(θ) + Vwind cos(θ)

The FAQ has no displayed version or HTTP Last-Modified value. The retrieved HTML on 31 December 2026 had SHA-256 e57d1bafcf5de65c170cc98849901854506e2b8e82a6f54e367b6f6c7bcfe29f. Dynamic page elements may cause a later page hash to differ.

The [WCOFS source metadata for the 03 UTC cycle of 30 December 2026, forecast hour 3](https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/WCOFS/MODELS/2026/12/30/wcofs.t03z.20261230.fields.f003.nc.das) identify **ROMS/TOMS 4.2**, Uwind as surface_x_wind and Vwind as surface_y_wind in m/s. The angle is recorded in radians. Its long name identifies XI versus east, matching the FAQ. Retrieved DAS SHA-256 was d6e0bad9240bb9eed04cd1c08e1c01d1fb3b86ff7da1e31f0b39b935d161e515. NOAA's server retains recent files for a limited period. See also the [WCOFS product description](https://www.tidesandcurrents.noaa.gov/ofs/wcofs/wcofs_info.html).

[Buoy 46013](https://www.ndbc.noaa.gov/station_page.php?station=46013) and [buoy 46026](https://www.ndbc.noaa.gov/station_page.php?station=46026) report anemometer heights of 3.8 m and 4.1 m above site elevation. [Rush Ranch](https://www.ndbc.noaa.gov/station_page.php?station=sfxc1) and six stations from the [CO-OPS metadata API](https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9414290.json?expand=sensors&units=metric) are included separately. Replace the station identifier in the example endpoint to verify the other listed sensors. The comparison uses their unadjusted wind measurements with both components reconstructed from speed and meteorological direction. It keeps the effect of height, exposure, averaging and instrument error visible. Successive samples need not be independent.

The wind continuation uses [NOAA GFS on AWS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) and [NCEP's 0.25° three-hour forecast product](https://www.nco.ncep.noaa.gov/pmb/products/gfs/nomads/). Its GRIB2 messages are checked for geographic components, instantaneous 10 m height, grid, issue and forecast time. Hourly linear interpolation adds no new weather information. The 18 UTC run of 30 December 2026 supplied leads 12 to 348 inclusive.

## Coordinate repair and cache compatibility

WCOFS boxes and historical archives retain their original model-grid winds. Convert once on read. The 2D fields are rotated on the original grid before horizontal interpolation. Point winds for the extension fit and the held forecast are rotated at that same grid point. Ocean currents have already been transformed independently. Weather Service wind components are geographic. The correction neither reprojects them nor modifies FVCOM. Previous forecasts, source values and scores remain intact.

The change takes effect on the next generation of a WCOFS field and the next extension fit. No archive rewrite, cache deletion or refetch is needed. Historical fits are recomputed from the stored samples each run. Existing issued balances should stay archived with their original version. Existing unrotated package files cannot be made current by changing metadata.

Use the repository root, Python 3.11+, the project packages and NumPy and SciPy. Run the deterministic regression checks with

    python -m pytest python/tests/test_wcofs_wind_frame.py python/tests/test_coast.py python/tests/test_roms.py

Set W to tools/validation/bay_native_wind_20261231. The original private San Francisco 01:15 UTC issue, frozen observational store and source files are required to reproduce the exact counts. Use new output names. The geometry check admits only the rounding of the published coordinates. The seven independent earlier cycles are distinct from the two weeks used to diagnose the issue.

    python "$W/axes.py" CYCLE STORE GRID_CACHE NEW_AXES_JSON
    python "$W/collect_rotation.py" CYCLE GRID_CACHE NEW_WINDOWS
    python "$W/independent.py" CYCLE GRID_CACHE SAVED_WINDOWS STORE NEW_CHECK_JSON

The first check reconstructs the issued geometry and compares published weather to three NOAA files. Estimated node-level rotations in that historical diagnostic are only an approximation for nodes interpolated from several source points. In the separate seven-cycle check the candidate reads the raw source boxes. Speeds, raw input hashes, one rotation, no rotation and double rotation are all checked.

## Private GFS continuation

The archived issue used ecCodes 2.50.0 to read a single run. Only bounded byte ranges and the surrounding regional grid were used. Collection and prospective launch have a real time deadline. Later reconstructions must not be backdated. The archived receipt records the exact source and acquisition time.

    python "$W/gfs.py" CYCLE NEW_GFS_DIRECTORY
    python "$W/continue_wind.py" CYCLE SEALED_GFS NEW_PRIVATE_DIRECTORY

The second command requires a receipt created before the launch. GFS vectors use geographic axes. The continuation-only FDF files and parcel checks are isolated numerical experiments, without operational pointers. The native and extended carriers in this 01:15 UTC study predate the WCOFS coordinate correction. The original boundary mismatch makes the decaying-bias variant unsafe for release. Neither alternative establishes drift skill or validation of the underlying current forecast.
