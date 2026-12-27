# Benicia decision before requesting March 2024 and September 2025

Freeze survey-reach-width-surface in ebb.py. Use the 2 km section spacing, survey normals and cross-section contact widths at both interfaces. Estimate local face headings from the surveyed centreline using a Gaussian average with a standard deviation of two cell lengths. Retain the measured bridge position, both instrument heights, the coastal and river inputs and the original 18-branch coupling.

Use the kinetic and differential layer speeds for stirring at the bottom interface. When the simulated, section-weighted flow is seaward, turn off the **additional** upper stirring. The native turbulent exchange and convective adjustment remain active. This is an experimental limiting case for tidal straining. The diffusivity is unmeasured. The western bottom velocity in the previous replay defines the reporting groups only.

This choice clears all 36 original comparisons, reduces the three pooled errors and cuts ebb RMSE from 2,729 to 1,930 µS/cm across the same 171 samples. In the final five days, bottom error fell from 3,312 to 1,796 µS/cm. The final daily mean crossed from too salty to too fresh, 1,174 against 2,156 measured. Check that performance transfers. The partial-stirring and signed-shear sensitivities in progress are diagnostics only. No reselection on the two new outcomes.

Require all checks in the [protocol](protocol.md). In particular, each new deep comparison must beat the preferred energy replay. An improvement in the aggregate cannot compensate for a regression on a new window.
