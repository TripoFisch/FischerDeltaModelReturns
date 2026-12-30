# Can historical California data extend the field test?

Registered 2026-12-30T16:27:23.449568+00:00 on the 2.1.5 research tree.

Does the Yolo Bypass state discharge and level archive agree with paired approved federal observations closely enough to use a second set of overpass dates?

Use only the 38 existing January through May Landsat 8 and 9 opportunities and 14 field visits in the open 2017, 2019 and 2023 Woodland experiment. Request public CDEC YBY sensors 1 and 20 in event mode over one local day ending at the next midnight. Stop on rate limits. No requests to the federal observation API. Pin the earlier USGS archive and the state site metadata. Sensor 20 is the computed flow derived by the operator. It is not a direct measurement of independent total discharge.

Accept only blank, nonmissing state flags and correct units with positive or zero discharge. Require observations on both sides of the overpass within 30 minutes. Use exact samples directly. Compare fixed UTC minus eight hours and seasonal Pacific clock against the earlier approved federal instantaneous brackets. Report median absolute discrepancy, worst case, and the number of discharge decisions that change at 100 cubic metres per second. Compare with direct total field discharge and stage separately. Preserve differing quality classes and branch components.

For the proposed independent test, require at least ten common times across two winters. Require median absolute stage difference below 0.03 m, median absolute discharge discrepancy within 10 percent of max(10 cubic metres per second, approved value) and at least 90 percent decision agreement on a fixed time convention. Check whether that holds at both ordinary and flood flows. Keep any unconfirmed clock explicit.

Primary fixed-clock comparison and alternative seasonal clock. No clipped or interpolated gaps greater than the stated bounds. Scored differences are retrospective. Preserve rejected data and comparisons even if the support requirement fails.

Federal and state archives may share a gauge. A correlation is not independent confirmation of the physical measurement. The older survey locations, zero stability and changes in rating remain potential sources of error.
