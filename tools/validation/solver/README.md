# Our own solver against DWR's HYDRO (#118)

`match_dsm2.py` reads a finished HYDRO run (`fdmr_plugins.dsm2.network`) and runs our own 1D network solver (`fdmr_math::saint_venant`) on the same Delta, days and forcing:
- DWR's channels, with sections at HYDRO's own virtual cross-sections;
- DWR's reservoirs as pools, with DWR's opening coefficients;
- Martinez's level and every external flow, as HYDRO applied them;
- HYDRO's state at the window's start.

Gates are replayed, not operated. Each carries the flow HYDRO computed through it, because DWR's operating rules (87 of them, in DSM2's own rule language) are not yet our own. The comparison then tests our channels, junctions and pools against HYDRO's, like for like.

```sh
cd python && python ../tools/validation/solver/match_dsm2.py RUN_DIR 2023-08-01 14 --json out.json
```

## 28 November 2026: the Suisun gates experiment's run, 1 to 15 August 2023

482 nodes, 551 channels, 2,753 points, 9 pools and 21 gates replayed, 5-minute steps, theta 0.6 (HYDRO's own). Our solver ran the 14 days in 30 s. HYDRO takes about 12 s for 14 days.

| Measure | Result |
|---|---|
| Level, RMS difference at every channel end | median 1 mm, 90th percentile 4 mm, worst 8 cm (channels 455, 456 and 482, in Suisun Marsh) |
| Flow, RMS difference as a share of the channel's tidal spread | median 1.6%, 90th percentile 2.8%, worst 16% (channels 271 and 272) |
| Pools' levels, RMS difference | 0.1 to 0.2 cm for the flooded islands and Discovery Bay; 1.0 to 3.5 cm for Decker Island, Tule Red and Yolo Flyway (gated) |

Net flow over the 14 days at the gauged channels, ours against HYDRO's, m³/s:

| Channel | Ours | HYDRO |
|---|---|---|
| Sacramento R at Rio Vista (430) | 274.2 | 274.1 |
| San Joaquin R at Jersey Point (83) | 31.9 | 32.4 |
| Threemile Slough (310) | −75.9 | −76.2 |
| Dutch Slough (274) | −3.4 | −3.6 |
| Old R at Bacon Island (106) | −125.5 | −127.0 |
| Middle R (144) | −94.4 | −91.2 |
| Old R near Byron (90) | −150.6 | −150.8 |
| Grant Line Canal (213) | 49.2 | 49.2 |
| Sacramento R below Walnut Grove (422) | 187.3 | 187.3 |
| Sacramento R below Georgiana Sl (423) | 110.6 | 110.6 |

**What remains before it can replace HYDRO:**
- **Gates and DWR's operating rules as our own.** Today they are replayed.
- **Speed.** About 2.5 times HYDRO's time.
- **The worst channels.** Explain the Suisun Marsh channels' 8 cm and the 16% at channels 271 and 272.
