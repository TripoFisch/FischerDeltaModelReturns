# Reproduce the interval ledger

The input hash and scientific contract are in `plan.json`. On a machine with
NumPy and SciPy and access to the frozen `HROOT` archive:

```sh
python -m pytest -q -p no:cacheprovider tools/validation/coastal_water_budget/test_ledger.py
python -m tools.validation.coastal_water_budget.run HROOT NEW_OUTPUT
python tools/validation/coastal_water_budget/plot.py
```

`HROOT/results/fields-h2/series.npz` and the two serialized geometry files
under its sibling `branches/control/geometry` are required. The inherited
input loader verifies the fixed series hash, exact edge bijection, finite wet
support and allowed original geometry rounding. The compact public artifacts
do not include that entire source-model archive; their declarations identify
it precisely. `run.py` refuses an existing output directory and preserves a
failure receipt on exceptions after output creation.

The public evidence contains every triangle-hour residual, storage change and
outward flux in 48-hour NPZ chunks, plus complete boundary ledgers, geometry
masks and hashes. `evidence/manifest.json` verifies the original result files.
Use `evidence/public-manifest.json` for the later package, source and operational
receipts. These later additions do not replace the executed result manifest.

NPZ fields use `interval_indices`, `residual_m_s`, `storage_m3` and
`outward_flux_m3`; columns follow `geometry.json`'s triangles. Recover the volume
residual as `residual_m_s * area_m2 * 3600`, and compare with storage plus outward
flux. The JSON per-hour boundary ledgers distinguish signed sums from sums of
absolute hourly edge transfers. Absolute values are taken after the exact hourly
integration, so these are not continuous gross fluxes and can conceal within-hour
reversals. No volume is silently discarded.

The masks overlap: all join cells are among the uncapped cells. Do not sum their
statistics as disjoint regions. Full-domain physical interpretation also needs
vertical transport below the 100 m cap, absent from this carrier.
