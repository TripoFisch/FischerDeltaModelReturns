# Campaign C11: `32`-Member Parallel `14`-Day Coherent Ensemble & Days 1-14 Variance Budget (#236)

- **Commit:** `2d1a035220d6eaa04145ea98205ef0b164f0bf61`
- **32-vCPU Parallel Wall Time:** **`11.66 s`** for all `32` coherent `14-day` (`336-h`) 2-layer + shoal members!
- **Probabilistic Gain:** Cuts 14-day `CRPS` vs deterministic 2L MAE by **`41.7%` (`km 8`: `0.2048` vs `0.3514 psu`)**, **`41.4%` (`km 18`: `0.1265` vs `0.2158 psu`)**, and **`38.4%` (`km 26` intake: `0.0587` vs `0.0953 psu`)**, and cuts `> 2.0 psu` intake Brier error by **`51.4%` (`0.01156` vs `0.02381`)**.
- **Variance Crossover (`km 26` Intake):** Day 1 = **`73.5%` Initial State**; Day 3 = **`83.3%` Internal `1D vs 2L` Physics**; Day 7 = **`84.2%` Boundary Forcing (`42.7%` River Drift + `41.5%` Ocean Surge)**.
