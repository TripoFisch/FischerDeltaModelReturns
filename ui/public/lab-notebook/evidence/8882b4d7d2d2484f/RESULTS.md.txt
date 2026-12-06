# The radar comparison needs an explicit observation operator

The separate 500 m acquisition is valid only after rejecting an inconsistent
coordinate response. This is an intake correction, not a demonstrated current or
dye improvement. The existing 2 km comparison and masks stay unchanged.

The original query extended west of the 500 m product's native domain. All 15
replies returned 39 longitudes beginning at 237.350006 degrees. Wrapping those
longitudes would start at about -122.650 degrees, while the independently obtained
native grid starts at -122.59347. The coordinates therefore fail native grid
identity even after wrapping. No velocity values from those replies are scored.

Before examining 500 m current values, the documented amendment clipped the box to
the domain intersection, moving its western request bound inward by less than a
metre to -122.59346. The first original day was retried, verified against the native
axis, then the remaining fixed days were fetched. The accepted output has 360
hourly timestamps from 2026-11-20 through 2026-12-04 inclusive, 41 latitudes, 38
longitudes and 55,314 finite vectors. Its exact NPZ SHA-256 is
`278abc139eaffc00eb8d89989d60503b1f40a951c5926fd26a784a3c3d44093c`.
Every accepted coordinate must match one unique native-axis value within 1e-5
degrees. Data are not moved or extrapolated to make the request succeed.

Direct DAP bounds supply information omitted by the NCSS subset. All 2,208
retained 2 km and 2,207 retained 500 m aggregation timestamps have centered time bounds
of −1,800 to +1,800 seconds. Declared depth bounds are 0–1 m for 2 km and 0–0.3 m for 500 m;
nominal depths are 0.55 m and 0.15 m. Comparing an instantaneous or 2 m model value to
these products is an observation-operator approximation, not a like-for-like
measurement of a resolved point current.

Six original hourly source metadata records were retrieved independently of the
aggregation summary: November 21 00 UTC, November 28 00 UTC and December 4 23 UTC for
both products. All six declare unweighted least-squares radial combination,
maximum radial speed 100 cm/s, maximum total speed 100 cm/s, maximum HDOP 1.25, at
least two radar sites and three radials. Search radius is 3 km for the 2 km grid and
0.75 km for 500 m. These historical records support the metadata interpretation at
those times; they do not independently prove the same settings at every hour or
explain why an individual vector is missing.

Such spatial averaging and radial selection can matter in a narrow tidal inlet.
They do not justify slowing the model to match radar or declaring the model
correct. The companion Bay diagnosis retains a separate 500 m score and shows that
missing fast-model hours are not the simple explanation. Some rounded 500 m vector
magnitudes slightly exceed 1 m/s, so this report does not impose a strict output cap
after the fact. Exact radial geometry/weights and independent acoustic current
records remain necessary to separate source-model amplitude error from the radar
observation operator.

The public packet retains both successful and failed acquisitions, source URLs,
raw replies, executable methods and every hash. The independent offline receipt
reports the exact normalization, geometry and metadata checks. No production
adapter, current field, default model or calibrated coefficient changes here.
