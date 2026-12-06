# Regional domain and drawing repair

The Rhine sea runner mistakenly treated positive bathymetry as water. Its
provider supplies a separate binary sea mask: filled land bathymetry is
21.202 m in the reported towns. This package retains the raw provider inputs,
before/after geometry, complete 169-hour field comparison, candidate native
publication and independent display placement checks. See [RESULTS.md](RESULTS.md).

Run `python tools/validation/regional_domain_repair/reproduce.py` from a checkout
with NumPy, SciPy, h5py and Shapely. It verifies every package hash, reconstructs
the split provider snapshot in a temporary directory, uses the frozen executed
Python source and independently repeats the geometry/field audit. It does not
write production data or alter frozen evidence. Native publication requires
the repository's built `fdmr_py`; the completed native receipt and all 16 FDF
files are retained in `evidence/candidate-returned.tar.gz`.

Focused regressions: `python -m pytest python/tests/test_sea.py
python/tests/test_display_water.py python/tests/test_handoff.py -q`.
The native compute run passed 21 sea/display tests; the subsequent handoff
status follow-up passed both focused handoff tests. The source snapshot includes
the exact candidate source tree from run c. Its audit-only syntax failure is
retained; the final corrected auditor is this package's `audit.py`, independently
run locally and in compute e. Earlier preparation and audit failures are listed
in `evidence/source-receipt.json` and `compute-execution.txt`. None was a fitted
physical-model variant. The later status-only handoff source is archived
separately in `handoff-status-source.tar.gz`.

Display masks are reviewed snapshots of the existing regional Protomaps/OSM
water at zoom 12, not hydraulic inputs. `capture-display-water.mjs REPO OUT`
captures water tiles for retained target geometries; `build-display-water.py
OUT REPO` unions/clips them to the represented geometry envelope, retaining
holes and vertices, and encodes coordinates to six decimals. The original raw
tiles remain in the local capture; public receipts retain every tile hash,
archive URL/etag and geometry hash. The compact reviewed assets are included
in the frozen source tree. Re-fetching a changed remote basemap is not exact
reproduction of this snapshot.

`evidence/ui/verify-placement.mjs REPO CAPTURE OUTPUT` independently probes
the UI placement consumer. `CAPTURE` is a directory containing the retained
geometry JSONs and `point-checks.json`. Plots are source-coordinate diagrams,
not browser screenshots, forecasts or performance measurements. The initial
UI source hashes remain frozen; a subsequent cache-URL-only follow-up is
recorded separately. Basemap expansion receipts are display context only;
their activation is a release task, not part of the scientific result here.

No live data, solver coefficients, network widths or endpoint coordinates
were changed by this research execution. Correct provider support reveals
missing network-to-sea interfaces; it does not repair them by moving water.
