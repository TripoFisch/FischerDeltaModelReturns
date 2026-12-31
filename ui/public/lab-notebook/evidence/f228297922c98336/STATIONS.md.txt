# Conductivity error at each issued Delta station

The first two errors compare issued models on the full published verification library. The four errors on the right cover only forecasts where an earlier published station history met the input rules. The columns headed N count unique readings. All errors are root mean squares in µS/cm. A smaller error is closer to the gauge. The last column shows how much of Sturgeon's squared error in the smaller comparison came from mean bias over the episode.

A site marked recovered had insufficient coverage under the latest store's receipt timestamps. The published histories restore those measured values. See the [study notes](README.md) for the time offsets, coverage gates and limits.

| Station | Receipt support | N | Sturgeon | DSM2 | N with history | Sturgeon | DSM2 | Earlier hold | Bounded tide | Mean bias share |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ANH | Recovered | 591 | 1538.562 | 1510.545 | 447 | 1407.756 | 1383.522 | 1829.731 | 1191.722 | 57.1% |
| DLC | Original | 607 | 48.777 | 48.827 | 493 | 51.069 | 51.137 | 5.661 | 5.604 | 88.8% |
| DSJ | Original | 605 | 293.661 | 279.095 | 488 | 328.616 | 312.113 | 177.684 | 85.651 | 57.4% |
| EMM | Original | 607 | 1219.864 | 1209.459 | 508 | 1266.226 | 1256.048 | 766.265 | 679.607 | 37.2% |
| FAL | Original | 607 | 390.724 | 376.383 | 508 | 433.324 | 416.271 | 423.208 | 223.365 | 41.0% |
| FPT | Original | 588 | 10.313 | 10.305 | 494 | 10.029 | 10.022 | 9.516 | 9.056 | 2.5% |
| GLC | Recovered | 533 | 134.162 | 132.822 | 454 | 131.903 | 130.573 | 258.952 | 141.378 | 8.7% |
| GSS | Original | 607 | 10.276 | 10.284 | 507 | 9.734 | 9.751 | 8.603 | 8.393 | 8.7% |
| HOL | Original | 580 | 114.511 | 108.628 | 463 | 128.250 | 121.270 | 96.844 | 78.930 | 46.7% |
| LIB | Original | 605 | 20.506 | 20.262 | 508 | 19.856 | 19.613 | 9.333 | 8.445 | 66.5% |
| MDM | Recovered | 531 | 28.640 | 26.986 | 452 | 24.149 | 22.621 | 62.085 | 62.038 | 51.2% |
| MSD | Recovered | 533 | 106.285 | 106.287 | 454 | 103.981 | 103.982 | 95.911 | 95.683 | 46.4% |
| MSL | Recovered | 530 | 1281.467 | 1292.206 | 451 | 1209.686 | 1222.744 | 1243.458 | 1216.850 | 21.2% |
| OBI | Recovered | 533 | 136.182 | 128.284 | 454 | 130.541 | 122.808 | 57.366 | 57.720 | 72.1% |
| OH4 | Recovered | 531 | 143.519 | 136.579 | 448 | 133.331 | 126.661 | 52.797 | 53.736 | 86.6% |
| OLD | Recovered | 530 | 99.687 | 100.672 | 385 | 95.164 | 96.091 | 83.055 | 83.589 | 53.8% |
| PPT | Recovered | 533 | 66.261 | 62.038 | 397 | 58.045 | 54.246 | 58.473 | 47.489 | 36.3% |
| RVB | Recovered | 533 | 164.854 | 161.911 | 454 | 162.933 | 160.085 | 92.653 | 90.319 | 32.1% |
| SDC | Original | 606 | 10.454 | 10.458 | 506 | 9.918 | 9.916 | 9.505 | 9.192 | 0.4% |
| SRH | Recovered | 533 | 11.454 | 11.461 | 454 | 9.978 | 9.989 | 7.552 | 7.088 | 0.9% |
| TRN | Original | 607 | 52.158 | 54.244 | 508 | 55.096 | 57.259 | 59.128 | 59.139 | 91.4% |
| VCU | Original | 607 | 40.967 | 38.825 | 508 | 38.302 | 36.030 | 56.725 | 57.261 | 88.6% |

Never compare errors across columns with different sets of readings. These are older published builds, with no score here for the current release.
