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
- **Shear and mixing:** the shear across the channel with lateral mixing 0.23 d u* (#29).
- **Storage:** dead-zone storage at the engine's exchange rate, for a storage ratio β (#27).
- **Speed:** the dye's own, so what is judged is the spreading, not the travel time.
- **Width and depth:** the release's own measured means.

**Fitting.** β is a place property, so one value per stream. It is fitted on a grid (0 to 1) on two releases and judged on the third, each release held out in turn, against no storage. A curve is scored by its relative shape RMSE (the RMSE of the unit-area curve over the measured peak), with the centroid, spread, skew and peak time beside it.

`python simulate.py` prints the table. CI runs `--check` against `results.json`.

## Results (29 Nov 2026)

| Stream | Held out | β fitted on the other two | Relative shape RMSE, no storage | With the fitted β |
|---|---|---|---|---|
| Monocacy, subreach D | Nov 1967, 286 cfs | 0.2 | 0.198 | 0.224 |
| | Jun 1968, 720 cfs | 0.2 | 0.175 | 0.270 |
| | Sep 1968, 108 cfs | 0.0 | 0.255 | 0.255 |
| Conococheague Creek | May 1969, 241 cfs | 0.1 | 0.193 | 0.200 |
| | Sep 1969, 91 cfs | 0.1 | 0.162 | 0.128 |
| | Apr 1970, 1040 cfs | 0.1 | 0.228 | 0.210 |
| Antietam Creek | May 1969, 41 cfs | 0.0 | 0.363 | 0.363 |
| | Mar 1970, 180 cfs | 0.1 | 0.098 | 0.212 |
| | Aug 1970, 85 cfs | 0.1 | 0.230 | 0.170 |

**What it shows: a misfit, recorded, not tuned.**
- **One storage ratio per stream does not carry over from release to release.** Held out, it helps three times, hurts four and changes nothing twice. The best β for a release ranges from 0 to 0.2 on the same stream. So storage is not adopted for these streams.
- **The spreading's size is wrong in both directions.** Without storage, the predicted cloud's spread is:
  - on the Monocacy and the Conococheague, a median 1.16–1.17× the measured (0.6× to 1.6×);
  - on the narrow Antietam, 0.5× (0.3× to 1.0×).
  
  Fischer's shear dispersion scales as W²/ε. With ε = 0.23 d u* (Elder's straight-channel value), it is too strong on the wider streams and too weak on the narrow one.
- **The measured clouds are more skewed than the engine's,** everywhere: a median skew of 1.2–2.0 measured, against 0.5–0.7 predicted.
- **The hypotheses**, to test model-wide, not here:
  - lateral mixing raised by bends on the wider streams (the bend candidate of #27);
  - storage exchanging faster than the Rhine's 1e-5/s in small pool-and-riffle streams, which would add skew without much delay.
  
  Both change every river, so either would be judged against the Rhine clouds as well.
