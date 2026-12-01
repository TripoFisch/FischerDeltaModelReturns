# The Rhine-Meuse tidal network against Rijkswaterstaat's stations (#23)

Our own solver (`fdmr_math::saint_venant`) runs the delta's tidal branches as a network built from open data (`fdmr_runner.network_build`, `regions/rhine-meuse/tidal.toml`):

- 20 channels, 284 km, from Rijkswaterstaat's waterway network (NWB Vaarwegen);
- a cross-section every 1.5 km at most, from Rijkswaterstaat's measured 1 m bed levels;
- the Haringvliet sluices operated by LPH'84 and the Kier;
- the Maeslant barrier at its closing levels.

It is driven by the measured levels at Hoek van Holland and outside the Haringvliet sluices (Stellendam), and by the measured river discharges (Hagestein, Millingen 27 h later, Megen) (`fdmr_plugins.open_network`). Chloride is carried on its water by the transport block of #124.

`check.py` fits one number per quantity on the first fortnight and judges the second, held out:

- **Manning's n**, one for the network, fitted to the tide: the RMSE with each station's mean error removed, the median over the stations.
- **The dispersion length**, one for the network, fitted to chloride.

Both fortnights had low river flow: Lobith 583-2398 m³/s, median 787. So the Haringvliet sluices stood shut on most tides, and salt reached the Nieuwe Maas.

```
python tools/validation/rhine_meuse_tidal/check.py --train 2026-10-30 --test 2026-11-13 --days 14 --chloride \
  --manning 0.018 0.020 0.022 0.024 0.026 0.028 0.030 0.034 0.038 --dispersion 2000 3000 5000
```

Run 29 Nov 2026; the numbers are in `results.json`.

## How the fit was chosen, and what it says

A first fit took the raw RMSE and chose n = 0.038. It damps the tide's range at Rotterdam to 0.82 of the measured to offset each station's mean error, which carries wind set-up and other things the network does not hold. It did worse held out than lower values. So the fit was changed to the tide's own error, with the mean reported apart.

The tide's error is nearly flat over n = 0.026-0.038 (0.062-0.067 m on the training fortnight), and its minimum is still 0.038. The fortnight does not constrain n well. 0.038 is above the 0.020-0.026 usual for these channels. The likely cause is what the network leaves out: the port basins, the Hartelkanaal, the floodplains and the Biesbosch creeks.

## Levels, 13-27 Nov 2026 (held out), n = 0.038

| Station | RMSE (m) | Tide's RMSE (m) | Bias (m) | Range, model / measured | Measured range (m) | Lag (min) | Willmott |
|---|---|---|---|---|---|---|---|
| Maassluis | 0.066 | 0.065 | +0.014 | 0.93 | 1.74 | 0 | 0.997 |
| Vlaardingen | 0.103 | 0.103 | -0.001 | 0.85 | 1.80 | -10 | 0.992 |
| Rotterdam (Boerengat) | 0.123 | 0.123 | -0.008 | 0.82 | 1.79 | -10 | 0.988 |
| Krimpen aan de Lek | 0.111 | 0.111 | +0.003 | 0.91 | 1.31 | -20 | 0.985 |
| Schoonhoven | 0.119 | 0.117 | +0.023 | 1.01 | 1.21 | -20 | 0.980 |
| Spijkenisse | 0.088 | 0.088 | +0.003 | 0.86 | 1.62 | 0 | 0.993 |
| Goidschalxoord | 0.070 | 0.069 | -0.007 | 0.94 | 1.15 | -10 | 0.993 |
| Dordrecht | 0.108 | 0.101 | +0.040 | 0.93 | 0.79 | -10 | 0.967 |
| Moerdijk | 0.107 | 0.091 | +0.056 | 0.93 | 0.37 | -30 | 0.936 |
| Hellevoetsluis | 0.087 | 0.076 | +0.043 | 0.90 | 0.39 | 0 | 0.958 |
| **Median** | **0.105** | **0.096** | mean of the absolute biases 0.020 | **0.92** | | 10 | **0.986** |

A negative lag means the model's tide arrives early.

For comparison, the levels on the training fortnight at n = 0.030, before the fit chose: median RMSE 0.080 m, range 0.97, Willmott 0.988. The held-out fortnight at n = 0.030 (not chosen) gave a median RMSE of 0.083 m and range 0.98.

## Chloride, 13-27 Nov 2026 (held out), dispersion length 3 km

The mean over each station's sensor depths, after a week settling from the rivers' water.

| Station | Median, measured / model (mg/L) | 95th pct, measured / model | RMSE | Willmott | Daily means' r |
|---|---|---|---|---|---|
| Rotterdam, Lekhaven | 3188 / 1168 | 7142 / 2817 | 2418 | 0.68 | 0.994 |
| Rotterdam, Brienenoord | 260 / 633 | 4139 / 1461 | 1132 | 0.66 | 0.933 |
| Kinderdijk (Lek) | 142 / 260 | 1761 / 915 | 456 | 0.72 | 0.831 |
| Spijkenisse, Beerenplaat | 138 / 478 | 5118 / 2786 | 1041 | 0.84 | 0.909 |
| Stellendam (Haringvliet, behind the sluices) | 309 / 107 | 1502 / 14829 | 4327 | 0.20 | 0.449 |

**What it shows.** The salt's rise and fall from day to day is right: the daily means correlate at 0.83-0.99. Its strength is a one-dimensional model's. In the Nieuwe Waterweg and the Nieuwe Maas the salt comes in as a wedge under the river's water. One dispersion length spreads it along the channel instead, too weak at its head (Lekhaven) and too strong upstream (Brienenoord, Kinderdijk).

**Rerun with the transport block limited through the junctions (#156, 30 Nov 2026).** The block no longer smears salt where a junction only passes water on. At n = 0.038 the fit over 1, 2, 3 and 5 km still chose 3 km (the training fortnight's median RMSE 884 mg/L, as before). Each held-out station's RMSE moved by 0.4% or less (Lekhaven 2428, Brienenoord 1135, Kinderdijk 456, Beerenplaat 1042, Stellendam 4329). The table above is from before; the dispersion length stands.

**Stellendam fails.** On the Kier's flood openings, from a Lobith flow of 1500 m³/s, the sea's water enters the network's node behind the sluices whole. There, in the delta, it mixes into the Haringvliet's deep scour holes before the station.

## Cost

A fortnight of the network, 4608 steps of 5 minutes, takes 0.7 s of CPU. With chloride it is 3.6 s for 21 days.
