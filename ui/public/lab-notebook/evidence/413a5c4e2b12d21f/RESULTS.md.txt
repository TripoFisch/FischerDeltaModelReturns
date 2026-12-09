# Campaign C12: 6-Part Adversarial `365-Day` & Extreme-Physics Numerical Torture Suite

- **Commit:** `2d1a035220d6eaa04145ea98205ef0b164f0bf61`
- **Result:** **`6/6` Torture Tests Passed in `3.5s` total wall time!**
  1. **365-Day Continuous Operated-Gate Looped Tidal Delta (`105,120` 5-min steps, `544` gate operations, `3,113 m3/s` Day-83 storm):** **`2.23 s` (`26.9` simulated years/min), `0` Newton stalls, `0` `NaN`/`Inf`**.
  2. **2D `Flooded` Dry-Sandbar Flash-Flood Bore (`10 -> 950 -> 25 m3/s`):** `min_cell_volume = 0.0 m3` (`0` negative volumes across `21 -> 323` wetted/re-dried cells).
  3. **Instantaneous `12`-Gate Storm Slam (`3,381.7 -> 0.0 m3/s` in 1 step) + Vegetated 2D Relief Basin:** `0.0 m3/s` post-slam leak, bounded `+2.331 m` water-hammer peak.
  4. **Ice-Jam Blowout (`0.717 m` impounded head drop ruptured in 1 step):** Clean `450.1 m3/s` (`+0.172 m` downstream 5-km surge) `jave` wave without oscillation.
  5. **Compound `100-Yr` AR (`16,500 m3/s`) + `+3.00 m` King Tide/Storm Surge in 2-Layer `PortSplitMinmod`:** Exact TVD bounds `S in [0.0, 33.968] psu` (`0.0` overshoot, `0` invalid-partition fallbacks).
  6. **IEEE-754 `Â±1` to `+256` ULP Boundary Perturbation Fuzzing:** Max stage perturbation `1.3e-15..1.2e-14 m` (machine-epsilon Lipschitz continuity).
