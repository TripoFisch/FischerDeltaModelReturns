# The Rhine-Meuse tidal network against Rijkswaterstaat's stations (#23, #153, #195)

Our own solver (`fdmr_math::saint_venant`) runs the delta's tidal branches as a network built from open data (`fdmr_runner.network_build`, `regions/rhine-meuse/tidal.toml`):

- 25 channels, 325 km, from Rijkswaterstaat's waterway network (NWB Vaarwegen);
- a cross-section every 1.5 km at most, from Rijkswaterstaat's measured 1 m bed levels;
- four pools holding the storage beside the channels: the Rotterdam port's tidal basins (two pools, 10.7 km²) and the Biesbosch's creeks (two pools, 21.6 km²), their areas from Kadaster's TOP10NL;
- the Haringvliet sluices operated by LPH'84 and the Kier;
- the Maeslant barrier at its closing levels.

It is driven by the measured levels at Hoek van Holland (also the Hartelkanaal's sea end) and outside the Haringvliet sluices (Stellendam), and by the measured river discharges (Hagestein, Millingen 27 h later, Megen) (`fdmr_plugins.open_network`). Chloride is carried on its water by the transport block of #124, the pools included.

`check.py` fits one number per quantity on training fortnights and judges others, held out:

- **Manning's n**, one for the network, fitted to the tide: the RMSE with each station's mean error removed, the median over the stations, the mean over the training fortnights.
- **The dispersion length**, one for the network, fitted to chloride the same way.

A station marked `held_out` in `tidal.toml` is never used in a fit, only judged: Gouda's level, and chloride at the Spijkenisse bridge and at Kier 2 behind the Haringvliet sluices.

```
python tools/validation/rhine_meuse_tidal/check.py --train 2026-02-21 2026-05-16 2026-10-30 \
  --test 2026-03-07 2026-09-05 2026-11-13 --days 14 --chloride \
  --manning 0.020 0.022 0.024 0.026 0.028 0.030 0.032 0.034 0.038 --dispersion 1000 2000 3000 5000
```

Run 1 Dec 2026; the numbers are in `results.json`. Lobith's median discharge over each fortnight:

| | Training | | | Held out | | |
|---|---|---|---|---|---|---|
| From | 21 Feb | 16 May | 30 Oct | 7 Mar | 5 Sep | 13 Nov |
| Lobith (m³/s) | 4655 | 1318 | 648 | 2158 | 684 | 787 |

## What changed for #153, and what it did

The network as #23 built it (20 channels, 284 km) left out three things. Each is now in:

- **The port's tidal basins** off the Nieuwe Waterweg and the Nieuwe Maas, as two pools: at Botlek (4.1 km²) and at a new junction off the Waalhaven (6.6 km²). That is half again the water of the channels they open onto.
- **The Biesbosch's creeks** beside the Nieuwe Merwede and the Amer, as two pools (8.3 and 13.3 km²) at the Nieuwe Merwede's two ends.
- **The Hartelkanaal**, a second way from the sea (the Beerkanaal) to the Oude Maas at Spijkenisse, through the Hartelkering. It is 20.5 km, surveyed by Rijkswaterstaat in strips.

The **Hollandsche IJssel** (20.2 km to Gouda's locks, #195) came in with them.

Still left out: the floodplains above the surveyed banks; the Europoort's and the Hartelkanaal's own basins; the abstractions; and the Volkerak (`tidal.toml`, at the top).

**The fit is now held.** The tide's error has a clear minimum. Fitted over three fortnights, the old network's minimum was 0.078 m (n = 0.028), and the new network's is 0.055 m (n = 0.026), within the usual 0.020-0.026 at its high end.

| n | 0.020 | 0.022 | 0.024 | 0.026 | 0.028 | 0.030 | 0.032 | 0.034 | 0.038 |
|---|---|---|---|---|---|---|---|---|---|
| Old network (m) | 0.095 | 0.087 | 0.082 | 0.079 | **0.078** | 0.079 | 0.080 | 0.083 | 0.082 |
| New network (m) | 0.060 | 0.059 | 0.057 | **0.055** | 0.055 | 0.057 | 0.062 | 0.065 | 0.075 |

The first fit chose 0.038 on one low-flow fortnight. Fitted over three, even the old network would choose 0.028. So part of the old n was the single fortnight, and part was the missing storage.

**The high-flow fortnight is the worst fitted** (0.078 m at n = 0.026, against 0.041-0.045 for the other two). It alone would choose n = 0.020 or lower. The floodplains, left out, are the likely reason.

## Levels, held out: before and after

The old network was refitted on the same three fortnights (n = 0.028, dispersion length 2 km), so both are judged alike. Each figure is the median over the 10 stations and three held-out fortnights; the mean error is the mean of the absolute values.

| | RMSE (m) | Tide's RMSE (m) | Mean error (m) | Range, model / measured | Lag (min) | Willmott |
|---|---|---|---|---|---|---|
| #23's network, n = 0.038, 13-27 Nov only (the old README) | 0.105 | 0.096 | 0.020 | 0.92 | 10 | 0.986 |
| #23's network, refitted, n = 0.028 | 0.091 | 0.074 | 0.042 | 0.99 | 15 | 0.984 |
| **This network, n = 0.026** | **0.083** | **0.059** | 0.058 | 1.02 | **5** | **0.987** |

Per station, the tide's RMSE (m), old → new, on the three held-out fortnights:

| Station | 7-21 Mar | 5-19 Sep | 13-27 Nov | New range ratio (Nov) | New bias (Nov, m) |
|---|---|---|---|---|---|
| Maassluis | 0.062 → 0.045 | 0.073 → 0.054 | 0.059 → 0.041 | 0.95 | -0.016 |
| Vlaardingen | 0.098 → 0.060 | 0.103 → 0.061 | 0.095 → 0.056 | 0.90 | -0.041 |
| Rotterdam (Boerengat) | 0.114 → 0.072 | 0.127 → 0.080 | 0.113 → 0.070 | 0.87 | -0.049 |
| Krimpen aan de Lek | 0.115 → 0.077 | 0.118 → 0.082 | 0.118 → 0.082 | 1.05 | -0.095 |
| Schoonhoven | 0.162 → 0.164 | 0.172 → 0.179 | 0.180 → 0.186 | 1.28 | -0.085 |
| Spijkenisse | 0.074 → 0.042 | 0.077 → 0.051 | 0.072 → 0.039 | 0.95 | -0.063 |
| Goidschalxoord | 0.058 → 0.042 | 0.065 → 0.051 | 0.059 → 0.047 | 1.03 | -0.101 |
| Dordrecht | 0.074 → 0.051 | 0.064 → 0.046 | 0.078 → 0.058 | 1.01 | -0.082 |
| Moerdijk | 0.070 → 0.059 | 0.047 → 0.034 | 0.070 → 0.060 | 1.20 | -0.078 |
| Hellevoetsluis | 0.063 → 0.059 | 0.046 → 0.049 | 0.067 → 0.067 | 1.23 | -0.086 |
| Gouda (held out, new) | 0.145 | 0.160 | 0.151 | 0.97 | -0.085 |

**Better.** The tide's error falls at eight of the ten stations, by about a third from Vlaardingen to Spijkenisse. The tide's lag at Rotterdam goes from 20 minutes early to none. Gouda's tide is never fitted, and still has its range within 4%.

**Worse.**
- **The mean level.** The mean error grows from 0.042 to 0.058 m: the network now stands 5-10 cm low inland. The fit takes the tide alone, so the lower n and the Hartelkanaal's extra way out lower the mean, and nothing holds it.
- **The Lek above Krimpen.** Schoonhoven's range is now 1.28 times the measured. Its tide's error is unchanged at about 0.17 m. One n for every channel lets the tide up the Lek too freely. The Lek has groynes; a friction from the bed and banks' type (#195's environmental modifiers) is the likely answer, not a Lek's own n.

## Chloride, held out: before and after

The mean over each station's sensor depths, after a week settling from the rivers' water. Dispersion length 2 km in both: refitted, the old network also chooses 2 km. RMSE in mg/L, old → new:

| Station | 7-21 Mar | 5-19 Sep | 13-27 Nov | Nov medians, measured / new model |
|---|---|---|---|---|
| Rotterdam, Lekhaven | 739 → 735 | 3200 → 3082 | 2590 → 2488 | 3188 / 1220 |
| Rotterdam, Brienenoord | 92 → 92 | 1539 → 1284 | 1243 → 1019 | 260 / 606 |
| Kinderdijk (Lek) | 36 → 36 | 350 → 318 | 495 → 439 | 142 / 246 |
| Spijkenisse, Beerenplaat | 292 → 246 | 1025 → 854 | 874 → 682 | 138 / 579 |
| Spijkenisse bridge (held out, new) | 1223 | 2722 | 1806 (Willmott 0.87, daily r 0.99) | 1059 / 853 |
| Stellendam, behind the sluices | 8587 → 8884 | 226 → 226 | 4744 → 4870 | 309 / 107 |
| Kier 2, behind the sluices (held out, new) | 4955 | 22 | 1894 | 165 / 121 |

**Better.** On the two low-flow fortnights, the error falls by 4-22% at all four stations up the Nieuwe Maas, the Lek and the Oude Maas. In March (Lobith 2158 m³/s) the network brings almost no salt up the Nieuwe Waterweg, where Lekhaven measured a median of 594 mg/L. That is the wedge's work, which no single layer does (#179).

**Unchanged and failing: the Kier.** When Lobith passes 1500 m³/s, the sluices' flood opening lets the sea in. In the network the sea's water then enters the junction behind the sluices whole, and the cells beside it. In March, Stellendam's model median was 7977 mg/L against 758 measured, and at Kier 2 it was 6017 against 1086. Two things are wrong, and neither is fitted away:
- the flood openings are the Kier table's maxima;
- a single layer mixes the inflow through the depth at once, where the sea's water sinks into the scour holes behind the sluices.

This is #195's first stage, left open.

## Cost

A fortnight of levels, 4608 steps of 5 minutes, takes 2.0-2.1 s of CPU (1.7-1.8 s before). With chloride, 21 days take 14-16 s (11-12 s before). Measured in WSL fdmr-dev; the runner's cores are slower.
