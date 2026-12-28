# Spinning down subtidal current anomalies in 2-14 day coastal and Bay extensions

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/extension-velocity-spindown-20261208.html) · Forecast verification · 2026-12-08 · completed

Relaxing 72-hour non-tidal velocity offsets at the region's existing Csanady 12 h slab-friction memory (while keeping steric sea-level offsets persistent) improves Days 3-9 held-out vector RMSE by 4.51% on the coast (604/838 cells) and 3.58% in the Bay/Gate (161/207 cells), paired with origin-relative endpoints and per-source forcing provenance.

## Question

Does freezing the recent 72-hour non-tidal velocity anomaly across Days 3-14 inflate subtidal current error, and does Csanady slab-friction spin-down improve held-out rolling-origin skill across subregions?

## Method

Separate persistent steric sea-level offsets (`level`) from transient subtidal velocity residuals (`u`, `v`) in `fdmr_plugins.fvcom.extend.carry_anomaly`.

Evaluate decay timescales tau in {0, 6, 12, 18, 24, 36, 48, 72, inf} h across 32 rolling origins split into early design origins and late held-out origins on both coastal and Bay/Gate HF-radar archives.

Pair the extension update with `pst_end_after(origin + duration)` and pre-fill per-source `forcing_coverage` segments (#267) so extended/held/repeated tails are reported explicitly.

## Measured

Across 570,439 held-out coastal Days 3-9 pairs (838 cells), `tau_12h` (`memory_h = 12.0 h`) lowers vector RMSE from 0.32794 to 0.31314 m/s (+4.51%), improving 604 cells (72.08%) and harming 234 (worst cell +0.11387 m/s).

Across 153,275 held-out Bay/Gate Days 3-9 pairs (207 cells), `tau_12h` lowers vector RMSE from 0.22123 to 0.21332 m/s (+3.58%), improving 161 cells (77.78%) and harming 46 (worst cell +0.02205 m/s).

## Results

Every held-out subregion improves in aggregate RMSE under `tau_12h`, with no new magic tuning constant introduced.

Origin-relative `pst_end_after(origin + duration)` eliminates both the 19-hour `pst_midnight(now)` carrier truncation and the 1-record right-open FDF endpoint omission on new issuances.

## Physics

Csanady (1982) linear bottom-friction slab spin-down `du'/dt = -u'/T` applied to unexplained subtidal current residuals while preserving steric sea-level stand.

## Prediction

Held-out rolling-origin Days 3-9 current RMSE improves on both coast (+4.51%) and Bay/Gate (+3.58%), with 22-28% of individual cells still showing small local harms where multi-day shelf currents persist past 12 h.

## Decision

Enable `carry_anomaly` using each region's declared `fit.memory_h`, adopt `pst_end_after` for new cycle endpoints, and publish per-source `forcing_coverage` metadata.

## Limitations

234 of 838 coastal cells and 46 of 207 Bay cells show higher Days 3-9 RMSE when multi-day California Undercurrent or upwelling filaments persist longer than 12 h.

Harmonic-wind extension past 48-72 h remains an extrapolation policy (`forcing_status: extended_or_held`), not a dynamically forced 14-day ocean forecast; existing frozen salinity contests remain untouched.

## Reproduction

Run `python tools/validation/extension_velocity_spindown/audit.py` against the archived coastal and Bay nearshore contest bundles.

Run `pytest python/tests/test_fvcom.py python/tests/test_forecast_coverage.py` to verify `carry_anomaly`, `pst_end_after`, and pre-fill per-source forcing provenance.

## Record history

- 2026-12-08 · Completed 64-origin rolling hindcast audit on fdmr-compute-32vcpu and paired Csanady velocity spin-down with origin-relative #267 forcing-horizon provenance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/extension-velocity-spindown-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/extension-velocity-spindown-20261208.json)
