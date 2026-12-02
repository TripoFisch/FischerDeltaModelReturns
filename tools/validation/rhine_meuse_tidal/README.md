# The Rhine-Meuse tidal network against Rijkswaterstaat's stations (#23, #153, #195)

Our own solver (`fdmr_math::saint_venant`) runs the delta's tidal branches as a network built from open data (`fdmr_runner.network_build`, `regions/rhine-meuse/tidal.toml`):

- 29 channels, 382 km, from Rijkswaterstaat's waterway network (NWB Vaarwegen): the delta's tidal branches, and the Western Scheldt from Vlissingen to Bath, a water of its own (#195);
- a cross-section every 1.5 km at most, from Rijkswaterstaat's measured 1 m bed levels;
- four pools holding the storage beside the channels: the Rotterdam port's tidal basins (two pools, 10.7 km²) and the Biesbosch's creeks (two pools, 21.6 km²), their areas from Kadaster's TOP10NL;
- the Haringvliet sluices operated by LPH'84 and the Kier, its flood opening held to the Kier's salt limit (#195);
- the water let out to the Volkerak taken from the Hollandsch Diep as measured (#195);
- the Maeslant barrier at its closing levels.

It is driven by the measured levels at Hoek van Holland (also the Hartelkanaal's sea end), outside the Haringvliet sluices (Stellendam), and at Vlissingen and Bath, and by the measured river discharges (Hagestein, Millingen 27 h later, Megen) and the Volkerak sluices' (`fdmr_plugins.open_network`). Chloride is carried on its water by the transport block of #124, the pools included.

`check.py` fits one number per quantity on training fortnights and judges others, held out:

- **Manning's n**, one for the network, fitted to the tide: the RMSE with each station's mean error removed, the median over the stations, the mean over the training fortnights.
- **The dispersion length**, one for the network, fitted to chloride the same way.

A station marked `held_out` in `tidal.toml` is never used in a fit, only judged: Gouda's level; the Western Scheldt's levels at Terneuzen, Hansweert, Ossenisse and Baalhoek; and chloride at the Spijkenisse bridge, at Kier 1 to 4 behind the Haringvliet sluices, at Middelharnis's buoy, at Ossenisse and at Terneuzen's lock harbour.

```
python tools/validation/rhine_meuse_tidal/check.py --train 2026-02-21 2026-05-16 2026-10-30 \
  --test 2026-03-07 2026-09-05 2026-11-13 --days 14 --chloride \
  --manning 0.020 0.022 0.024 0.026 0.028 0.030 0.032 0.034 0.038 --dispersion 1000 2000 3000 5000
```

Run 1 Dec 2026 for #153 with these arguments; for #195 again with n from 0.022 to 0.030 and dispersion lengths 1, 2 and 3 km, which chose the same 0.026 and 2 km. `results.json` is the #195 run. Lobith's median discharge over each fortnight:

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

## #195: the Kier, the Volkerak, the Western Scheldt (1 Dec 2026)

### The Kier's salt limit

The Kierbesluit's table gives the flood opening by the Rhine's discharge, each area a maximum ("tot maximaal"). It also fixes that the salt may not pass the line Spui-Middelharnis, and the Kier is run to keep it there (ref:paalvast2016kier, pp. 8 and 10). The water board's account of the protocol: the Kier shuts when the limit is threatened (ref:nieuweoogst2018kier).

The network used to open the flood opening to the table's maximum whenever the sea stood higher. It now shuts it while the chloride it carries at the line (Middelharnis's buoy, and off the Spui's mouth) is at or above 150 mg/L. That is the norm at the Bernisse fresh-water intake behind the line (ref:tiessen2016haringvliet). No open text of the protocol gives a threshold of its own. The water board's "100 milligram" names no unit, and is below the rivers' own chloride here.

Stations also now read the carried salt at their own distance along their channel, not at its nearest computational point. Stellendam's nearest point was the sluices' junction itself.

Chloride RMSE (mg/L), old (the table's maxima, the nearest point) → new:

| Station | 7-21 Mar (Lobith 2158 m³/s) | 13-27 Nov | Nov medians, measured / new |
|---|---|---|---|
| Stellendam, behind the sluices | 8884 → 5320 | 4870 → 567 | 309 / 108 |
| Kier 2 (held out) | 4955 → 1033 | 1894 → 47 | 165 / 126 |
| Kier 3 (held out, new) | 3707 | 476 | 241 / 111 |
| Kier 4 (held out, new) | 707 | 46 | 163 / 126 |
| Kier 1 (held out, new) | 154 | 45 | 141 / 161 |
| Middelharnis, on the line (held out, new) | 97 | 92 | 136 / 221 |

In September the flood opening stayed shut (Lobith 684 m³/s), and nothing changed. Of the old errors at the sluices, 5-15% went with the placement, the rest with the limit. With the limit off and the new placement, March's Stellendam RMSE was 8446.

**Still wrong, close by the sluices, when the Kier is open.** In March, Stellendam's and Kier 3's model medians were 3166 and 3155 mg/L, against 758 and 479 measured. The sea's water that comes in sinks into the scour holes behind the sluices, below the sensors. One layer mixes it through the depth. That is the layered block's to do; it was not done here.

Middelharnis's model reads 140-220 mg/L, against 53-136 measured. Behind the line, the rivers' assumed 107 mg/L is too high at high flow (53 measured in March).

### The Volkerak

The water let out of the Hollandsch Diep to the Volkerak is now taken from the network at the Haringvliet's east junction. Its flow is the Volkeraksluizen's two measured openings (median 16 and 21 m³/s, 20-27 Nov 2026). It was left out before, as LPH'84's 50 m³/s.

The levels change by a centimetre or less: Moerdijk's bias in November goes from -0.078 to -0.082 m. The Volkerak itself is not modelled. Dinteloord, its only level station, gave no readings (both its codes, 20-27 Nov 2026), so there is nothing to judge a lake by.

### The Western Scheldt (#195, stage 6)

The Western Scheldt is well mixed, with a tidal range of 4-5 m: the other end of the estuaries from the Nieuwe Waterweg. It is now a water of its own in the network, 57 km from Vlissingen to Bath along the shipping fairway, its sections 0.8-5.1 km wide from Rijkswaterstaat's survey.
- **Its levels** are set at Vlissingen and at Bath. The Scheldt's discharge comes through Bath's level, since no Flemish data is read.
- **Its n is the network's**, fitted to the Rhine-Meuse's tide alone. All its stations are held out.

Levels, the three held-out fortnights:

| Station | Range, model / measured | Measured range (m) | Tide's RMSE (m) | Lag (min) | Willmott |
|---|---|---|---|---|---|
| Terneuzen | 0.99 | 4.0-4.4 | 0.09-0.16 | -10 | 0.996-0.998 |
| Hansweert | 1.02 | 4.3-4.7 | 0.24-0.27 | +20 | 0.992-0.993 |
| Ossenisse | 0.97 | 4.2-4.6 | 0.13-0.15 | +10 | 0.997-0.998 |
| Baalhoek (5 km from Bath) | 1.00 | 4.7-5.0 | 0.12-0.13 | +10 | 0.998 |

The one n, fitted where the tide's range is 0.4-1.8 m, carries a 4-5 m tide here within 4% of its range. Hansweert's tide comes 20 minutes late; it lies off the fairway's line, which runs through the Middelgat.

**Chloride** is too fresh by 14-41%, most in March. At Ossenisse in November the model's median was 11,749 mg/L against 13,615. At Terneuzen's lock harbour it was 11,528 against 14,887. The daily means correlate at 0.92-0.94 in November.

Its sea boundary takes Hoek van Holland's chloride, because no station at the Scheldt's mouth gave readings (Vlissingen, Breskens, Cadzand). Hoek van Holland's water carries the Rhine's plume. Bath's boundary takes Baalhoek's, 5 km inside. A chloride station at the mouth is what this needs, not a refitted dispersion.

### Not built: the North Sea Canal and the IJsselmeer (#195, stages 4 and 5)

Both are measured in level and in some chloride, live:
- the North Sea Canal at IJmuiden, Velsen, Buitenhuizen and Amsterdam; chloride at the Spaarndammerpolder and the NDSM wharf;
- the IJsselmeer at Den Oever, Kornwerderzand, Lemmer and Ketelhaven; chloride inside both sluice complexes.

The canal is surveyed by Rijkswaterstaat too. What moves their water and their salt is not live:
- **The North Sea Canal**: its level is held at about NAP -0.4 m by the pumping station and sluices at IJmuiden, and its salt comes in through the IJmuiden locks. Neither the pumped or sluiced flows nor the lockings are published live. The Amsterdam-Rhine Canal's flow at Weesp is, but it is one of several inflows.
- **The IJsselmeer**: it drains through the Afsluitdijk's sluices at Den Oever and Kornwerderzand. Rijkswaterstaat's catalogue lists their discharges, but neither gave readings (20-27 Nov 2026), and the target levels they are run to are not published as data. Of the lake's inflows only the IJssel's is gauged; Friesland's pumping and the Markermeer's exchange are not.

A model of either would be driven by guessed flows, so neither is built.

## Cost

A fortnight of levels, 4608 steps of 5 minutes, takes 2.4 s of CPU with the Western Scheldt (2.0-2.1 s after #153, 1.7-1.8 s before it). With chloride, 21 days take 14-16 s (11-12 s before #153). The hourly cycle's run, 23 days with chloride, takes 16.6 s of CPU in 70 MB (16.0 s after #153, 13.7 s before). Measured in WSL fdmr-dev; the runner's cores are slower.
