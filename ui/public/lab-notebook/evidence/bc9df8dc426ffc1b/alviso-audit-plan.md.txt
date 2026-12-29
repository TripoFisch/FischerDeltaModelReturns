# Are the Alviso comparisons independent of later water readings?

Do the same forecast values reappear if we hide all future water readings, and do the reported late-lead scores agree with private point traces?

## Design

The archive, field results and all primary selections are now known. This is a reproducibility audit. Fix the 2016 choices and both 2017 tests unchanged. In each supported primary issue replace the target and all later instrument values with a sentinel before slicing its inputs. Repeat the corresponding local, conductance and alternative weather forecast without using the target support gate. Compare with the previously written prediction traces. Never alter the original data.

Recompute common-mask temperature error, upper observed decile, daily coverage, days 1–3, 4–7, 8–14, pre- and post-grid switch, absolute exposure errors and separately the effect of removing each of the two 2017 launches. Compare the week-two and hottest-period ordering with the original complete-issue ordering. Test separate station and six-hour weather views. Report paired counts. Count flagged jumps and unsupported bins in conductance.

## Evidence and decision

Require matching launch-only predictions to within 10⁻⁹ in the variable’s native units, preservation of observed masks, and agreement of the original pooled results to 0.000002°C. Report where the sign changes even if the error accounting passes. Keep the original decisions unchanged.

## Calendar and protection

Sturgeon 2.1.3 on the designated local Proxmox guest, one CPU and 3 GiB. Use only the archived 2016–17 Alviso stations and at most eight bounded HTTPS GRIB files from the public NOAA GEFSv12 retrospective bucket, capped at 260 MB total. Separate offline numerical analysis from public retrieval. No further USGS requests, 2025, C97, protected dates, current operational data, publication or deployment.

## Limits

This can detect water-reading leakage in the scoring script. It cannot recover publication times, field sensor accuracy, an archived operational weather cycle or additional independent storms.
