# Campaign C10: Shock-Free `24-h` Joint EnKF + Hann-IAU Warm-Window Assimilation (#214, #223)

- **Commit:** `2d1a035220d6eaa04145ea98205ef0b164f0bf61`
- **Drought Intrusion Blind 7-Day Free Forecast:** Joint 24-h EnKF + Hann-IAU cuts Day 1 all-state RMSE by **`34.1%` vs `$t=0$` snapshot and `60.6%` vs free run (`0.7476` vs `1.1349` / `1.8979 psu`)**, Day 1 surface RMSE by **`52.3%` (`0.4445` vs `0.9327 psu`)**, unobserved shoal Day 1 RMSE by **`79.4%` (`0.3322` vs `1.6099 psu`)**, and Day 3 all-state RMSE by **`53.5%` (`0.2820` vs `0.6062 psu`)**, with `3.65e-16` free-forecast shoal mass conservation.
- **Storm Freshet Transition:** Cuts Day 1 all-state RMSE by **`32.3%` (`0.6859` vs `1.0125 psu`)**, Day 1 surface RMSE by **`52.0%` (`0.3993` vs `0.8313 psu`)**, Day 1 unobserved shoal RMSE by **`72.0%` (`0.3931` vs `1.4039 psu`)**, and Day 3 RMSE by **`24.3%` (`0.1301` vs `0.1719 psu`)**.
