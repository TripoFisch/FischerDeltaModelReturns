# Dye clouds on three Maryland streams, 1967–1970 (issue #31)

A validation river set, not a published map region: the measured dye clouds that best test how the engine spreads a cloud. There are three releases at the same sampling sites on each stream, across a 3× to 10× range of discharge, with full concentration-time curves tabulated.

**Source.** Nordin, C. F., and Sabol, G. V. (1974), *Empirical data on longitudinal dispersion in rivers*, USGS Water-Resources Investigations 74-20 (ref:nordin1974, doi:10.3133/wri7420, public domain).
- Appendix B: every station's curve (pp. 113–172).
- Table 2: the channel at the sites (pp. 34–35).
- Appendix A: the releases.

The field work is Taylor (1970) and Taylor and Solley (1971), not read here.

| Stream | Cases | Releases (discharge at the first site) | Sites used (miles below the injection) |
|---|---|---|---|
| Monocacy River, subreach D | 6, 8, 9 | 14 Nov 1967 (286 cfs), 7 Jun 1968 (720), 25 Sep 1968 (108) | 4.65, 11.7, 17.2, 21.0 |
| Conococheague Creek | 10, 11, 12 | 6 May 1969 (241), 30 Sep 1969 (91), 30 Apr 1970 (1040) | 2.75, 5.4, 8.35, 12.35 |
| Antietam Creek | 1, 2, 3 | 27 May 1969 (41), 24 Mar 1970 (180), 18 Aug 1970 dose A (85) | 1.6, 5.95, 13.35, 18.4 |

The other curves are transcribed too: the Monocacy's subreach C, Antietam dose B, and the Conococheague's and Antietam's further sites.

## Reading the tables (`curves.json`, `hydraulics.toml`)

**The curves.** All 56 curves (60 printout pages) were read from the scan, 29 Nov 2026. Each page was read twice over: by eye from the page image, and against the page's own arithmetic.
- **Within each row:** the conservative concentration is the observed one over the recovery ratio, and the discharge-adjusted one is a fixed multiple of it.
- **For each curve:** integrated, it must give the centroid and variance the printout states. `check_curves.py` checks this in CI. Every curve gives them within 0.02 h and 2%; most give them to the printed digits.

**Checked against TIERRAS.** TIERRAS (Rodríguez et al. 2025, ref:rodriguez2025tierras) is a digital copy of the same tables. It is licensed CC BY-NC, so it was used only to check this reading; none of its values are used.
- **89 values differ in a way the rows' arithmetic settles,** and in every one TIERRAS is the one that does not fit. Examples: 70.97 for 20.97, adjusted values swapped between rows, times such as 8.61 for 8.6.
- **14 differ in the last digit,** by 0.01–0.25 ppb, which the arithmetic cannot settle. This reading is kept; each is under 1% of its curve's peak.

**The channel** (`hydraulics.toml`, Table 2):
- Width, depth and velocity were measured by current meter at the bridges and gauges, at the discharge named, beside each site's slope. They are independent of the dye.
- Each measurement checks as Q = B D V.
- Two smudged values are worked out that way: case 9 site 1's width is 153 ft; case 10 site 2's velocity is 1.36 ft/s.
- u* is computed as √(g D S), as the engine does. The table's own u* agrees with that everywhere but one place (case 9 site 1 prints .044 for 0.101).

**NWIS** (ref:usgs_waterdata) daily discharge agrees with the printed discharges at the gauges, for example the Monocacy at Jug Bridge (01643000): 724 cfs against 728 cfs on 7 Jun 1968, and 110 against 110 on 25 Sep 1968.

## The check (`simulate.py`, on the engine)

`simulate.py` drives the engine's own parcel steps through `fdmr_py.reach_arrivals` (#127). For each release, the measured curve at the first site is sent down to each later site. Each segment between two sites is a uniform reach:
- **Shear and mixing:** the shear across the channel (#29) with the engine's lateral mixing: Deng et al.'s law since #145, ε = (0.145 + (U/u*)(W/d)^1.38 / 3520) d u* (ref:deng2001, eqs. 22–23); before it, Elder's 0.23 d u*. Both are run, so every release is scored before and after.
- **Storage:** dead-zone storage at the engine's exchange rate, for a storage ratio β (#27).
- **Speed:** the dye's own, so what is judged is the spreading, not the travel time.
- **Width and depth:** the release's own measured means.

**Fitting.** β is a place property, so one value per stream. It is fitted on a grid (0 to 1) on two releases and judged on the third, each release held out in turn, against no storage. A curve is scored by its relative shape RMSE (the RMSE of the unit-area curve over the measured peak), with the centroid, spread, skew and peak time beside it.

`python simulate.py` prints the table. CI runs `--check` against `results.json`.

## Results

### The lateral mixing law (#145, 1 Dec 2026): Deng et al. 2001 adopted

No storage, each release through the engine with Elder's 0.23 d u* (the law before) and Deng et al.'s (the law now):

| Stream | Release | Shape RMSE, Elder | Shape RMSE, Deng | Spread over measured, Elder | Deng | Skew, measured | Elder | Deng |
|---|---|---|---|---|---|---|---|---|
| Monocacy River, subreach D | 14 Nov 1967, 286 cfs | 0.198 | 0.122 | 1.38 | 0.90 | 1.24 | 0.51 | 0.59 |
| | 7 Jun 1968, 720 cfs | 0.175 | 0.116 | 1.16 | 0.79 | 1.37 | 0.52 | 0.50 |
| | 25 Sep 1968, 108 cfs | 0.255 | 0.353 | 0.66 | 0.57 | 1.08 | 1.00 | 1.38 |
| Conococheague Creek | 6 May 1969, 241 cfs | 0.193 | 0.153 | 1.24 | 0.77 | 1.83 | 0.69 | 0.56 |
| | 30 Sep 1969, 91 cfs | 0.162 | 0.283 | 0.93 | 0.64 | 0.72 | 0.55 | 0.32 |
| | 30 Apr 1970, 1040 cfs | 0.228 | 0.148 | 1.37 | 0.96 | 1.23 | 0.44 | 0.58 |
| Antietam Creek | 27 May 1969, 41 cfs | 0.363 | 0.342 | 0.36 | 0.38 | 1.22 | 0.46 | 0.42 |
| | 24 Mar 1970, 180 cfs | 0.097 | 0.085 | 0.79 | 0.73 | 2.00 | 0.30 | 0.24 |
| | 18 Aug 1970, 85 cfs | 0.230 | 0.210 | 0.50 | 0.53 | 1.56 | 0.85 | 0.71 |

Spread and skew are medians over each release's three downstream sites. **7 releases better, 2 worse**; the mean shape RMSE falls from 0.211 to 0.201. On the Rhine clouds (`../rhine_dye`), as the model runs them, with groyne-field storage: the Waal 0.039 → 0.035, the held-out Lek 0.049 → 0.049, both peaks nearer the measured.

**Why the clouds misfit (the diagnosis, #145).** A numpy copy of the engine's parcel step, with the exchange rate free, was run on every release over a grid of lateral mixing (0.5–4 × Elder's), storage ratio (0–0.7) and exchange rate (1e-5 to 3e-4 /s). This was a diagnosis only, and nothing from it is adopted.
- **The dispersion law, on the wider streams.** The Monocacy and the Conococheague (W/d 50–130) want lateral mixing 2–4 times Elder's; the narrow Antietam (W/d 27–34) wants about Elder's. This is the pattern of Deng et al.'s law, which raises a natural channel's mixing with W/d and U/u*: ×2.1–4.3 there, ×0.9–1.2 on the Antietam. Its coefficients come from other rivers (Rutherford's data and Smeithlov's 11 rivers). These three streams are in Deng et al.'s test table, not its fit, so this is a held-out test. **Adopted:** it fixes the over-spreading (1.16–1.38× → 0.77–0.96×).
- **Storage, at low flow.** Every release's skew (measured 0.7–3.1) needs storage: no lateral mixing gives it. The best storage ratio is about 0.1–0.2 at the slow releases (U/u* ≈ 2) and 0–0.05 at the faster ones (U/u* > 3.5). The best exchange rate is 1–3e-5 /s, the Rhine's own order, so faster exchange in pool-and-riffle streams (the issue's second hypothesis) is not what is missing. The β that is missing grows as the flow falls. That is why one β per stream does not carry over from release to release.
- **Geometry, at low flow.** At the four slowest releases the dye moves at 0.4–0.75 times the current-meter velocity at the bridges. So the reach holds 1.3–2.8 times the water of the measured sections: pools between riffles, which the bridge (and gauge) sections do not represent. Taking the reach as wider (A = Q / U_dye) brings the Antietam's 41 cfs release from 0.36 to 0.13 shape RMSE and the Monocacy's 108 cfs one from 0.27 to 0.16, without storage (Elder's law). These are also the two releases Deng's law makes worse: Elder's excess spreading had been standing in for the pools. The engine's channel comes from gauge sections too, so the same bias can apply live on small streams at low flow.
- **Cell size** is not the cause. The check runs the parcels through uniform reaches, with no cells.

**Not adopted: storage by stream type.** No general law for the storage ratio of pool-and-riffle streams could be both verified and held out here:
- Cheong and Seo (2003) and Pedersen (1977) were fitted on data sets that include these three streams.
- Thackston and Schnelle (1970) could not be read in the original.
- It is listed as a candidate (`pool-riffle-storage`, `fdmr_plugins.registry`), with the diagnosis above as its test.

### Storage per stream (#31; refreshed 5 Dec 2026 with exact storage transitions)

β fitted per stream on two releases, judged on the third:

| Stream | Held out | β fitted on the other two | Relative shape RMSE, no storage | With the fitted β |
|---|---|---|---|---|
| Monocacy, subreach D | Nov 1967, 286 cfs | 0.1 | 0.122 | 0.102 |
| | Jun 1968, 720 cfs | 0.2 | 0.116 | 0.309 |
| | Sep 1968, 108 cfs | 0.1 | 0.353 | 0.193 |
| Conococheague Creek | May 1969, 241 cfs | 0.1 | 0.153 | 0.133 |
| | Sep 1969, 91 cfs | 0.0 | 0.283 | 0.283 |
| | Apr 1970, 1040 cfs | 0.1 | 0.148 | 0.169 |
| Antietam Creek | May 1969, 41 cfs | 0.0 | 0.342 | 0.342 |
| | Mar 1970, 180 cfs | 0.1 | 0.085 | 0.214 |
| | Aug 1970, 85 cfs | 0.1 | 0.210 | 0.171 |

One storage ratio per stream still does not carry over: against no storage, held out, it helps four times, hurts three times and changes nothing twice. The storage that is wanted depends on the flow (above), not only on the stream.

The 5 Dec transition-law repair gives four better, two worse and three unchanged shape scores when the previously fitted parameters are held fixed. Repeating the existing leave-one-release-out fitting gives five better, two worse and two unchanged scores against the old implementation. Most of that larger mean improvement comes from Monocacy case 9 selecting beta 0.1 instead of zero; it cannot be attributed to the numerical fix alone. Measurements, hydraulics and the fitting protocol are unchanged. These reused releases establish no new independent forecast skill. [Before/after evidence and limitations](../particle_timestep_repair/storage/README.md) preserve both comparisons and the original results.

### Before #145 (29 Nov 2026, Elder's lateral mixing)

The same table with Elder's 0.23 d u*: relative shape RMSE with no storage 0.198, 0.175, 0.255 (Monocacy), 0.193, 0.162, 0.228 (Conococheague), 0.363, 0.098, 0.230 (Antietam). The fitted β helped three times, hurt four times and changed nothing twice. The spread was 1.16× the measured on the wider streams (0.57–1.59) and 0.5× on the Antietam (0.3–1.0). The skew was 0.5–0.7, where 1.2–2.0 was measured.
