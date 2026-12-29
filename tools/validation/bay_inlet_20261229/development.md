# Development scores at the three Eastern Scheldt gauges

The [measured levels and tests](../bay_dutch_20261229/replay-inputs.json) use the Dutch NAP datum. No interior measurements change the model state. The boundary uses actual Roompot Buiten levels throughout the scored period. That makes this a hydraulic reconstruction. It cannot answer what anyone knew before the tide or storm.

| Period | Run begins, UTC | First scored measurement | End, UTC |
|---|---|---|---|
| Ordinary tides | 25 Nov 2026 07:00 | 27 Nov 07:00 | 8 Dec 00:00 |
| Storm Pia | 20 Dec 2023 00:00 | 21 Dec 00:00 | 23 Dec 12:00 |

The ordinary run starts only after the gap identified by the [earlier pressure study](../bay_zeeland_20261229/README.md). The replay retains the 300 s model step. For the paired column each of the three interior sites gets equal weight after calculating its own root mean squared error at the exact 10-minute readings. The stricter column requires quality code 00 at both that gauge and the exterior boundary. Availability and the published quality flag do not resolve station accuracy. All level errors below are centimetres.

### At each spacing

The speed columns refer to simulated flow in permanent internal openings, with spin-up shown separately. The Froude column uses the reference depth at the opening, with 1 denoting flow at the nominal shallow-water wave speed. The final column is the mean exchange per tide in million cubic metres. Each linked row includes its signed water balance and pressure decomposition. The linked calculations also distinguish water moving across shallow thresholds and through the barrier.

#### Ordinary tide

| Method | Grid, m | Paired | Both 00 | Marollegat | Roompot inside | Stavenisse | Spin-up, m/s | Scored, m/s | Froude | Exchange |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Instantaneous](ref-continuous-200.json) | 200 | 11.17 | 11.21 | 12.15 | 11.46 | 9.88 | 5.10 | 5.07 | 0.90 | 818.9 |
| [Instantaneous](ref-continuous-100.json) | 100 | 10.43 | 10.48 | 11.12 | 10.98 | 9.19 | 9.83 | 10.08 | 1.84 | 813.7 |
| [2.5 m core](submerged-continuous-200.json) | 200 | 11.29 | 11.34 | 11.95 | 11.74 | 10.17 | 3.53 | 3.46 | 0.64 | 823.7 |
| [2.5 m core](submerged-continuous-100.json) | 100 | 11.24 | 11.29 | 11.83 | 11.76 | 10.13 | 6.33 | 6.18 | 1.24 | 823.2 |
| [Finite filling](lag-continuous-200.json) | 200 | 9.65 | 9.69 | 10.65 | 9.86 | 8.42 | 2.75 | 2.92 | 0.52 | 803.2 |
| [Finite filling](lag-continuous-100.json) | 100 | 8.98 | 9.02 | 9.57 | 9.55 | 7.82 | 2.47 | 2.95 | 0.54 | 801.4 |
| [Shared pressure](lateral-continuous-200.json) | 200 | 11.83 | 11.88 | 12.70 | 12.27 | 10.54 | 3.05 | 2.97 | 0.53 | 827.2 |
| [Shared pressure](lateral-continuous-100.json) | 100 | 11.84 | 11.89 | 12.46 | 12.45 | 10.61 | 2.54 | 2.54 | 0.37 | 828.2 |
| [Expansion loss](throats-continuous-200.json) | 200 | 9.66 | 9.70 | 10.68 | 9.87 | 8.43 | 2.73 | 2.90 | 0.52 | 803.2 |
| [Expansion loss](throats-continuous-100.json) | 100 | 8.99 | 9.03 | 9.58 | 9.56 | 7.83 | 2.47 | 2.95 | 0.54 | 801.4 |
| [Overflow](overspill-continuous-200.json) | 200 | 11.73 | 11.77 | 12.72 | 12.09 | 10.38 | 2.00 | 2.04 | 0.36 | 826.1 |
| [Overflow](overspill-continuous-100.json) | 100 | 11.72 | 11.76 | 12.48 | 12.24 | 10.43 | 2.49 | 2.46 | 0.44 | 826.8 |
| [Joint](crosslag-continuous-200.json) | 200 | 9.87 | 9.91 | 11.01 | 10.00 | 8.59 | 1.84 | 1.90 | 0.34 | 804.7 |
| [Joint](crosslag-continuous-100.json) | 100 | 9.01 | 9.05 | 9.67 | 9.54 | 7.82 | 1.92 | 1.82 | 0.30 | 801.8 |
| [Joint, faster response](crossopen-continuous-200.json) | 200 | 11.58 | 11.62 | 12.62 | 11.86 | 10.24 | 1.97 | 2.02 | 0.36 | 823.1 |
| [Joint, faster response](crossopen-continuous-100.json) | 100 | 11.55 | 11.59 | 12.36 | 12.01 | 10.28 | 2.39 | 2.37 | 0.42 | 823.9 |

#### Storm Pia

| Method | Grid, m | Paired | Both 00 | Marollegat | Roompot inside | Stavenisse | Spin-up, m/s | Scored, m/s | Froude | Exchange |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Instantaneous](ref-pia-200.json) | 200 | 31.36 | 31.42 | 33.62 | 30.32 | 30.16 | 4.15 | 6.21 | 1.12 | 690.8 |
| [Instantaneous](ref-pia-100.json) | 100 | 31.49 | 31.54 | 33.65 | 30.51 | 30.30 | 8.42 | 9.78 | 1.78 | 686.7 |
| [2.5 m core](submerged-pia-200.json) | 200 | 31.35 | 31.40 | 33.47 | 30.37 | 30.20 | 3.02 | 9.35 | 1.88 | 695.5 |
| [2.5 m core](submerged-pia-100.json) | 100 | 31.30 | 31.35 | 33.39 | 30.33 | 30.16 | 5.37 | 11.40 | 2.29 | 694.3 |
| [Finite filling](lag-pia-200.json) | 200 | 31.29 | 31.35 | 33.34 | 30.30 | 30.23 | 2.35 | 2.74 | 0.49 | 677.1 |
| [Finite filling](lag-pia-100.json) | 100 | 31.56 | 31.62 | 33.57 | 30.62 | 30.51 | 2.09 | 3.94 | 0.71 | 676.1 |
| [Shared pressure](lateral-pia-200.json) | 200 | 31.69 | 31.74 | 34.13 | 30.61 | 30.32 | 2.21 | 3.93 | 0.70 | 698.9 |
| [Shared pressure](lateral-pia-100.json) | 100 | 31.66 | 31.71 | 34.01 | 30.64 | 30.33 | 1.90 | 4.94 | 0.89 | 699.8 |
| [Expansion loss](throats-pia-200.json) | 200 | 31.29 | 31.34 | 33.34 | 30.30 | 30.23 | 2.34 | 2.76 | 0.49 | 677.1 |
| [Expansion loss](throats-pia-100.json) | 100 | 31.56 | 31.62 | 33.57 | 30.61 | 30.50 | 2.09 | 3.92 | 0.72 | 676.1 |
| [Overflow](overspill-pia-200.json) | 200 | 31.66 | 31.71 | 34.23 | 30.50 | 30.25 | 1.49 | 3.15 | 0.56 | 697.8 |
| [Overflow](overspill-pia-100.json) | 100 | 31.66 | 31.71 | 34.20 | 30.53 | 30.24 | 1.87 | 3.39 | 0.59 | 698.4 |
| [Joint](crosslag-pia-200.json) | 200 | 31.27 | 31.32 | 33.44 | 30.22 | 30.14 | 1.38 | 2.62 | 0.46 | 678.4 |
| [Joint](crosslag-pia-100.json) | 100 | 31.60 | 31.65 | 33.73 | 30.60 | 30.47 | 1.40 | 2.98 | 0.54 | 676.4 |
| [Joint, faster response](crossopen-pia-200.json) | 200 | 31.46 | 31.52 | 33.91 | 30.35 | 30.13 | 1.41 | 3.02 | 0.53 | 695.0 |
| [Joint, faster response](crossopen-pia-100.json) | 100 | 31.47 | 31.52 | 33.90 | 30.39 | 30.13 | 1.80 | 3.08 | 0.56 | 695.7 |

### Decisions under the registered rules

- [Shallower core](decision-submerged.json). The nominal Froude number reached 2.29 in Storm Pia. The largest active speed worsened to 11.40 m/s.
- [Finite filling](decision-lag.json). This gave the best ordinary levels. The largest storm speed rose 43.7% on refinement, outside the 20% limit. The remaining storm maximum was at a 20 m opening near the barrier.
- [Shared pressure](decision-lateral.json). The finer ordinary score increased by 1.41 cm, beyond the 1 cm allowance. The storm peak speed remained sensitive to grid spacing.
- [Expansion loss](decision-throats.json). Additional loss changed the finer storm maximum from 3.94 to 3.92 m/s. The disagreement with the 200 m result was still 41.9%. It failed the [combined checks](compare-throats.json).
- [Overflow](decision-overspill.json). Adding only the shallow passages helped the storm speed check. Ordinary peaks disagreed by 20.54% and mean station error increased 1.28 cm at 100 m. Neither clears the threshold.
- [Joint](decision-crosslag.json). Keeping the original finite filling time and the shallow openings passed the [parent comparisons](compare-crosslag.json) and both grids. The change in storm stage error at 100 m was **+0.11 cm**, a slight deterioration. The effect on simulated peak speeds is much larger.
- [Faster joint response](decision-crossopen.json). Adding shallow exchange capacity to the filling rate passed the storm tests. On the 100 m ordinary grid the mean error increased by 1.12 cm against the instantaneous model. It also [lost to finite filling](compare-crossopen.json) by over 2 cm at every site in that panel.

### What remains wrong during Storm Pia

Each 300 s development run retained the first simulated closure at 19:20 UTC on 21 December. The storm's largest measured level at Marollegat came at **23:10 on 22 December**. Both [instantaneous](ref-pia-100.json) and [joint](crosslag-pia-100.json) calculations selected an earlier maximum at 20:20 on 21 December. Although the joint maximum was within 2.4 cm of the measured maximum in height, it was 26 hours and 50 minutes early. At the time of the true maximum the model was 31.9 cm low. That is a substantial unresolved error in which high tide mattered most.

The joint result is the candidate for the [separately registered October and time-step check](inlet-repeat-plan.md). None of these development scores justifies an operational change.
