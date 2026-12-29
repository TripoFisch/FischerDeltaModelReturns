# Restore the larger Bay survey after the western edge guard stopped the first dry run

Can we reproduce the two current grids and their split channels exactly using the final archived survey extent?

## Design

The first route.py invocation stopped at the older western-edge guard before any path or tide scores. It loaded the archived short rectangle rather than the later enlarged control. Retain this file, failure and all six original plans. Import the final prism_domain.EXTENDED source on the same 60 m spacing, verify the short overlap byte for byte, and use the archived contact and contiguous opening rules. Keep the route assignment, patch tests, terrain, tide frequency and all numerical thresholds unchanged.

Use the original code paths and assert equal cell IDs, volumes and every face attribute against the earlier stored 300 and 600 m controls before inspecting storage. Restore both survey clocks and phase splits unmodified. Verify that no new storage opens an ocean handoff. No candidate can supply new river or sea flow across the patch boundary.

## Evidence and decision

Require no ocean leak, an intact gate and handoff, the previous exact source checks and a successful independent connectivity test for every prescribed threshold. A failed input leaves the original activation labs pending. Do not alter an ID, threshold, geometry or reference to secure agreement.

## Calendar and protection

Local numerical research on Sturgeon 2.1.3. Use only the previously archived Bay terrain and 2020, 2021, 2022, 2023 and 2024 tide and velocity data from bay_prism_20261229 and bay_shoal_20261229, with their existing clocks, survey masks and unavailable records. No 2025, C97, new historical requests or other protected holdouts. One CPU and 3 GiB on the designated local research guest. Use a separate run directory, keep private inputs outside Git and preserve all earlier files.

## Limits

The early rectangular guard reflected the extent of the source image. It gives no signal about the effect of tide-dependent water storage.
