# Our own solver against DWR's HYDRO (#118)

`match_dsm2.py` reads a finished HYDRO run (`fdmr_plugins.dsm2.network`) and runs our own 1D network solver (`fdmr_math::saint_venant`) on the same Delta, days and forcing:
- DWR's channels, with sections at HYDRO's own virtual cross-sections;
- DWR's reservoirs as pools, with DWR's opening coefficients;
- Martinez's level and every external flow, as HYDRO applied them;
- HYDRO's state at the window's start.

By default gates are replayed: each carries the flow HYDRO computed through it, so the comparison tests our channels, junctions and pools against HYDRO's, like for like. With `--operate-gates` (#120) our solver operates DWR's gates itself, by DSM2's device laws and DWR's 87 operating rules on its own water (see 29 November 2026, below).

```sh
cd python && python ../tools/validation/solver/match_dsm2.py RUN_DIR 2023-08-01 14 --json out.json
cd python && python ../tools/validation/solver/match_dsm2.py RUN_DIR 2023-08-15 14 --operate-gates --json out.json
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
- **Gates and DWR's operating rules as our own.** Here they are replayed. They are operated since 29 November 2026 (below).
- **Speed.** About 2.5 times HYDRO's time.
- **The worst channels.** Explain the Suisun Marsh channels' 8 cm and the 16% at channels 271 and 272.

## 28 November 2026: #115, openings that face the current (`openings_115.py`)

**The test.** Does the velocity head of channel flow aimed into a flooded island's openings make the islands pass the flood and the ebb unequally, enough to reverse the circulation round Franks Tract (#41)?
- **The law.** `fdmr_math::saint_venant::Facing` adds that head to the node's level in the orifice law.
- **The geometry.** Each opening's facing channels are measured from the published network geometry: the direction into the pool's mapped water against each channel's arriving direction. Nothing is fitted.
- **13 facings set,** at Franks Tract, Liberty, Discovery Bay and Clifton Court. Mildred and Little Franks Tract have no mapped water, so they get none.
- **The window.** The 2021 barrier experiment's run, 1 July for 80 days, with the barrier closed. Our solver ran with DWR's symmetric openings, and again with facing openings. Measured flows are edi.1162.2.

**Mean daily net flow, m³/s:**

| Station | Days | Measured | HYDRO | Ours, DWR's openings | Ours, facing |
|---|---|---|---|---|---|
| Old River at the San Joaquin | 69 | −13.2 | −59.3 | −57.8 | −57.9 |
| Old River at Quimby Island | 73 | −6.6 | −31.1 | −29.9 | −29.9 |
| Holland Cut | 73 | 8.9 | −11.9 | −11.4 | −11.4 |
| Fisherman's Cut | 76 | −16.5 | −10.9 | −11.0 | −11.1 |
| Dutch Slough | 67 | −5.5 | 1.3 | 1.3 | 1.4 |

**What it says.**
- **The openings' velocity head is not the cause.** It moves the net flows by at most 0.1 m³/s. The channels at the openings run at velocity heads of a centimetre or two, which is small beside the tide's level differences across them.
- **Our solver agrees with HYDRO.** With DWR's own openings it reproduces HYDRO within about 1.5 m³/s at every station, standing misfits included.
- **What is left for #41.** The circulation inside the tract: a jet entering, a sink drawing out. A well-mixed pool cannot represent that, so the tract needs to be a 2D block (2.0).
- **Not converged after 80 days.** The run failed to converge 83 days in (#120).

## 28 November 2026: #121, Franks Tract as a 2D flooded block (`openings_115.py --flooded`)

**The test.** Is the circulation inside Franks Tract the cause of #41: a jet entering through one opening, a sink drawing out at the others? A fully mixed pool cannot make that. A 2D block can.
- **The block.** `fdmr_math::shallow2d`, depth-averaged shallow water on a C-grid (ref:arakawa1977), joined to the network at DWR's seven openings (`fdmr_math::saint_venant::Flooded`). The network sees only the breaches' flows. The water it passes is the water the basin receives, exactly.
- **Its bed.** DWR NCRO's 2018 single-beam survey of the tract (ref:dwr2018franks), 714,639 soundings in 50 m bins (`bathymetry.py`). A cell is water where it was sounded: 1,359 cells of 100 m, 13.6 km², against 12.9 in DWR's table.
- **Its openings.** Each is one 100 m cell wide on the tract's edge nearest its node, from DWR's coefficient over a mean depth. Manning's n is 0.025, from DWR's channels at the openings. No wind. Nothing is fitted.
- **The window.** As for #115: the 2021 barrier run, 1 July for 80 days.

**Mean daily net flow, m³/s:**

| Station | Measured | HYDRO | Ours, DWR's pool | Ours, 2D (DWR's area table) | Ours, 2D (2018 soundings) |
|---|---|---|---|---|---|
| Old River at the San Joaquin | −13.2 | −59.3 | −57.8 | −60.4 | −60.9 |
| Old River at Quimby Island | −6.6 | −31.1 | −29.9 | −30.8 | −31.0 |
| Holland Cut | 8.9 | −11.9 | −11.4 | −14.0 | −13.4 |
| Fisherman's Cut | −16.5 | −10.9 | −11.0 | −10.1 | −10.5 |
| Dutch Slough | −5.5 | 1.3 | 1.3 | 1.3 | 1.8 |

The middle 2D run laid its bed out from DWR's area table, deepest farthest from shore, over the mapped water (18.6 km²: the map's outline widened by a cell's reach).

**What it says.**
- **The circulation inside the tract is not the cause either.** The tract in 2D moves the net flows by 1–3 m³/s against gaps of 20–47, and at Holland Cut the wrong way. That holds whether its bed is measured or laid out, and with its area right or 40% too large.
- **#41 is not in Franks Tract.** Its openings (#115), its internal currents and its depths have all now been tested. The misfit is the same in HYDRO and in our solver. It sits in what they share: the channel network and DWR's inputs.

**Also found: DWR's tract holds twice the water that was measured.**
- **The numbers.** Integrated as DSM2 does, DWR's area-against-level table holds 35.7 Mm³ at 0 m NAVD88. The survey holds 18.5 Mm³ (1.9 times less), and 24.8 against 42.0 at +0.5 m.
- **Why.** The areas agree at every tidal level, within 2%. But the table has no point between −5 m (15 acres) and −1 m (2,864 acres), and a straight line across that gap fills in water that isn't there. The survey has only 0.5 km² of the tract below −2 m.
- **What it touches.** It does not change the tidal prism, so it does not change the net flows. It does change how much water a fully mixed tract mixes salt into, which bears on #42. Filed as #123.

**Caveats.**
- **The openings' widths** use the mean depth from DWR's table (3.3 m). The survey's mean depth is about 2 m, which would make the openings 1.6 times wider.
- **The advection** is first-order upwind, which damps a jet. At 50 m cells (13.0 km² of water; the survey's 50 m bins fall unevenly on the finer grid, so 1,548 cells take their nearest sounded neighbour's bed), the flows are much the same: Old River at the San Joaquin −62.7, Old River at Quimby Island −32.4, Holland Cut −14.4, Fisherman's Cut −10.1, Dutch Slough 1.7. Resolution is not hiding the circulation.

## 29 November 2026: #41, a finer grid in space and time (`resolution_41.py`)

**Why.** Sridharan et al. (2018, appendix C, ref:sridharan2018dsm2) found two things about DSM2's grid:
- **The problem.** Its points are too far apart for the waves made between junctions. So it needs a time weighting of 0.6 to stay steady, and it resolves weakly nonlinear effects poorly. Tidal residual flows are one such effect.
- **Their suggestion.** About 200 m and 20 s.

Our solver runs on HYDRO's own points, step and weighting: 2,753 points about 750 m apart, 300 s, θ = 0.6. It misses the circulation round Franks Tract just as HYDRO does.

**What was run.** `network.refine` is model-wide:
- every channel gets points at most a set distance apart, each a section mixed from HYDRO's two nearest;
- each step is cut into substeps, with the forcing drawn linearly between records;
- θ is set.

The window is the 2021 barrier run, 1–30 July 2021, from HYDRO's state and forcing. Net flow, m³/s, over the 26 days with measurements:

| Station | Measured | HYDRO | Ours | θ 0.55 | 60 s, θ 0.55 | 200 m, 60 s, θ 0.55 |
|---|---|---|---|---|---|---|
| Holland Cut | +13.0 | −8.9 | −8.4 | −8.4 | −8.4 | −8.4 |
| Old River at the San Joaquin | −14.7 | −57.8 | −56.2 | −56.3 | −56.3 | −56.7 |
| Old River at Quimby Island | −3.4 | −29.5 | −28.3 | −28.3 | −28.3 | −28.7 |
| Fisherman's Cut | −16.4 | −12.0 | −12.0 | −12.1 | −12.1 | −12.1 |
| Dutch Slough | −3.9 | +1.5 | +1.6 | +1.6 | +1.6 | +1.7 |

The finest setting, 200 m, 20 s and θ 0.52 (7,326 points), stopped converging at step 187, which stays on #120's list.

**What it shows.** Time weighting, time step and spacing move these net flows by under 1 m³/s. The misfit is not in DSM2's numerics. Ruled out so far:
- the openings' in/out ratio (#115);
- the circulation inside the tract (#121);
- the basins' volume (#123);
- resolution (here).

**The geometry.** DWR's input set already carries DSM2 v8.3's rebuilt cross-sections: the channel table's DX column, made with CSDP from the 2 m DEM and post-2009 surveys (Tom et al. 2023, ref:tom2023csdp). Tom et al. report net-flow skill at Old River at Bacon Island, but not at the gauges round Franks Tract.

## 29 November 2026: #121, Franks Tract's breaches sized from the measured depth

**Why.** The 2D trial above sized each opening as DWR's coefficient over the basin's mean depth from DWR's table, 3.3 m. Now each opening's width is that coefficient over the sounded water's mean depth at 0.5 m, within 300 m of its node (`network.BREACH_REACH`):
- the depths are 1.6, 0.9, 1.7, 1.5, 1.6 and 2.6 m;
- one opening has no soundings near it and takes the survey's mean, 2.0 m;
- the openings come out 1–2 cells wide at 100 m, where before they were 1.

**The window.** The 2021 barrier window, 80 days from 1 July 2021. Net flow, m³/s:

| Station | Measured | HYDRO | Ours, DWR's pool | 2D, before | 2D, measured breaches |
|---|---|---|---|---|---|
| Dutch Slough at Jersey Island | −5.5 | +1.3 | +1.3 | +1.4 | +1.8 |
| Holland Cut | +8.9 | −11.9 | −11.4 | −14.2 | −13.0 |
| Old River at the San Joaquin | −13.2 | −59.3 | −57.8 | −59.6 | −60.2 |
| Old River at Quimby Island | −6.6 | −31.1 | −29.9 | −29.4 | −30.6 |
| Fisherman's Cut | −16.5 | −10.9 | −11.0 | −10.4 | −10.7 |

**What it shows.** Wider, measured breaches move the gauges by about 1 m³/s. That was the last hypothesis for #41 that a run could test. #41 and #42 are closed as known misfits, shown on the experiments page.

## 29 November 2026: #120, DWR's QUAL on our flows (`qual_on_ours.py`)

**What was built.** `fdmr_plugins.dsm2.tidefile` writes a tidefile in DSM2's format from our solver, so that DWR's QUAL (and GTM) run on our flows. Its docstring says what QUAL and GTM read, from DSM2 v8.5.1's source (ref:dsm2):
- **Copied unchanged:** HYDRO's input tables and geometry.
- **Replaced by ours:** each channel end's level, flow and area, each channel's water, the pools' levels and flows, the external flows, and the computational points' levels and flows.
- **Weighted as HYDRO's are:** the flows are weighted theta at a step's end and 1 − theta at its start. On that weighting each channel's water changes by exactly its end flows (in our tidefile, to 1.5 × 10⁻⁷ of the channel's water at any step).

**The window.** The Suisun gates experiment's run, 1–15 August 2023, gates replayed. Three QUAL runs from QUAL's start, 2 December 2022, each on one tidefile:
- **base:** HYDRO's tidefile;
- **identity:** HYDRO's records to 1 August, then HYDRO's own records over the window, read and written again by the writer;
- **ours:** HYDRO's records to 1 August, then our solver's (network.read and simulate, as `match_dsm2.py` runs them).

So QUAL enters the window with the same salt in every run, and only the window's flows differ.

**The identity test.** The identity run's EC equals the base run's exactly (0 µS/cm) at all 179 of DWR's EC output stations, every 15 minutes.

**The real test.** EC at DWR's stations, ours less HYDRO's, over the 14 days (1,343 values of 15 minutes each), µS/cm:

| Station | Mean EC, HYDRO | Mean difference | Mean of the size of the difference | Largest |
|---|---|---|---|---|
| MRZ, Martinez | 20,240 | +2.7 | 36.0 | 2,341 |
| BENBR, Benicia Bridge | 17,886 | −5.4 | 64.5 | 1,799 |
| PCT, Port Chicago | 12,446 | −27.6 | 32.5 | 228 |
| MAL, Mallard Island | 6,712 | −5.2 | 10.2 | 150 |
| CLL, Collinsville | 3,638 | −3.9 | 6.9 | 133 |
| ANC, Antioch | 2,363 | +2.0 | 12.3 | 122 |
| EMM, Emmaton | 742 | −3.2 | 5.7 | 100 |
| JER, Jersey Point | 481 | +0.4 | 1.3 | 54 |
| RSL, Rock Slough | 220 | 0.0 | 0.1 | 1 |
| CLC, Clifton Court | 195 | −0.1 | 0.3 | 51 |
| BAC, Old River at Bacon Island | 190 | +0.3 | 0.3 | 1 |
| BDL (Suisun Marsh) | 7,138 | −3.1 | 20.2 | 76 |
| GZB (Suisun Marsh) | 10,956 | +18.9 | 24.4 | 117 |
| HUN (Suisun Marsh) | 10,363 | +5.1 | 10.0 | 619 |
| VOL (Suisun Marsh) | 4,952 | −32.8 | 55.4 | 362 |
| TEA (Suisun Marsh, the worst mean) | 5,308 | −55.6 | 89.1 | 589 |

Over all 179 stations:
- **The mean of the size of the difference** is a median 0.2% of the station's mean EC, 0.7% at the 90th percentile, 89 µS/cm at the most.
- **The mean difference** is −56 to +19 µS/cm.
- **The largest single differences** are single 15-minute values on steep tidal fronts, where EC changes by thousands in a step. At Martinez, HYDRO's EC went from 23,006 to 27,336 in the value that differs by 2,341, so a front a few minutes earlier or later explains it. At the 11 stations checked value by value, 0 to 11 of the 1,343 values differ by more than a tenth of the station's mean EC (11 at FMB, in Suisun Marsh).
- **Suisun Marsh carries the largest mean differences.** That is where our levels differ most from HYDRO's (8 cm, above).

**QUAL's own check of the tidefile's water budget** (each channel's water against its integrated end flows over the whole run): base and identity 0.018% at the worst channel; ours 3.7%, at channel 458. That is the switch on 1 August, not the window:
- At the window's start our solver's points take levels drawn linearly between HYDRO's channel ends (network.read).
- So each channel's water there differs from HYDRO's: under 10⁻⁷ at the median channel, 3.6% at channel 458.
- Run live, our solver carries its own state throughout, and there is no switch.

**Also found: channel 458's sections hold water HYDRO's do not.**
- **The numbers.** At the window's start, our end areas at HYDRO's own levels are HYDRO's to 4 × 10⁻⁸ at the median channel end. At channel 458's upstream end ours is 7.3% larger.
- **Why.** DWR's virtual cross-section there gives a width of 101 ft at −3.5 ft but no area below it, down to −9.5 ft. Our sections integrate the width, and so they find 28 m² that HYDRO's table does not have.
- **Elsewhere.** Only channel 821 (1.6%) is like it.
- **What it touches.** Channel 458 is in Suisun Marsh, beside the 8 cm channels (455, 456 and 482). It goes on #120's list for the worst channels.

**Speed.** Our solver ran the 14 days in 34 s with every channel's state kept. Writing a tidefile with HYDRO's records ahead of ours took 15 s. QUAL took 78–88 s for each run.

**What remains for going live on this tidefile:**
- **GTM is untested on it.** The writer writes everything GTM reads (the values at HYDRO's computational points), but GTM takes one tidefile over its whole run, so testing it needs our solver over GTM's whole run.
- **QUAL cannot chain tidefiles.** Its TIDEFILE table is keyed by start and sorted as text, so "prev" comes before "runtime" and is refused. A tidefile whose first records are HYDRO's carries the switch instead (`tidefile.write(..., keep_before=True)`).
- **Memory.** Every channel's state comes back from the binding as Python lists, about 36 million numbers over 14 days. A longer live run needs it in pieces.
- **The gates are replayed.** The writer does not depend on how gate flows arise: a gated channel end's flow is the gate's.

```sh
cd python && flock -w 3000 /srv/fdmr-data/.experiment.lock nice -n 15 \
  python ../tools/validation/solver/qual_on_ours.py RUN_DIR 2023-08-01 14 --work WORK --json out.json
```

## 29 November 2026: #120, DWR's gates operated by our solver (`match_dsm2.py --operate-gates`)

**What changed.** Our solver no longer replays HYDRO's gate flows. It operates DWR's 26 gates itself, on its own water.
- **The laws.** `fdmr_math::saint_venant::Gate` (and a pool's gated `Opening`) passes each device's flow by DSM2's own laws (v8.5.1 `hydrolib/gate_calc.f90`, ref:dsm2). The flow is `C n f sqrt(2g) A sqrt(h)`:
  - a weir's area is its width times the depth over its crest, up to its height;
  - a pipe's area is the wetted part of its circle;
  - the head is the levels' difference when drowned, the depth over the crest in free fall;
  - each direction has its own coefficient `C` and operating fraction `f`; `n` is the number of duplicates.
  The values are DWR's GATE_WEIR_DEVICE and GATE_PIPE_DEVICE tables, read from the tidefile. A gate taken out joins its two nodes at one level.
- **The rules.** `fdmr_plugins.dsm2.oprule` reads DSM2's rule language and runs it as DSM2's oprule library does:
  - a rule starts when its trigger turns true;
  - one that conflicts with a running rule on the same device is put off;
  - ramps are linear;
  - when done, a gate's operation, width, crest, height and count, and a flow, keep following the target expression; a coefficient and an installation keep the value last set;
  - triggers are tested after each step, on the new water, and act from the next step.
- **The rules' series.** The 33 OPRULE_TIME_SERIES are read from DWR's DSS files as HYDRO reads them: a gate series holds its last value; a period average holds over its period.
- **All 87 rules are interpreted**, none rewritten. They are:
  - the False River (6), Grant Line (5), Middle River (4), Old River at Tracy (5) and head of Old River (11) barriers' installs, crests, widths and culverts;
  - Clifton Court's gates (5), its coefficient formula among them;
  - the Delta Cross Channel (1);
  - the Montezuma Slough gates (10), with 5 named expressions for their tidal operation;
  - island water use at nodes 151 and 152, switched by stage (8);
  - the dated restoration-area weirs at Decker Island, Lindsey Slough, Tule Red and Yolo Flyway (28, ramped over 2 hours);
  - Sandmound, Tom Paine and Morrow (4).
  Language no DWR rule uses (PREDICT, ACCUMULATE, PID, LOOKUP, lagged values) is refused, not guessed.
- **The start.** The rules carry state, so they are run from HYDRO's own start to the window's on HYDRO's own water (its instantaneous record at every computational point). At the window's start they stand as HYDRO's did.

**Check 1: the laws and rules alone, on HYDRO's water.** At every step each device's settings, as our rules made them, and HYDRO's two levels go into our law. RMS difference against the device flow HYDRO recorded, % of its RMS flow (cfs):

| Device | 15–29 Aug 2023 | 25 May–15 Jun 2021 |
|---|---|---|
| False River barrier (built 1 June 2021, crest rising by the hour) | – | 0.03% of 18,348 |
| Clifton Court gates | 0.02% of 7,880 | 0.02% of 1,221 |
| Delta Cross Channel | 0.07% of 5,098 | 0.21% of 1,134 |
| Montezuma Slough radial gates (tidal) | 0.83% of 3,240 | 0.17% of 3,240 |
| Montezuma Slough boat lock | 0.60% of 887 | 0.60% of 568 |
| Middle River barrier | 0.90% of 647 | 0.93% of 609 |
| Grant Line barrier | – | 0.53% of 899 |
| Old River at Tracy barrier | 0.61% of 288 | 0.52% of 287 |
| Tule Red weirs (berm, channel) | 0.28%, 0.54% of 1,448, 1,218 | 1.22%, 0.78% of 1,230, 1,237 |
| Every other device | 0.02–4.98% of 27–428 | 0.03–3.24% of 25–1,612 |

The largest shares are small culverts near slack water, where HYDRO's own iteration tolerance (0.0008 ft) is a sizeable part of the head.

**Check 2: our solver operating the gates, against HYDRO.** Our own water drives the rules, from HYDRO's state at the window's start; everything else as before. Operated, against replayed on the same window:

| Measure | 15–29 Aug 2023, operated | replayed | 25 May–15 Jun 2021, operated | replayed |
|---|---|---|---|---|
| Level, RMS at every channel end: median, 90th pct | 1 mm, 2 mm | 1 mm, 4 mm | 1 mm, 2 mm | 1 mm, 3 mm |
| Flow, RMS over tidal spread: median, 90th pct | 1.8%, 3.3% | 1.6%, 2.9% | 1.8%, 2.8% | 1.6%, 2.7% |
| Worst channel, flow | 185 (83%) | 271, 272 (15%) | 185 (89%) | 146 (15%) |
| Run time | 52 s | 32 s | 71 s | 59 s |

Net flow over the window, ours against HYDRO's, m³/s:

| Channel | 2023, ours | HYDRO | 2021, ours | HYDRO |
|---|---|---|---|---|
| Sacramento R at Rio Vista (430) | 269.8 | 269.5 | 101.8 | 101.7 |
| San Joaquin R at Jersey Point (83) | 34.5 | 35.0 | 35.6 | 35.9 |
| Threemile Slough (310) | −72.2 | −72.4 | −37.4 | −37.6 |
| Dutch Slough (274) | −2.7 | −2.7 | −1.5 | −1.6 |
| Old R at Bacon Island (106) | −122.5 | −123.9 | −26.4 | −27.7 |
| Middle R (144) | −93.8 | −90.7 | −28.3 | −25.8 |
| Old R near Byron (90) | −150.1 | −150.2 | −19.4 | −19.5 |
| Grant Line Canal (213) | 56.8 | 56.8 | 2.0 | 2.0 |
| Sacramento R below Walnut Grove (422) | 182.4 | 182.3 | 111.3 | 111.4 |
| Sacramento R below Georgiana Sl (423) | 109.3 | 109.2 | 60.0 | 60.0 |
| False River, at its barrier (279) | 30.4 | 29.4 | 33.7 | 33.2 |
| Montezuma Slough, at its gates (512) | 55.3 | 55.3 | 18.8 | 18.8 |
| Delta Cross Channel (365) | 123.2 | 123.4 | | |

At every gated channel the flow's RMS difference is 0.4–6.4% of its tidal spread (the most at Goodyear Slough and the Roaring River intake, 4–8%), its level is within 5 mm, and its net flow within 1.0 m³/s of HYDRO's.

**The Montezuma Slough gates' tidal operation.** The rules open the radial gates on the head across them and shut them when the flow turns. Run on our water and on HYDRO's:

| | Openings, ours | HYDRO | Share of time open, ours | HYDRO | Steps set differently |
|---|---|---|---|---|---|
| 15–29 Aug 2023 (tidal from 15 Aug) | 27 | 27 | 53.4% | 53.3% | 5 of 4,032 |
| 25 May–15 Jun 2021 | 15 | 15 | 83.9% | 84.0% | 3 of 6,048 |

**What it shows.**
- **DWR's gates can be ours.** Operated by DWR's own laws and rules on our own water, the Delta matches HYDRO as closely as with HYDRO's gate flows replayed. The gauged net flows are the replayed run's within 0.2 m³/s.
- **Channel 185 is the one exception, and it is DWR's rule, not the solver.** Island water use at nodes 151 and 152 switches off when channel 185 falls to 2.0 ft and on above 2.2 ft. Switching on 73 cfs draws the channel below 2.0 ft within a step, which switches it off again. In HYDRO itself it flips 1,379 times in 14 days, every 5 to 15 minutes. On either model's water that limit cycle cannot be matched step for step. Its mean can: −37.7 cfs ours against −37.9 HYDRO (2023), and −37.6 against −37.8 (2021).
- **Clifton Court's coefficient formula is set once.** DSM2 does not take a gate's coefficient from a data source, and a TRUE trigger fires once. So DWR's formula, which reads the stage, is evaluated at the first step of a run and held. That is what HYDRO does, and so do we. A live run would take it from its own start.
- **Flows from outside are weighted in time.** HYDRO weights them as its scheme does (theta at the new time). Its `qext flow` record is that weighted flow; `inst qext flow` is the instantaneous one. A rule's flow is handed to our solver weighted the same way.
- **Gate laws in Newton's method.** With the law in its squared form, a gate reopened from no flow against a head stepped far past its flow. This happened at Clifton Court's reopening at 00:15 on 25 Aug 2023, after the pumps had drawn the forebay down. A channel went dry in the iteration. The law's slope is now taken at the larger of the device's flow and its law's flow. The converged flow is unchanged.
- **Speed.** Rules and settings cost about 5 ms a step, in Python.

**The Suisun gates' 2018 run, 6–16 August 2018 (tidal operation).** Operated, the median level is within 1 mm and the median flow within 1.9% of its tidal spread (replayed: 1.6%). The gauged net flows are the replayed run's within 0.1 m³/s. The Montezuma Slough gates open 19 times in both, 56% of the time in both, with 1 step of 2,880 set differently. Their flow is within 2.9% of its spread, and their net flow is 58.5 m³/s in both. The worst channel is 185 again (island water use: −32.3 cfs mean, against −32.5).

**Not converging, either way (for #120's convergence work).**
- **1 July 2021, 85 days.** Operated, our solver stops at step 24,009, the step where the replayed run stopped (Newton's last change 1.4 cm after 40 iterations). A sharp step in a replayed gate's flow is not the cause.
- **The 2018 run** stops at step 887 of a window from 2 August (5 August, 01:55) and at step 3,170 of one from 6 August (17 August, 00:10). It stops at the same step whether gates are operated or replayed.

## 29 November 2026: #120, our solver beside HYDRO in every live Delta cycle (`fdmr_runner.shadow`)

**What was built.** HYDRO stays the published model (switching it off is #126). After each live Delta cycle's DSM2 run is published, `runner/schedule/cycle.sh` runs the shadow as a step of its own:
- **Our solver** runs the run's last `[shadow] days` (dsm2.toml: 14 when built, the forecast; 21 since, below), from HYDRO's state at the window's start, with DWR's 26 gates operated by DWR's 87 rules (`operate.py`, run up to the window on HYDRO's water).
- **A tidefile** with HYDRO's records before the window and ours in it (`tidefile.write(..., keep_before=True)`), and DWR's salinity QUAL on it, in the run's folder (`shadow/qual`).
- **The comparison** at every check the cycle makes (8 flow, 11 net-flow and 5 EC checks) and at every channel end, written to `shadow.json` beside the published reach (docs/format.md) and laid out on check.html (section 7). Both models are read the same way: flows from each tidefile, EC from each QUAL run's station output.
- **It never breaks the cycle.** A failure is caught and written to shadow.json, and the step is recorded as failed in `cycle_steps`, so in the cycle's problems; the cycle's own status is untouched, and a 15-minute `timeout` stops a hang. The published run waits on nothing: the shadow starts after the Delta's, canals' and Bay's steps. The nightly hindcast is not shadowed.
- **Memory.** The channels' state is gathered step by step into one float32 array (`SaintVenant.points`, `operate.simulate(..., points=True)`), about 115 MB for 14 days, in place of 36 million Python numbers.

**The end-to-end test, once on CT 705** (29 Nov 2026, 07:53 UTC): `fdmr_runner.delta` from a scratch copy, on a read-only snapshot of the live store, into scratch work and publish folders, then the shadow, each timed by `fdmr_runner.stepstat` as cycle.sh times them; under the experiment lock, niced. The window: 28 Nov 08:00 to 12 Dec 08:00 UTC, 4,032 steps of 5 minutes.

| Step | Time |
|---|---|
| The Delta's run (HYDRO 113 s, then QUAL, temperature and GTM side by side 172 s, publish) | 311 s, largest process 748 MB |
| **The shadow, whole** | **73 s**, its process at most 838 MB |
| DWR's rules run up to the window on HYDRO's water (120 days) | 8 s |
| Our solver, 14 days, gates operated | 27 s |
| The tidefile (1.5 GB) | 2 s |
| QUAL, salinity, the run's whole 134 days | 35 s |
| The comparison | 2 s |

**Memory.** The container's memory in use (`free`, every 5 s, with another agent's 1.2 GB job running) went from 1.5 GB before the shadow to 2.35 GB at most; at least 5.8 GB stayed available. The shadow runs after the DSM2 programs have finished, so its 0.85 GB comes on top of nothing else of the cycle's.

**Every channel end** (1,102), ours against HYDRO's:

| Measure | Median | 90th percentile | Largest |
|---|---|---|---|
| Level, RMS difference | 0.8 mm | 1.5 mm | 6.6 cm (channel 455, Suisun Marsh) |
| Flow, RMS difference over HYDRO's tidal spread | 1.7% | 2.6% | 13.9% (channel 146) |

**At the cycle's checks** (m³/s; EC µS/cm), ours less HYDRO's over the window. Net: the mean after Godin's filter.

| Check | Kind | HYDRO mean | Ours mean | Mean difference | RMS difference | HYDRO net | Ours net |
|---|---|---|---|---|---|---|---|
| Sacramento R at Rio Vista (RSAC101) | flow | 223.2 | 223.2 | +0.03 | 4.67 | 218.0 | 218.1 |
| San Joaquin R at Jersey Point (RSAN018) | flow | −10.3 | −10.8 | −0.46 | 6.59 | −24.6 | −25.0 |
| Sacramento R above the Delta Cross Channel (421) | flow | 185.6 | 185.6 | −0.07 | 0.30 | 188.2 | 188.1 |
| Delta Cross Channel (365, closed) | flow | 0.01 | 0.01 | 0.00 | 0.02 | 0.0 | 0.0 |
| Georgiana Slough (366) | flow | 76.3 | 76.2 | −0.04 | 0.21 | 77.1 | 77.1 |
| Sacramento R below Georgiana Slough (423) | flow | 108.9 | 108.9 | −0.03 | 0.37 | 110.6 | 110.5 |
| Sutter Slough (379) | flow | 64.7 | 64.9 | +0.15 | 0.29 | 66.1 | 66.3 |
| Steamboat Slough (383) | flow | 53.3 | 53.2 | −0.07 | 0.17 | 54.3 | 54.2 |
| Old River at Bacon Island (106) | net | −90.8 | −89.4 | +1.36 | 1.81 | −92.8 | −91.5 |
| Middle River (144) | net | −67.8 | −70.9 | −3.10 | 3.74 | −68.8 | −71.9 |
| Old River near Byron (90) | net | −106.1 | −106.0 | +0.09 | 0.87 | −107.7 | −107.7 |
| Old River near the Delta-Mendota Canal (79) | net | 3.0 | 3.0 | +0.03 | 0.24 | 2.8 | 2.8 |
| Grant Line Canal (213) | net | 27.1 | 27.0 | −0.07 | 0.39 | 26.4 | 26.4 |
| Dutch Slough (274) | net | −4.3 | −4.3 | +0.02 | 0.46 | −5.0 | −5.0 |
| San Joaquin River at Jersey Point (83) | net | −10.3 | −10.7 | −0.45 | 6.59 | −24.5 | −25.0 |
| Threemile Slough (310) | net | −85.0 | −84.6 | +0.31 | 2.96 | −90.2 | −89.8 |
| Sacramento River at Rio Vista (430) | net | 223.2 | 223.2 | +0.04 | 4.69 | 218.1 | 218.2 |
| Sacramento River below Walnut Grove (422) | net | 185.4 | 185.3 | −0.07 | 0.33 | 187.9 | 187.8 |
| Sacramento River below Georgiana Slough (423) | net | 108.9 | 108.9 | −0.03 | 0.37 | 110.6 | 110.5 |
| Port Chicago (RSAC064) | EC | 17,914 | 17,878 | −35.5 | 51.0 | | |
| Collinsville (RSAC081) | EC | 7,122 | 7,111 | −11.3 | 27.1 | | |
| Emmaton (RSAC092) | EC | 1,935 | 1,929 | −6.2 | 27.0 | | |
| Antioch (RSAN007) | EC | 5,239 | 5,238 | −0.8 | 36.4 | | |
| Jersey Point (RSAN018) | EC | 1,552 | 1,551 | −0.6 | 10.2 | | |

**What it shows.**
- **On a live run, with gates operated, our solver is HYDRO's to 1 mm of level and 2% of tidal flow at the median channel end,** as on the 2021 and 2023 windows above. The gauged net flows are within 0.45 m³/s of HYDRO's, except at Old and Middle rivers.
- **Middle River carries 3.1 m³/s (4.6%) more toward the pumps, and Old River at Bacon Island 1.4 m³/s less.** Together they are HYDRO's within 1.7 m³/s. The 2023 window split them the same way (Middle R −93.8 against −90.7, Old R −122.5 against −123.9), so it is a standing difference in how the two models divide the pumps' pull there, for #120's list.
- **EC's mean is HYDRO's within 0.35% at all five stations** (−36 to −1 µS/cm).
- **QUAL's own water-budget check of the tidefile** gives 7.4% at channel 458 (on HYDRO's own tidefile, 0.003% at the worst channel). That is the switch at the window's start, where our points take levels drawn between HYDRO's channel ends, and channel 458's sections hold water HYDRO's do not (above).
- **The window is the forecast alone** (the run looks 14 days ahead), so its inputs are forecast or held. A longer `days` would take in measured days too; time and memory grow with it, and at 73 s and 0.84 GB there is room.
- **Since then, 21 days** (dsm2.toml `[shadow] days`): the week of measured inputs before the forecast, and the forecast. In the 29 Nov 12:20 UTC Delta cycle the shadow step took 98 s, at most 1.14 GB (`cycle_steps`).

```sh
python -m fdmr_runner.shadow regions/sf-bay-delta RUNS_DIR PUBLISHED_DIR/latest   # as cycle.sh runs it
```

## 29 November 2026: #121, wind and weed in Franks Tract (`openings_115.py --wind`, `--vegetation`)

**The test.** Does a measured wind, or the drag of the tract's mapped weed, move the net flows round Franks Tract? The 2D block above already holds both terms, wind stress (ref:wu1982wind) and vegetation drag by type and cover. They now get sourced values.

**The wind.**
- **Stockton airport.** The nearest station already in the store is Stockton airport's ASOS (GHCNh USW00023237, ref:ghcnh), 37 km east-southeast of the tract.
  - Its readings, speed and the bearing the wind blows from, are averaged as vectors each hour. 1,742 of the window's 1,920 hours have a reading, and the rest are bridged.
  - The block takes the hourly wind at each step's middle, the same over the whole tract.
  - Over the window the mean speed is 3.5 m/s, and the mean wind is from 308°.
- **Its height.** Federal standards site wind sensors at 10 m. ASOS sensors are typically at 33 or 27 ft, by site (ref:noaa1998asos, section 3.2). Stockton's own height is not published, so it is taken as 10 m, unadjusted.
- **The tract's own station.** CDEC's FRK stands in the tract's open water (ref:cdec, sensors 9 and 10, every 15 minutes).
  - All 1,920 hours have a reading. The mean speed is 4.3 m/s, from 334°.
  - Its mean squared speed, which sets the stress, is 24.2 m²/s², against Stockton's 14.4.
  - Its anemometer's height is published neither on CDEC's station page nor in CEMP's data package (ref:nelson2026cemp), so its speed cannot be brought to 10 m. It is run as measured, as a check on what a stronger, local wind does, not as the forcing.

**The weed.**
- **The map.** UC Davis CSTARS's July 2021 classification of the Delta from airborne imaging spectroscopy (ref:khanna2025delta): 2 m pixels, one class for submerged aquatic vegetation (SAV), 90.6% overall accuracy.
  - `vegetation.py` counts SAV as a share of the water's surface in 50 m bins. The water's surface is open water, SAV, the floating weeds and tree shadow on water.
  - SAV covers 74% of the tract's water. The block's cells average 0.75.
  - The map's notes say wind glint in 2021 over-classified water and under-classified SAV, so if anything this cover is low.
- **The drag.** It is DWR's own for Franks Tract in Bay-Delta SCHISM (ref:dwr_bdschism_vegetation), in SCHISM's form α = D N C_D / 2 per unit depth (ref:schism_vegetation):
  - stem diameter 0.02 m, drag coefficient 0.20, and 30 stems per m², their densest bed;
  - so 0.06 1/m at full cover (`regions/sf-bay-delta/vegetation.toml`).
- **What it is, and is not.**
  - DWR call these effective values, set with their model, not measured stems.
  - Their 3D model applies the drag only within a canopy 0.25–1 m tall. Over the whole depth, as SCHISM does in a 2D cell, this is an upper bound.
  - The beds are mixed, not Egeria alone: in 2017 Egeria densa was at 70% of survey points and the native Potamogeton richardsonii at 80% (ref:caudill2019, Table 2).
  - No published, measured drag for Egeria densa could be read, so none is used.

**The window.** The 2021 barrier window, 80 days from 1 July 2021. The run without wind or weed gives the last section's numbers exactly. Net flow, m³/s:

| Station | Measured | HYDRO | 2D, no wind or weed | Stockton's wind | FRK's wind | SAV | SAV and Stockton's wind |
|---|---|---|---|---|---|---|---|
| Dutch Slough at Jersey Island | −5.5 | +1.3 | +1.8 | +1.8 | +2.3 | +1.6 | +1.6 |
| Holland Cut | +8.9 | −11.9 | −13.0 | −14.1 | −15.6 | −14.3 | −15.0 |
| Old River at the San Joaquin | −13.2 | −59.3 | −60.2 | −61.1 | −63.6 | −62.0 | −62.5 |
| Old River at Quimby Island | −6.6 | −31.1 | −30.6 | −31.2 | −31.8 | −32.2 | −32.2 |
| Fisherman's Cut | −16.5 | −10.9 | −10.7 | −9.8 | −9.6 | −9.8 | −9.5 |

**What it shows.**
- **Neither closes #41.** Wind and weed move the net flows by up to 3.4 m³/s, against gaps of 6–47. All but one move away from what was measured. The exception is the weed's 0.2 at Dutch Slough.
- **The local wind moves the most.** Stockton's wind moves Holland Cut by −1.1 and FRK's by −2.6. The weed, at DWR's densest over three-quarters of the tract, moves it by −1.3. Together, the two moves roughly add.
- **#41 stays a known misfit.** The block now carries a measured wind and a mapped cover, for the salt and settling work to come.

## 29 November 2026: the DSM2 driver (#126), our solver from DWR's inputs with no tidefile

`fdmr_plugins.dsm2.driver` reads a DSM2 study as HYDRO reads it (DWR's input system: layers, `^` removals, child tables, identifier order) and builds our solver's network, forcing, start, gates and rules from it. `driver_126.py` checks it on a finished live run, on the runner.

**The inputs, against HYDRO's own echo** (the live run 20261129T1222Z, its tidefile's input tables):
- Every table the driver keeps (channels, 26,303 cross-section layers, reservoirs and their tables and connections, gates and devices, the 87 rules, their 33 series, 1,034 boundary and source flows, the start) matches, row for row and in HYDRO's order.
- All 243,915 of HYDRO's virtual cross-section rows within 6&times;10<sup>-11</sup> ft (`sections.py`, HYDRO's assignment and interpolation ported step by step, single-precision constants included).
- Network, gates, pools, the Martinez level (to 7&times;10<sup>-7</sup> m, the tidefile's float32), every external flow and the start identical to `network.read`'s, except the four island water-use flows DWR's rules set (nodes 151, 152), where the tidefile holds the rules' setting and the driver DWR's input.

**Our solver from each, against HYDRO**: the run's first week (1 to 8 August 2026, 2,016 steps from HYDRO's cold start), DWR's gates operated by DWR's rules on our own water in both (run in the fdmr-dev toolchain with the week's DSS reads recorded, since dsstool is on the runner only):

| Measure (1,102 channel ends) | From the tidefile, against HYDRO | From the driver, against HYDRO | Driver against tidefile run |
|---|---|---|---|
| Level RMS difference, median / 90th pct / largest | 0.8 / 1.7 / 74 mm | 0.8 / 1.7 / 75 mm | 0.1 / 0.1 / 28 mm |
| Flow RMS difference over tidal spread, median / 90th pct / largest | 1.8% / 4.6% / 111% | 1.8% / 4.6% / 110% | 0.03% / 0.11% / 41% |

The largest is channel 185 in every column, where DWR's island water-use rule flips every 5 to 15 minutes in HYDRO itself (#120). The driver's run and the tidefile's differ there because their rule-set flows start from different inputs (above).

Net flow over the week (Godin-filtered mean), m³/s: identical between the two runs to 0.1 at all ten gauged channels; against HYDRO the same as the tidefile-driven run's (Middle R −93.3 against HYDRO's −90.6, Old R at Bacon Island −129.2 against −130.5, the standing Old/Middle River split of #120; the other eight within 0.5).

### The whole run, against the gauges (20261129T1825Z, 1 August to 13 December 2026)

`driver_126.py --qual` on the runner: 38,592 five-minute steps from HYDRO's cold start, our solver from the tidefile and from the driver, QUAL on the driver's flows. Every table and all 243,915 virtual cross-section rows again as HYDRO's; the solver took 264 s from the driver (246 s from the tidefile).

- Driver against the tidefile-driven run, 1,102 channel ends: level median 0.0 mm, largest 22 mm; flow median 0.01% of tidal spread, largest 45% (channel 185).
- Against HYDRO, both the same: level median 0.8 mm, flow 1.7% of tidal spread.

The cycle's checks, HYDRO / ours from the driver, against the gauges (flow every 15 minutes from 7 days after the start to the cycle's time; net flow as the last 14 days' daily Godin-filtered means; EC from QUAL on each one's flows). Measures from `fdmr_plugins.measures`; better or worse where the mean absolute difference moves more than 5% (the experiments' rule):

| Check | Kind | Bias | MAE | KGE | Ours |
|---|---|---|---|---|---|
| Sacramento R at Rio Vista | flow | -93.7 / -93.5 | 472.9 / 470.3 | 0.72 / 0.72 | same |
| San Joaquin R at Jersey Point | flow | -6.4 / -6.9 | 656.8 / 653.9 | 0.79 / 0.78 | same |
| Sacramento R above the Delta Cross Channel | flow | 11.8 / 11.7 | 45.2 / 45.6 | 0.77 / 0.77 | same |
| Delta Cross Channel | flow | -0.1 / -0.3 | 67.4 / 68.1 | 0.61 / 0.60 | same |
| Georgiana Slough | flow | -8.1 / -8.1 | 15.9 / 15.7 | 0.76 / 0.76 | same |
| Sacramento R below Georgiana Slough | flow | -1.0 / -0.9 | 45.9 / 47.5 | 0.93 / 0.93 | same |
| Sutter Slough | flow | -6.2 / -6.0 | 19.5 / 19.6 | 0.40 / 0.40 | same |
| Steamboat Slough | flow | -11.1 / -11.1 | 23.4 / 24.1 | 0.81 / 0.80 | same |
| Old River at Bacon Island | net | 25.2 / 26.6 | 25.2 / 26.6 | 0.76 / 0.75 | worse |
| Middle River at Middle River | net | 30.5 / 27.2 | 34.3 / 31.9 | 0.34 / 0.37 | better |
| Old River near Byron | net | 11.1 / 11.1 | 11.2 / 11.2 | 0.89 / 0.89 | same |
| Old River near the Delta-Mendota Canal | net | 3.7 / 3.7 | 3.7 / 3.7 | -5.11 / -5.14 | same |
| Grant Line Canal near Tracy | net | -9.3 / -9.4 | 9.3 / 9.4 | 0.54 / 0.54 | same |
| Dutch Slough below Jersey Island Road | net | -13.6 / -13.6 | 13.6 / 13.6 | -0.46 / -0.46 | same |
| San Joaquin River at Jersey Point | net | -32.2 / -32.6 | 41.2 / 41.4 | 0.53 / 0.52 | same |
| Threemile Slough near Rio Vista | net | -21.1 / -20.9 | 21.1 / 20.9 | 0.36 / 0.37 | same |
| Sacramento River at Rio Vista | net | -103.3 / -103.2 | 103.3 / 103.2 | 0.57 / 0.57 | same |
| Sacramento River below Walnut Grove Bridge | net | -12.2 / -12.2 | 14.1 / 14.0 | 0.86 / 0.86 | same |
| Sacramento River below Georgiana Slough | net | -6.5 / -6.4 | 9.7 / 9.7 | 0.91 / 0.91 | same |
| Sacramento R at Port Chicago | ec | -1804.0 / -1833.9 | 1984.6 / 2008.3 | 0.79 / 0.79 | same |
| Sacramento R at Collinsville | ec | 692.1 / 684.2 | 1141.8 / 1137.4 | 0.82 / 0.82 | same |
| Sacramento R at Emmaton | ec | 580.1 / 575.1 | 693.5 / 689.2 | 0.28 / 0.28 | same |
| San Joaquin R at Antioch | ec | 1051.8 / 1050.8 | 1143.0 / 1141.5 | 0.58 / 0.58 | same |
| San Joaquin R at Jersey Point | ec | 206.5 / 205.7 | 305.6 / 305.4 | 0.56 / 0.56 | same |

22 of 24 the same, Middle River's net flow 7% better (its mean absolute difference 34.3 to 31.9 m³/s) and Old River at Bacon Island's 5.6% worse (25.2 to 26.6). Old and Middle River together are better (their biases summed, 53.8 m³/s against HYDRO's 55.7), but one check is past the 5% the switch allows, so the published Delta stays on HYDRO and our solver stays the shadow. It is #120's standing Old/Middle River split, our solver's, not the driver's: the driver's run and the tidefile's agree there. The switch is ready as one setting (`dsm2.toml` `flows = "ours"`, `fdmr_plugins.dsm2.ours`: the tidefile's layout QUAL and GTM read is written from DWR's inputs, with no HYDRO run since #144; a failure falls back to HYDRO's whole run).

## 30 November 2026: #143, Old and Middle River's split: HYDRO's reaches integrated as HYDRO integrates them

**The cause.** Our solver computed on a finer grid than HYDRO, and integrated each reach differently.
- **HYDRO's grid.** DSM2 makes two virtual cross-sections to each computational reach (`fdmr_plugins.dsm2.sections`), so a channel with n computational points has 2n − 1 virtual sections. In the live tidefile every one of the 551 channels has exactly that.
- **HYDRO's reaches.** HYDRO integrates each reach's continuity and momentum at quadrature points (FOURPT's method, ref:delong1997fourpt; DSM2's hydrolib/floweq1d.f90, ref:dsm2). It always uses three (common/common_vars.f90; the live tidefile's "Number of quadrature points" is 3):
  - the reach's two ends, a quarter of the weight each;
  - its middle, half the weight, at the mean of the ends' levels and flows, in the virtual section there (channel_xsect_tbl.f90 takes the nearest).
  So the middle sections set half of each reach's stored water, of the area under the level's slope and of its friction. But the middle has no level or flow of its own.
- **Ours, before.** `network.read` and the DSM2 driver made every virtual section a computational point of our solver: 2,753 points where HYDRO has 1,652. Each had its own level and flow, and each reach's terms were the mean of its two ends'.
- **Where it shows.** Where a channel's sections change along it, the two count friction and storage differently, and that moves how a shared pull divides between parallel routes. The pumps draw on the south Delta through Old and Middle River. Old River at Bacon Island (channel 106) is a single HYDRO reach, which our solver had split in two.
- **Ruled out.** HYDRO joins channels at a junction at one level, with the flows summing to nothing (channel_constraints.f90, ForceEqualStreamSurface and ForceSumStreamFlow), as ours does. The gates were replayed in the window below, so their laws play no part.

**What changed.**
- `fdmr_math::saint_venant::Channel` takes a section at the middle of each reach (`midpoints`). With them, each reach is integrated at three points as HYDRO integrates it. Without them, at its two ends as before.
- `network.read` and the DSM2 driver give our solver HYDRO's grid (`tidal_network.hydro_grid`):
  - a point at each of HYDRO's computational points;
  - the virtual section between two points at their reach's middle.
- `network.read` starts a window from HYDRO's own level and flow at each computational point. Before, it drew them linearly between each channel's ends.
- `refine` (#41) puts a refined channel's middle sections among its points.

**The window.** The first week of the live run 20261129T1825Z: its tidefile's first 2,017 records (1–8 August 2026, `126_sample_run.py`), 2,015 steps from HYDRO's state at the start, gates replayed. Net flow over the window (Godin's filter), m³/s, and ours less HYDRO's:

| Channel | HYDRO | Ours, before | On HYDRO's points, ends only | Ours, HYDRO's grid |
|---|---|---|---|---|
| Old R at Bacon Island (106) | −130.50 | −129.13 (+1.38) | −135.29 (−4.79) | −130.42 (+0.09) |
| Middle R (144) | −90.57 | −93.34 (−2.77) | −87.24 (+3.33) | −90.62 (−0.05) |
| Old R near Byron (90) | −155.56 | −155.42 (+0.13) | −153.80 (+1.76) | −155.55 (+0.00) |
| San Joaquin R at Jersey Point (83) | 18.01 | 17.42 (−0.59) | 15.53 (−2.48) | 17.92 (−0.09) |
| Sacramento R at Rio Vista (430) | 337.86 | 337.92 (+0.06) | 335.45 (−2.41) | 337.84 (−0.02) |
| Threemile Slough (310) | −91.01 | −90.66 (+0.35) | −86.58 (+4.43) | −91.02 (−0.00) |
| Dutch Slough (274) | −4.44 | −4.30 (+0.14) | −4.15 (+0.29) | −4.36 (+0.08) |
| Grant Line Canal (213) | 6.78 | 6.78 | 6.77 | 6.78 |
| Old R near the Delta-Mendota Canal (79) | −0.73 | −0.73 | −0.73 | −0.73 |

The middle column runs on HYDRO's points with the middle sections left out. It splits Old and Middle River the other way, by more. So the split is set by how each reach is integrated, and HYDRO's three points reproduce HYDRO's.

**Every channel end** (1,102), with each flow weighted in time as HYDRO records it:

| Measure | Before | HYDRO's grid |
|---|---|---|
| Flow, RMS difference over HYDRO's tidal spread: median, 90th percentile | 1.13%, 4.00% | 0.58%, 2.96% |
| Level, RMS difference: median, 90th percentile | 1.1 mm, 2.0 mm | 0.7 mm, 1.8 mm |
| Level, the largest | 7.3 cm (channel 455, Suisun Marsh) | 0.6 cm (channel 492) |
| Points, and the week's run time | 2,753, 13 s | 1,652, 13 s |

Channel 216's flow differs by 90% of its tidal spread in both runs. Its spread is under 1 m³/s, so it is scored against 1 m³/s.

**#138: external flows at each record's time.** HYDRO takes a flow from outside in two ways:
- at a node, at the step's new time (hydrolib/netbnd.f90, ApplyBoundaryValues);
- into a reservoir, weighted theta at the new time and 1 − theta at the old (hydrolib/reservoirs.f90).
Its "qext flow" record weights each flow so, and "inst qext flow" is the value at the record's time.

Before, `network.read` and the driver handed our solver the weighted record at nodes too, and kept it in `run.qext`. `tidefile.from_solver` then weighted it a second time.

Now:
- `run.qext` holds each flow at each record's time.
- A node takes it at the step's end, and a pool takes it weighted.
- A flow set by DWR's rules is handed over and recorded at the step's end (`operate.simulate`).
- `from_solver` weights every flow once for "qext flow", and writes the values as they are to "inst qext flow".

Before this, the largest level difference above was 3.5 cm, at channel 185. That is where DWR's island water use switches on and off every few steps (29 November, above). It is now 0.6 cm. The gauged net flows did not move.

**Not yet checked: the gauges.** #143's test is against the gauges over a whole live run (`driver_126.py`, the last 14 days' daily net flows). That needs the runner, with `fdmr_py` built from this branch.

## 1 December 2026: #144, a tidefile written without HYDRO (`layout_144.py`)

**What was built.** `fdmr_plugins.dsm2.layout` writes a tidefile's layout from DWR's inputs as the driver reads them, as HYDRO writes it. The layout is what QUAL and GTM build their grids from: the `hydro` group's attributes, every input table HYDRO read, and HYDRO's geometry. With `flows = "ours"`, `ours.run` and `history.ours_in_segments` no longer run HYDRO at all. Before, they ran it over the first day for the layout alone. Its docstring cites each piece in DSM2 v8.5.1's source:
- **The nodes.** HYDRO numbers the nodes joined by two or more channel ends first, then the rest, each in rising order.
- **The external flows.** Boundary flows, then sources at nodes, then sources into reservoirs. A node is named as Fortran's 12-character integer, and each node's and reservoir's flows are listed in that order.
- **The reservoirs' nodes.** Each reservoir's connections, then the gates from it.
- **The computational points.** The runner's build divides by multiplying with the reciprocal (Intel's default fast floating point) and works the loop four points at a time. The points past the last whole four come out as (i · length) · (1/n), the rest as i · (length · (1/n)). That rule gives all 550 inner points of the live run to the bit; plain division gives 444.
- **The input tables, as input_storage stores them.** Typed, sorted and null-terminated, in HDF5 tables of 10-row chunks at compression level 6. The Fortran arrays (flow and reservoir names) are blank-padded.

**Checked off the runner** on the live run 20261129T1222Z (the sample in the coordinator's notes: HYDRO's tidefile and its echoed inputs). Every attribute matched byte for byte, except the creation date. So did every input table and every geometry table: the qext, node, reservoir, stage and computational-point tables, the bottoms, DX, the names. The echo prints numbers rounded, so XSECT_LAYER and RESERVOIR_VOL were taken from HYDRO's own tables for that check.

The one table that is not exact is `virtual_xsect`. About 10% of its 243,915 rows differ in the last bit: at most 6 × 10⁻¹¹ ft² in area, 7 × 10⁻¹⁵ ft in bed. It is the same fast floating point inside `sections.py`'s interpolation loops, and no simple rule reproduces it (#220, 3.0). QUAL does not read this table; GTM does. HYDRO's own records written once on HYDRO's layout and once on ours give the same data, byte for byte.

**To check on the runner: QUAL on both layouts.** The issue's test is QUAL on HYDRO's layout against QUAL on ours, on the same records. Run it on a live run folder whose flows HYDRO made (every live run today: `flows = "hydro"`). It writes HYDRO's first 3 days twice into WORK, once in each layout, and runs QUAL's salinity on each over the last 2 of them (estimated: a few minutes in all, well under 1 GB). It prints the layout's differences, then `PASSED` if QUAL's EC is the same to the bit at every station and in its HDF5 output.

**Run on the runner, 1 December 2026,** on the live run 20261202T0023Z (`flows = "hydro"`), as unit `fdmr-layout144` from main at 0e5d66d. Its json and log are in the coordinator's notes (`notes/144-layout`).
- **The layout.** It was written from the driver in 1.4 s. 40 of its 41 tables matched HYDRO's byte for byte, and so did every attribute except the creation date. The one table that did not match was `virtual_xsect`, off in the last bit as on the sample: 23,304 rows of area, at most 5.8 × 10⁻¹¹ ft² (#220).
- **QUAL.** All 179 EC stations were the same to the bit on both layouts, 191 quarter hours each; the largest difference was 0 µS/cm. 19 of the 24 datasets in QUAL's `qual_ec.h5` matched byte for byte.
- **Printed `FAILED`.** The 5 datasets that did not match were `input/envvar`, `input/io_file`, `input/output_channel`, `input/scalar` and `input/tidefile`. These are QUAL's echo of its own inputs, and the two QUAL folders differ in their paths by construction (`study.qual_copy`): each folder has its own STUDYDIR, TEMPDIR and `temp_dir`, its own tidefile (`hydro_layout.h5` or `our_layout.h5`), and its own output files under its STUDYDIR. Nothing else differs between the two folders' inputs, and those five tables are exactly the ones that hold those paths.
- **The check now allows for it.** An `input/*` echo that differs as stored is compared again, with each folder's tidefile and folder paths put back to the same placeholders, field by field and to the bit. If it then matches, it counts as the same and is listed under `same_but_paths` with the fields that held the paths. Anything else that differs still fails the check.
- **Rerun: `PASSED`.** The coordinator reran the check from `claude/tidefile-144b` on the same run, 20261202T0023Z, the same day. The layout was the same as before: 40 tables matched, and `virtual_xsect` did not (#220). All 179 of 179 EC stations matched to the bit. In `qual_ec.h5`, 19 datasets matched as stored, 5 matched except for paths and none differed. The 5 were `input/envvar` (value), `input/io_file` (file), `input/output_channel` (file), `input/scalar` (value) and `input/tidefile` (file). The check took 4.8 s, with memory peaking at 879 MB. So QUAL on our layout is QUAL on HYDRO's layout, to the bit.

```sh
cd /tmp && rm -rf fdmr-144 && git clone -q --branch main --depth 1 \
    https://github.com/TripoFisch/FischerDeltaModelReturns.git fdmr-144 && cd fdmr-144/python
RUN=/srv/fdmr-data/delta/sf-bay-delta/runs/<latest live run folder>
PYTHONPATH=/tmp/fdmr-144/python flock -w 3000 /srv/fdmr-data/.experiment.lock nice -n 15 \
    <the runner's python> ../tools/validation/solver/layout_144.py "$RUN" --work /srv/fdmr-data/scratch/layout144 \
    --json /tmp/layout_144.json > /tmp/layout_144.log 2>&1
rm -rf /srv/fdmr-data/scratch/layout144
```
