# Campaign C2 Frozen Plan: Rotterdam / Rhine-Meuse Multi-Depth Salt Wedge & Harbour Side-Pockets

- **Training fortnight:** `2022-10-01` (14 days after 7-day spin-up).
- **Held-out test fortnights:** `2022-08-01` (extreme 2022 Rhine drought salt intrusion) and `2026-11-13` (recent autumn operational window).
- **Arms compared at Rijkswaterstaat multi-depth sensors (`-2.0` to `-9.0 m` NAP):**
  1. `single_1d`: Well-mixed 1D network (`regions/rhine-meuse/tidal.json`).
  2. `layered_2L_donor`: 2-layer carved Nieuwe Waterweg/Nieuwe Maas/Oude Maas with `DonorCell`.
  3. `layered_2L_portsplit`: 2-layer with `PortSplitMinmod` (#282).
  4. `layered_3L_portsplit`: 3-layer with KNMI Hoek van Holland wind shear (`PortSplitMinmod`).
  5. `layered_3L_harbours`: 3-layer `PortSplitMinmod` + barotropic & baroclinic lock-exchange harbour side-pocket basins (`Botlek 4.1 km2`, `Waalhaven 6.6 km2`).
