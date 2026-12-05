# Measured dye clouds on the Waal and the Nederrijn-Lek (issue #27)

**Source.** Van Mazijk, A. (1996), *One-dimensional approach of transport phenomena of dissolved matter in rivers*, PhD thesis, TU Delft (Communications on Hydraulic and Geotechnical Engineering 96-3; repository.tudelft.nl, uuid:789593e2-fd72-4800-9abe-3163d09e2179). The data are its Figs 4.4.20 and 4.4.21 (pp. 224–225): rhodamine WT from the Rhine Alarm Model tracer release of June 1991, measured at Bimmen (Rhine km 865.02, the left bank), Vuren (Waal km 951.8) and Hagestein (Lek km 946.5).

**Digitized** from the thesis scan with `digitize.py`:
- **Axes:** from the frame and the gridlines.
- **Bimmen's squares:** by a morphological opening.
- **The + marks:** where a vertical and a horizontal stroke cross.
- **Clean-up:** points on the wrong curve dropped by time (Bimmen before day 8.4; downstream after day 6.7).
- **Checked against the thesis's own Table 4.4.9** (∫φ dt, the mass flux per unit discharge):

| Station | Digitized | Thesis |
|---|---|---|
| Bimmen | 0.302 / 0.300 | 0.300 |
| Vuren | 0.201 | 0.197 |
| Hagestein | 0.204 | 0.207 |

The JSON files hold the points as (day after release, µg/l).

**Measured.**
- On the Waal the peak travels at the water's speed: 22.8 h, 1.06 m/s, against van Mazijk's 1.082.
- The centroid lags 9 hours behind (31.7 h, 0.76 m/s).
- The skew grows from +1.08 to +1.40.
- Change-of-moment K is 8,900 m²/s.

This is the signature of storage in the groyne fields (van Mazijk Table 4.4.10, dead-zone ratio β: 0.2756 on the Waal, 0.1715 on the Lek).

**Simulated** with `simulate.py`, through the engine's own parcel steps (`fdmr_py.reach_arrivals`, #127): the shear across the channel and lateral mixing (#29) plus transient storage, in the order the river tracer takes them.
- The measured Bimmen curve is sent downstream: 40,000 parcels, released at times drawn from it.
- A parcel in the flow enters storage at rate a = `DEAD_ZONE_EXCHANGE` and leaves at a/β, coming back anywhere across the flow. Every parcel starts in the flow, as the engine releases it.
- a = 1e-5 s⁻¹ is fitted on the Waal and judged on the Lek, which is held out.
- Hydraulics: Rhine km distances (Bimmen 865.02, Vuren 951.8, Hagestein 946.5), van Mazijk's flow velocities and dead-zone ratios (Table 4.4.10), and the sourced channels' widths, slopes and Chézy coefficients (region.toml), the depth being what Chézy gives at that velocity. They are in `simulate.py` (`REACHES`); `python simulate.py` prints the table, and `--check` (run in CI) fails if `results.json` is not what the engine gives now.

| Reach | Run | Centroid (d) | Spread (d) | Skew | Peak (d) | Shape RMSE (1/d) |
|---|---|---|---|---|---|---|
| Waal, fit | measured | 7.943 | 0.826 | +1.40 | 7.35 | |
| | no storage | 7.562 | 0.475 | +1.01 | 7.29 | 0.094 |
| | storage, a = 1e-5 | 7.815 | 0.626 | +1.09 | 7.41 | 0.035 |
| Lek, held out | measured | 8.218 | 0.706 | +1.18 | 7.73 | |
| | no storage | 7.967 | 0.475 | +0.98 | 7.69 | 0.076 |
| | storage, a = 1e-5 | 8.196 | 0.565 | +0.88 | 7.91 | 0.048 |

**Storage transition correction (5 Dec 2026).** The table above includes the exact two-state endpoint probabilities. The unchanged measurements, coefficients and seeds give Waal shape RMSE 0.035 → 0.035 and Lek 0.049 → 0.048; centroid errors increase by 0.001 and 0.002 days. These small mixed changes establish no new forecast skill. The [paired evidence and limitations](../particle_timestep_repair/storage/README.md) retain both implementations and all outcomes. Within-step moving time remains approximate.

**Historical comparison with Deng et al.'s lateral mixing (#145, 1 Dec 2026, before the storage transition correction).** Its lateral mixing is Deng et al.'s law (ref:deng2001) rather than Elder's 0.23 d u*: 4.5 times Elder's on the Waal and 5.2 on the Lek. At that stage:
- With storage (as the model runs these branches): Waal 0.039, Lek 0.049, peaks 7.43 and 7.91 d. Now 0.035 and 0.049, peaks 7.33 and 7.85 d, nearer the measured 7.35 and 7.73.
- Without storage: Waal 0.077, Lek 0.054. Now 0.094 and 0.076. Stronger mixing across the river shrinks the shear spreading, and here the spreading is the groyne fields'.
- Judged with the Maryland streams (`../maryland_dye`), where it is better on 7 of 9 releases.

**On the engine, against the numpy copy it replaced (29 Nov 2026, #127).** Until then `simulate.py` ran a numpy copy of the physics. It moved a parcel before switching it into or out of storage (the engine switches first), reflected at a bank once per step, and started the cloud with its equilibrium share in storage. On the engine:
- Without storage nothing changes beyond the Monte Carlo noise (centroids within 0.007 d).
- With storage, on the Waal, the centroid comes 0.07 d earlier (7.902 → 7.831), because the cloud no longer starts with a fifth of it stored. The spread is a little narrower (0.682 → 0.656), the skew larger (+0.96 → +1.03), the peak 0.10 d earlier (7.53 → 7.43). The shape RMSE falls from 0.051 to 0.039.
- On the held-out Lek, the centroid is 8.214 d against 8.218 measured (it was 8.229). The peak is still 0.18 d late (7.91), and the shape RMSE falls from 0.053 to 0.049: 9% better than without storage, where the copy gave 5%.

So the engine fits the measured clouds slightly better than the copy did, and the verdict below stands.

**Verdict (27 Nov 2026): not adopted yet.**
- On the held-out Lek, storage puts the centroid right and the spread closer.
- But it delays the peak by 0.18 d, so the whole shape is only 5% better (9% on the engine, 29 Nov 2026).

**Data caveats** (van Mazijk):
- Bimmen was sampled at the left bank, and the tracer was not fully mixed across the river there.
- A third of the mass is lost by Vuren (Table 4.4.9).

**Next tests:**
- The 1989 and 1990 releases as further held-out reaches (Figs 3.4.23, 4.4.2).
- Storage exchanging with the near-bank flow, which may bring the peak earlier.

## Every measured lag: storage switched by the velocity head (27 Nov 2026), adopted

**Data** (van Mazijk 1996, ref:vanmazijk1996, read from the scan):
- **Lag coefficients** for every release the thesis tabulates: April 1989, September 1990, June 1991 and the November 1986 Sandoz spill (Tables 4.4.6–4.4.7). That is 15 reach-releases on the Waal, the Nederrijn–Lek and the IJssel. Each lag is given twice, against the Rhine Alarm Model's flow time and against SOBEK's. Their spread, together with the thesis's own σ, is the uncertainty.
- **Each branch's dead-zone ratio β** against the Lobith discharge (Figs 4.4.10, 4.4.12, 4.4.13; solid lines, β_i ≤ 0.5).
- **Each branch's mean velocity head** u²/2g against the Lobith discharge (Fig. 4.4.15).

**The piece.** The predicted lag is β(Q) × s(h_v(Q)). The switch s is 0 below a velocity head of 0.01 m and 1 above 0.02 m: below that, the thesis says, "the strength of the eddy as a mixing tool will reduce" (p. 217). **Nothing is fitted.** β and h_v are the branches' published values and the thresholds are the thesis's, so every release is out of sample. Run `lag_rule.py`.

| | No storage (the model before) | One β per branch | β(Q) switched by velocity head |
|---|---|---|---|
| Waal and Lek, 11 | MAE 0.235, within uncertainty 3/11 | MAE 0.075, 10/11 | **MAE 0.056, 11/11** (mean error +0.005) |
| IJssel, 4 | MAE 0.056, 3/4 | MAE 0.264, 0/4 | MAE 0.251, 0/4 |
| All 15 | MAE 0.187, 6/15 | MAE 0.126, 10/15 | **MAE 0.108, 11/15** |

**Adopted** (`groyne-field-storage` in the register; `fdmr_plugins.river_routing.storage`, the engine's `storage_ratio`):
- **The physics is global:** exchange at 1e-5/s, as fitted above; stored parcels held; the switch by velocity head.
- **The place is local:** each branch's β and velocity head against Lobith, in `regions/rhine-meuse/region.toml`. A reach without groyne fields has none, so nothing changes in the Bay-Delta.
- **It is kept on the IJssel too.** Its measured lags are about zero although its groyne fields give β 0.20–0.28. Tuning one branch would break the rule that a piece is judged everywhere it applies.
  - The thesis's own reading: the IJssel's clouds have long tails that the centroid misses. Counting the tail gives 0.21/0.14 in 1989 and 0.16/0.10 in 1990 (Table 4.4.6, note 5). A stricter restriction (β_i ≤ 0.3) then matches.
  - So the IJssel is an open misfit, not a reason to drop the piece.
