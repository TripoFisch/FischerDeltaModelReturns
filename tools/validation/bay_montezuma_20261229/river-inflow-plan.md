# Which incoming freshwater records line up with the measured river?

Registered 29 December 2026 UTC as the inflow part of the pressure-path
study after inspecting data availability only. Use the same six source
windows. The in-package database has no August readings and November 19
does have them. Report all gaps. A date with fewer than 400 comparable
readings does not get a score. No retrievals beyond the archived
observations. No protected reserve or new forecast runs.

Check the flow at the identified whole inflows of Sacramento at Freeport
(USGS 11447650), San Joaquin at Vernalis (USGS 11303500), Yolo
(USGS 11453000), Cosumnes (USGS 11335000) and Yolo Toe (CDEC LIS) in
the package's dsm2.toml against the corresponding sac, vernalis, yolo,
cosumnes and yolo_toe instantaneous external flow in HYDRO. These are
external model inputs upstream of any marsh response. Preserve the field
quality flags. Use only provisional or approved USGS data and blank
CDEC flags. Compare on UTC quarter-hour matches, measuring mean, bias,
RMSE, MAE and correlation if both have variation. No lag optimization
or forced regression. Include the first and second weeks separately.

Freeport's discharge normally has tides removed. Compare the observed
25-hour centered average to the input on complete windows only. As a
sensitivity also report instantaneous values and complete-window averages
of both series, without claiming tidal flow skill. Compute the latter
comparison at all sites. At the tidal western boundary, compare the
archive's own MRZ measurements to the current export on their exact
common support. Avoid asserting gauge failures from isolated disagreements.
Averages used for verification may use hours after a timestamp. They can
never be used to initialize the model. No production decisions here.
