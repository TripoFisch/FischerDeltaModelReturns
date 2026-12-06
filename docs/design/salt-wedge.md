# The layered salt-wedge block: design and prototype

The first layered block, an `estuary-1d-layered` block (contract section 6), tried on the Rhine-Meuse's Nieuwe Waterweg and Nieuwe Maas and then brought to the Bay-Delta (#179, the owner's decision of 1 Dec 2026). The data to test it are listed in section 10, with the script that fetches them.

Status, 1 Dec 2026:
- the owner has answered the open questions (section 0);
- the block is built for any number of layers in the Rust solver, behind the feature `layered` (`fdmr_math::layered`);
- it is coupled to the network in Python (`fdmr_plugins.layered`);
- it has been run with 1, 2 and 3 layers against the single-layer network (section 8, `tools/validation/salt_wedge/experiment.py`). On the held-out fortnight, 3 layers beat the single layer by a fifth in the median RMSE and 2 layers did not. No run yet puts the measured stratification at the sensors.

It is not part of the published model.

## Update, 6 December 2026: scalar transport and bounded Gate coupling

The native `layered` solver now carries one passive dissolved tracer using the
same accepted water fluxes, dispersion and vertical exchange coefficients as
salt. The tracer does not affect density or momentum. A salt donor-budget repair
limits the combined outgoing advection and dispersion across all faces to the
available donor inventory, using pre-transport concentrations. It removes the
salt creation that a nonnegative inventory floor could previously conceal.

The Python `Layered.advance` arguments and return shape are preserved, but the
shared salt numerics are corrected. The additional `advance_transport` method
exposes water, salt and tracer inflow/outflow amounts by port and layer. Existing
callers therefore retain their interface, not numerical equivalence with the
defective implementation. The dated experiments below describe their original
executions; their field scores have not been rerun or revalidated by this repair.

The [bounded Gate prototype](gate-strait-coast.md#bounded-prototype-6-december-2026)
uses this solver between two finite storage columns. Accepted layer transfers
have opposite signs at their two owners, and rejected coupling steps restore
all owners without residual carry. Those columns are Bay/coast test doubles,
not regional momentum models. Matching layer identities are not a general
vertical overlap remap. The prototype is isothermal, carries only a dissolved
passive scalar, and tests in-memory checkpoints rather than disk restarts.
Its original matrix retains a failed density case; the bounded scalar-guess
safeguard lets the replay complete while leaving previous successful cases unchanged.
Grid and timestep sensitivity remain unresolved. It establishes no
real-geometry replacement or observed Gate skill. The older network coupler
described in section 7 retains its separate residual-carry contract.

## 0. Decisions, 1 Dec 2026

The owner's, through the 2.0 planning session:

1. **Layers.** A three-layer form (bottom, middle, surface) is compared with two layers, because the wind can make the surface behave differently. The block takes any number of layers as a parameter, and the wind pushes its top layer (KNMI's hourly wind at Hoek van Holland). Two and three layers are compared on the same data, against Rijkswaterstaat's sensors at their own levels, with windy days scored apart.
2. **Time step.** The block steps on its own short explicit step beside the network's 300 s step. It is coupled at the ports and iterated, so the water and salt crossing agree each network step (section 7). This is revisited only if the coupling misbehaves.
3. **Friction and mixing.** Constants per block first, then experiments:
   - first checked against the analytic arrested wedge (section 4); against Sargent and Jirka's laboratory wedges if that paper arrives;
   - set on some years and scored on others, so the score stays a held-out test;
   - later compared with Richardson-number laws.
4. **The cut.** Decided from the data: cut where the water is mixed top to bottom (bottom/top ratio near 1) on nearly all days, by Rijkswaterstaat's sensors per station. Both cut points (Kinderdijk and below Rotterdam) are also run and compared. The rule and its result are in section 5.
5. **Papers.** Arita and Jirka (1987, I and II), Sargent and Jirka (1987) and Ellison and Turner (1959) cannot be obtained, even by mail. Their laws are used only as open sources quote them, and each is cited so (section 4a). Fischer et al. (1979) will come later as page photos of the estuaries and reservoirs chapters, for a later pass.

Our choices on the other open questions (section 12):

- **Sublayers:** the block takes N layers. Fischer's sublayers (question 5) are the same idea, so no separate sublayer scheme.
- **Port basins:** left out of the first runs, as the network leaves them out, so the layered and single-layer runs differ only in the layering. Adding them is the next experiment (question 7).
- **Botlek:** one junction cell, so the surface and every interface have one level there (question 9).
- **The sea's layers:** split midway between Hoek van Holland's sensors. The lowest layer takes the deepest sensor's (9 m below NAP) reading (question 10).
- **Rijkswaterstaat or Deltares:** not yet asked for ship profiles. The fixed sensors are enough for the first comparison (question 11).

## 1. Why

The Rhine-Meuse network carries chloride as one well-mixed layer, with one dispersion length for every channel (3 km, fitted). Held out over 13-27 Nov 2026 (`tools/validation/rhine_meuse_tidal`), the day-to-day rise and fall is right (daily means correlate at 0.83-0.99), but the strength is wrong in the way a well-mixed model is wrong in a wedge (#153):

| Station | Median, measured / model (mg/L) | 95th percentile, measured / model |
|---|---|---|
| Rotterdam, Lekhaven | 3188 / 1168 | 7142 / 2817 |
| Rotterdam, Brienenoord | 260 / 633 | 4139 / 1461 |
| Kinderdijk (Lek) | 142 / 260 | 1761 / 915 |

The salt comes up the Nieuwe Waterweg under the river's water. A single layer spreads it along the channel instead: too fresh at the wedge's head (Lekhaven), too salty upstream of it (Brienenoord, Kinderdijk).

Other ways were weighed on #153: a dispersion that varies with the salt's own gradient (Savenije), and dispersion by gravitational circulation (Hansen and Rattray, through MacCready). Both stay one-dimensional and well mixed. Neither can put salt *under* fresh water, which is what Lekhaven's sensors and a water intake's depth care about. A two-layer block can. It is also the trigger #181 asks for: where the well-mixed assumption breaks, carve in a block that does not make it (#178).

## 2. The water it is for

The Nieuwe Waterweg runs 16.9 km from Hoek van Holland to Botlek, where the Oude Maas leaves it; the Nieuwe Maas runs on 23.5 km to Kinderdijk. In our network (`regions/rhine-meuse/tidal.json`, Rijkswaterstaat's measured bed, ref:rws_bodemhoogte), the Nieuwe Waterweg's bed lies at a median 18.2 m below NAP and its width at NAP is a median 544 m; the Nieuwe Maas is shallower, its bed at a median 12.7 m below NAP, 440 m wide; the Oude Maas from Botlek to the Spui, 16.9 m below NAP, 289 m wide. The bed rising from the Nieuwe Waterweg into the Nieuwe Maas matters to the wedge: its toe meets a shallowing bed.

What is known about the wedge here:

- **It moves with the tide.** On 11 Apr 2006, with the Rhine at about 4000 m³/s, the 2 psu salt reached 11 km from Hoek van Holland near the bed and 2 km near the surface at low-water slack, and 20 km and 13 km at high-water slack (de Nijs, Pietrzak and Winterwerp 2011, fig. 2, p. 8, ref:denijs2011). The toe moved about 9 km over the tide. Turbulence was suppressed at the interface, and the wedge was moved by advection rather than mixed (their abstract). This is not an arrested wedge: the block must be time-dependent.
- **It is not always a sharp wedge.** Schijf and Schönfeld, writing at Rijkswaterstaat, found Dutch tidal rivers' wedges to have "inclined isohalinic surfaces, but without the sharp separation of salt and fresh water", and explained this corruption by the ebb's bed friction pushing the layers' relative velocity past the double-critical value (1953, p. 328, ref:schijf1953). Lekhaven's three sensors on 20 Nov 2026 (2.5, 5 and 7 m below NAP, every 10 minutes; fetched by `tools/validation/salt_wedge/profiles.py`) agree: the bottom sensor read a median 1.5 times the top one (1.06 to 2.35 for 90% of the day), not fresh over sea water. In the drought of Aug 2022 the water was still more mixed. At Lekhaven the bottom read a median 1.13 times the top. At Brienenoord's bridge (34.5 km), where chloride reached 5459 mg/L at the top, the bottom sensor (6.5 m below NAP) read a median 1.03 times the top (2.5 m below NAP), and 1.82 times it at the 95th percentile. So the block must mix salt across its interface, not only move it. And upstream of Lekhaven the salt that comes in a drought is mostly mixed through the depth: the two layers may be needed only on the Nieuwe Waterweg and the lower Nieuwe Maas (question 8).
- **At the mouth it is strongly layered.** Over 13-27 Nov 2026, Hoek van Holland's sensor 9 m below NAP read a median 15 514 mg/L of chloride (at most 18 247), and the one 2.5 m below NAP a median 9228. The bottom read a median 1.62 times the top, and 3.39 times it at the 95th percentile. On the Oude Maas at Spijkenisse's bridge (21 km), over the same fortnight, the median ratio was 1.07 but the 95th percentile 3.92: there the wedge arrives in pulses on the flood.
- **Harbours matter.** Schijf and Schönfeld conclude that storing basins and shoals along an estuary are "the primary promoter of salt intrusion" (pp. 331-333). The network leaves the port basins out (#153), and its fitted Manning's n is high for these channels. The two-layer block inherits that gap unless the basins are added (question 7).

## 3. What came before

### Fischer's Duwamish model, 1975

Hugo B. Fischer's model of the Duwamish estuary (USGS Professional Paper 917, Part I, ref:fischer1975pp917) is a transport model on an assumed flow. In his words, "no attempt has been made to solve the hydrodynamic equations of motion" (p. 1). Its parts:

- **The wedge** is undiluted sea water, divided into elements that each fill the wedge's cross-section and move with the tide as Lagrangian elements (after his Bolinas Lagoon method, 1972). Its shape is given: the upper layer's thickness at the mouth, the interface's slope and the toe's place through the tide, from measurements (pp. 1-3, 6). On each flood a new element enters at the mouth; elements shorter than 60 m are merged, and there are at most 50 (p. 4). The step is 15 minutes (p. 3).
- **Entrainment** carries wedge water up through the interface at given velocities, removing volume from each element each step (eq. 1, p. 4). It is one way: the wedge stays at the sea's salinity (p. 5). The velocities are empirical: theory and the laboratory (Turner 1968; Kato and Phillips 1969) give, in his judgement, no adequate basis for entrainment in a real estuary (p. 3). In the Duwamish they were 3e-5 to 10e-5 ft/s, 9e-6 to 3e-5 m/s (Part II, p. 17, after Stoner 1972).
- **The upper layer** is strongly stratified, so it is split into sublayers, each with its own share of the river's flow and its own entrainment from the one below (eqs. 2-4, p. 5). Salinities are computed from the toe seaward by an explicit upwind scheme (p. 5).
- **Use.** The verified model predicted the wedge's dissolved oxygen. Its stated limit for what-ifs: a changed geometry needs the entrainment velocities not to "change significantly when the geometry is changed", and the wedge's geometry extrapolated (p. 8).

What this design keeps from it:
- salt conserved per layer, with entrainment moving water up across the interface (his eq. 1);
- the wedge fed with the sea's water at the mouth;
- entrainment fitted to measurements, because no law is better established;
- the sublayer idea, as a later extension (question 5).

What it changes: the wedge's shape and toe are computed, not given. The owner's what-ifs (a deeper channel, a drought's low flow, a sea-level rise) move the wedge, and a prescribed shape cannot follow them. That is the limit Fischer named.

### Schijf and Schönfeld, 1953

Rijkswaterstaat's theory of two sharply separated layers (ref:schijf1953):
- the layers' continuity and momentum equations, without vertical accelerations, and the stresses at the interface and bed, each quadratic in a velocity (p. 322);
- external and internal waves, and internal critical flow (pp. 322-323);
- the arrested wedge: the upper layer critical at the mouth, its interface equation and its length (p. 324, below);
- the wedge expelled once the river's velocity exceeds the double-critical value √(εga) (pp. 324-325);
- the corrupted wedge of tidal rivers (p. 328);
- storing basins (pp. 331-333).

### Two-layer finite volumes

Krvavica, Kožar, Travaš and Ožanić (2017, ref:krvavica2017) solve the two-layer equations in channels of irregular section by a finite-volume Q-scheme after Castro et al. (2004, ref:castro2004twolayer). They are explicit in time, capture shocks, and keep water at rest at rest. They check against an arrested-wedge model and against the Rječina's measured wedge. Two of their findings shape this design:
- the wedge's shape depends strongly on the interfacial friction factor, which had to be fitted (pp. 54, 57);
- the system loses hyperbolicity where the layers' shear is strong, which their friction happened to prevent (p. 53).

## 4. The equations

Two layers along a channel. The **upper layer** (1) is the river's water with what it has entrained. The **lower layer** (2) is the wedge. Distance x runs along the channel; t is time. The equations are written for two layers. The block carries them to N, as `fdmr_math::layered` states them: each interface has its own stress, entrainment and exchange, and each layer is pushed by the pressure at its own level.

Per layer k:
- A_k: its cross-sectional area;
- Q_k: its discharge;
- S_k: its salinity (the network's chloride, converted by the region's law, `knudsen-chlorinity`);
- ρ_k: its density, from S_k by UNESCO's equation of state (ref:unesco1981).

Also:
- η: the surface level;
- ζ: the interface's level;
- b(x): the bed;
- B_s, B_i: the widths at the surface and at the interface;
- r = ρ1/ρ2 and ε = 1 - r.

Both densities vary with x and t, since entrainment and mixing change the layers' salinities.

**Continuity**, with w_e the entrainment velocity (volume moved from the lower layer to the upper, per unit interface area):

    ∂A1/∂t + ∂Q1/∂x = + w_e B_i
    ∂A2/∂t + ∂Q2/∂x = − w_e B_i

**Momentum**, each layer's pressure from the surface and the interface (Schijf and Schönfeld 1953, p. 322, in sections as Krvavica et al. 2017, eqs. 1-7):

    ∂Q1/∂t + ∂(Q1²/A1)/∂x + g A1 ∂η/∂x                  = − τ_i B_i/ρ1 − τ_w1 P1/ρ1 + u2 w_e B_i
    ∂Q2/∂t + ∂(Q2²/A2)/∂x + g A2 (r ∂η/∂x + ε ∂ζ/∂x)   = + τ_i B_i/ρ2 − τ_b P2/ρ2 − u2 w_e B_i

- u_k = Q_k / A_k.
- P1 and P2 are the wetted perimeters each layer has on the banks and bed.
- The last terms carry the entrained water's momentum: it leaves the lower layer at the lower layer's velocity and joins the upper. So the two layers' momentum together is unchanged by entrainment.

**The stresses**, quadratic as Schijf and Schönfeld put them (p. 322) and as Krvavica et al. use them (eqs. 8-10, p. 51):

    τ_i  = ρ1 c_i |u1 − u2| (u1 − u2)              the interface
    τ_b  = ρ2 g n² |u2| u2 / R2^(1/3)               the bed under the wedge (Manning)
    τ_w1 = ρ1 g n² |u1| u1 / R1^(1/3)               the banks along the upper layer

- c_i is Krvavica's λ_i (one-eighth of a Darcy-Weisbach factor). In Schijf and Schönfeld's coefficient, c_i = g / (4 C_i²).
- R1 and R2 are the layers' hydraulic radii.
- Where there is no lower layer, the upper layer meets the bed. The block is then the network's single-layer channel, with the same Manning's n.

**Salt**, per layer, with the exchange across the interface given apart from the volume it moves:

    ∂(A1 S1)/∂t + ∂(Q1 S1)/∂x = ∂/∂x(A1 K1 ∂S1/∂x) + w_e B_i S2 + k_s B_i (S2 − S1)
    ∂(A2 S2)/∂t + ∂(Q2 S2)/∂x = ∂/∂x(A2 K2 ∂S2/∂x) − w_e B_i S2 − k_s B_i (S2 − S1)

- **w_e** moves water up and with it the lower layer's salt (Fischer's entrainment).
- **k_s** is an exchange velocity that moves salt both ways without moving water: the mixing that leaves Lekhaven's lower sensor at about 1.5 times the upper one rather than at the sea's salinity.
- With k_s = 0 the lower layer keeps the sea's salinity, Fischer's assumption (p. 5). Total salt is conserved by both terms.
- **The wind** pushes the top layer: τ_w = ρ_air C_D |W| W along the channel, with Wu's drag coefficient, C_D = (0.8 + 0.065 W) × 10⁻³ (1982, ref:wu1982wind), as the flooded-area block takes it (`fdmr_math::shallow2d`). The wind is KNMI's hourly mean at Hoek van Holland (station 330, its anemometer 11.9 m up, ref:knmi_uurgegevens), not moved to 10 m.
- K_k is each layer's along-channel dispersion. In the first version it is the network's law (QUAL's λ|Q|/dx, per layer).

**The laws for w_e, k_s and c_i** are the block's open physics. No law for any of the three is established for a real estuary: Fischer said so of entrainment (p. 3), and Krvavica et al. had to fit c_i. The first version takes each as a constant per block, fitted on a training fortnight and judged on the next, as the network's Manning's n and dispersion length are:

| Law (for the maths register) | Form | Value | Source |
|---|---|---|---|
| `interfacial-quadratic-stress` | τ_i = ρ1 c_i \|Δu\| Δu | c_i fitted; Krvavica et al. found 2.5e-4 to 1.3e-3 in the Rječina (p. 57) | ref:schijf1953, ref:krvavica2017 |
| `entrainment-velocity` | w_e = E \|Δu\| | E fitted; the Duwamish's w_e was 9e-6 to 3e-5 m/s (Part II, p. 17) | ref:fischer1975pp917 |
| `interfacial-salt-exchange` | k_s, a constant | fitted | (FDMR: Lekhaven's profiles) |

Laws that depend on the layers' Richardson, Froude or Reynolds numbers are candidates, scored beside the constants (section 4a). Ellison and Turner (1959, ref:ellison1959) and Arita and Jirka (1987, ref:arita1987) cannot be obtained. Arita and Jirka's friction law is used as Krvavica et al. 2016 quote it.

**Entrainment's momentum.** Krvavica et al. (2016, eqs. 17-18, p. 9-10, ref:krvavica2016efm) print +w_e u1 B_i in the upper layer's momentum and −w_e u2 B_i in the lower's, so the pair is not conserved between the layers. The block uses +w_e u2 B_i and −w_e u2 B_i: the entrained water arrives with the lower layer's velocity, and the two layers' momentum together is unchanged.

**The toe.** Where the lower layer thins below a set thickness, the cell holds the upper layer alone. Its lower velocity is set to zero and its lower volume is kept, so mass is conserved. The lower layer's front advances only once it is thicker than the bed's step to the next cell (Krvavica et al., eqs. 27-28, p. 53, after Castro et al. 2005). The toe is then the last cell with a lower layer. It moves because the equations move it, not because a curve says so as in Fischer's model.

**Where two layers cannot hold.** The two-layer system loses hyperbolicity when the shear between the layers is strong: the long-wave speeds become complex (Krvavica et al., p. 53). Schijf and Schönfeld (p. 328) take this to be the corruption of Dutch wedges on the ebb: past the double-critical velocity, an interface can no longer exist. The block treats it as physics, not as a numerical fault:
- in a cell and step where it happens, the layers are mixed toward one another at a rate given by a law, `instability-mixing` (question 4), which moves salt as k_s does and makes no momentum;
- the cell is flagged, and counted on the assumptions page beside #181's stratification flag.

Adding friction in only those cells (Castro et al. 2011, in Krvavica et al., p. 53) is the numerical alternative. It keeps the system hyperbolic but mixes nothing, and Lekhaven's sensors show that the layers do mix.

### 4a. Closure laws from the open literature

**What the analytic and laboratory checks can and cannot show.** Krvavica et al. (2016, ref:krvavica2016efm) studied the Rječina's wedge in 22 steady surveys:
- Schijf and Schönfeld's closed-form length overpredicted the field wedge by orders of magnitude, since it assumes a flat bed at the mouth's depth throughout (p. 14);
- the single interface equation underestimated the interface's slope and cannot follow the bed or the width (p. 14);
- with λi fitted per survey on the real sections, the two-layer equations matched the interface's depth to a mean RMSE of 0.11 m (pp. 14-15);
- none of the published friction laws predicted the fitted λi (pp. 23-24).

So the arrested wedge (below), and Sargent and Jirka's laboratory wedges if they ever come, verify the code only. Friction and entrainment are validated only against field data: Rijkswaterstaat's sensors, and ship profiles where there are any. The block carries the real bed and sections for that reason.

**Field values of the interfacial friction**, a constant to start from:

| Estuary | λi | Source |
|---|---|---|
| Rječina (microtidal), 22 surveys | 7.0e-5 to 1.6e-3 | Krvavica et al. 2016, Table 2, p. 16 |
| Glomma | 1.1e-4 to 2.7e-4 (profile fits); (4.2 ± 1.4)e-4 (Reynolds stress) | Sørgård, Martinsen and Aas 1990, abstract (ref:sorgard1990) |
| Fraser (macrotidal) | 5e-4 | MacDonald and Geyer 2004 (ref:macdonald2004), as quoted in Krvavica et al. 2016, p. 22 |
| Jadro | 2e-3 | as quoted in Krvavica et al. 2016, p. 22 |

The Nieuwe Waterweg is macrotidal, like the Fraser. The experiment starts at λi = 5e-4 and searches 1e-4, 5e-4 and 2e-3 (section 8).

**Candidate laws.** Each is refitted or scored against the Rječina's 22 surveys by `tools/validation/salt_wedge/rjecina.py`. The two tables are kept as cited data in `rjecina_tables.json`, transcribed from the paper's pages; the transcription agrees with λi = (u*/Δu)² on every row to the table's rounding, 9% at most. The refits are in log space, with R² that of log E or log λi; the results are in `rjecina_fits.json`. The definitions, as Krvavica et al. give them (eqs. 2-5, pp. 3-4), are:
- Re = u1 R1/ν, with R1 the upper layer's hydraulic radius;
- Fd = u1/√(g' h1);
- bulk Ri = g' h1/Δu²;
- E = w_e/Δu.

| Law | Form | On the Rječina |
|---|---|---|
| Grubert 1990 (ref:grubert1990), as quoted in Krvavica et al. 2016, p. 19 | E = 2.4 λ^(3/2)/Ri, λ = (2λi + λb)/2, valid 3.5 < Ri < 20 | half the observed E (median ratio 0.51); no skill in log E |
| Krvavica et al.'s eq. 32 (p. 20), refitted | E = c Ri⁻² λ^(5/2) | c = 7.8e3, R² 0.63 (theirs 0.66) |
| Stratification over shear (Krvavica et al., Fig. 11, p. 19), refitted | E = c (N²/(u*²/ν)²)^b, u*² = λi Δu² | c = 4.1e-5, b = −0.19, R² 0.74 (theirs 0.84, on other axes) |
| Arita and Jirka 1987 (ref:arita1987), as quoted in Krvavica et al. 2016, eqs. 29-30, p. 15 | λi = 0.076 (1 − Ri/√(Ri² + 0.25²)) + (2/Re)(z1/δu), with δu/z1 = (500/Re)^½ + 0.25/√(Ri² + 0.25²) [1 − (500/Re)^½] | 1.8e-4 to 3.8e-4, half the fitted λi (median ratio 0.49); the authors state 5-8e-4 for this range (p. 21); no skill in log λi |
| Krvavica et al.'s eq. 33 (p. 21), refitted | λi = c (Re Ri³)^0.9 | c = 1.8e-10, R² 0.78 (theirs 0.82); with the exponent free, 1.32 and R² 0.87. A site fit over a narrow Ri |
| λi tied to E | λi = 2E (Arita and Jirka, as quoted, p. 21) | λi/E median 2.6 (1.1 to 11.5); Krvavica et al. give 2.8 |

Two cautions carry over:
- **Entrainment's response to the river's flow.** On the Rječina, entrainment rose with the river's flow. In tidal wedges a high flow damps tidal mixing instead (Krvavica et al., p. 17). So the Rječina's trend is not carried over: the Nieuwe Waterweg's entrainment is scored by discharge, and by ebb and flood.
- **Which shear drives mixing.** In the Columbia, interfacial shear drove mixing on the ebb and bed shear on the flood (as quoted, p. 20). So a law for this estuary keeps the bed's stress in, as λ = (2λi + λb)/2 does.

Cenedese and Adduce's law (2010, ref:cenedese2010; quoted as Krvavica et al.'s eq. 31, p. 18) is a candidate once its C(Re) is read. The Ellison-Turner form is not used until an open source states it with its constants.

**Three layers: prior art and what the middle layer is.**
- Krvavica et al. trace the two-layer line from Schijf and Schönfeld to "a three-layer model by including the interfacial layer" (p. 3). They close by asking for multilayer models where the interfacial layer grows at higher flows (p. 24).
- That three-layer model is Sørgård's (1991, ref:sorgard1991): a fresh upper layer, a homogeneous saline lower layer and a mixing layer between them that thickens seaward, with wind, interfacial, bed and wall stress. Its interfacial stress had to be lowered once the mixing layer was in (its abstract).
- In the laboratory, the centre of the shear layer lies above the density interface, the offset shrinking downstream (Yang, Tedford and Lawrence 2019, ref:yang2019wedge, abstract).

So the owner's three-layer form has a physical reading: the middle layer is the shear and mixing layer between the zero-velocity line and the density interface. That gives the two forms different closures to compare:
- **Two layers:** a bulk law (Grubert's, or the refitted eq. 32) from Ri and λ alone.
- **Three layers:** the middle layer's thickness δ is the interfacial layer's. That makes possible:
  - laws that need the interface's own stratification, such as the stratification-over-shear law, the best of those refitted above;
  - Grubert's switch between one-way entrainment and two-way turbulent exchange at a shear-layer Richardson number Riδ = g' δ/Δu² of 1.2 (as quoted in Krvavica et al., p. 4);
  - a marginal-stability closure, setting δ so that g' δ/Δu² ≈ 0.25 while mixing is active. In the Connecticut River's ebb mixing layer, the median gradient Richardson number was 0.25 (Holleman, Geyer and Ralston 2016, ref:holleman2016, abstract).

The first runs (section 8) use the same constant laws for both, so the comparison isolates the layering. The laws above are the next runs.

**Numerical mixing.** In a 3D model of the Connecticut River's wedge, numerical mixing was half to two thirds of the total (Ralston et al. 2017, ref:ralston2017mixing, abstract). The block carries salt along each layer first-order upwind, so it mixes numerically along the channel. Across an interface it moves salt only by its laws (entrainment, exchange, instability mixing). With those off, a tide sloshing two layers over an uneven bed for a day leaves each layer's salinity unchanged to round-off (`no_salt_crosses_an_interface_unless_a_law_moves_it`). So every unit of salt the block mixes between layers is a law's, and none is the scheme's.

Not yet measured: how much the first-order smearing along each layer adds to the salt's reach, by halving the cells on the network's fortnights.

### The arrested wedge: the analytic check

Take a flat, rectangular channel of depth H, the lower layer at rest, no entrainment, and a river's flow per unit width q. Then F0² = q² / (εgH³) is the densimetric Froude number of the river's flow over the full depth. The upper layer is critical at the mouth, h1 = H F0^(2/3) there (Schijf and Schönfeld, p. 324). Combining the two layers' momentum, with the surface's own slope left out (a rigid lid; derived here, FDMR, 30 Nov 2026):

    dh1/dx = − c_i F1² H / (h2 (1 − F1²)),   F1² = q² / (εg h1³)

Integrated from the mouth to the toe, the wedge's length is

    L = (H / (4 c_i)) [ (1/5) F0^(−2) − 2 + 3 F0^(2/3) − (6/5) F0^(4/3) ]

This is Schijf and Schönfeld's (p. 324), with C_i² / g = 1 / (4 c_i). It is zero at F0 = 1, where the wedge is expelled.

**With the surface kept, the wedge is longer.** The closed form leaves out the surface's own slope. Kept, and with the depth held at the mouth, the surface rises landward along the wedge, so the toe stands in deeper water. Integrating Schijf and Schönfeld's two equations numerically (FDMR, 1 Dec 2026), at H = 16 m, F0 = 0.2 and c_i = 1e-3, the wedge is longer than the closed form by:
- 3.2% for sea water of salinity 33 (ε = 0.025);
- 1.5% for salinity 15;
- 0.8% for salinity 8 (ε = 0.0062).

An earlier check here held the depth at the toe instead, and found the opposite sign; the mouth is where the block's sea port holds the level.

**The block's test** (`an_arrested_wedge_is_as_long_as_schijf_and_schonfeld_say`) uses salinity 8, F0 = 0.2, c_i = 1e-3 and H = 16 m. The closed form gives L = 15 543 m. On 100 m cells the block's toe (where the wedge is 1% of the depth) stands at 15 650 m, +0.7%. Where the wedge is a fifth of the depth, the block gives 10 750 m against the closed form's 10 608 m, +1.3%. The river's layer at the mouth is 5.84 m thick against the critical 5.47 m. The test holds the toe within 2% and the profile within 3%.

At salinity 33, the closed form is not the right yardstick (it is 3.2% short of its own equations). Against the numerical integration with the surface kept, the block is within 0.1% at the toe and within 1% at every point of the profile. Halving the cells to 50 m changes the toe by less than 0.5%.

The test's channel is wide (5 km), so its banks hold the river's layer by nothing worth counting. Bed friction (n = 0.025) damps the wedge's settling without changing its final length, since the wedge is still once settled. The sea port holds the river's layer at its critical thickness, Schijf and Schönfeld's condition at the mouth.

## 5. The block in the network

### What it covers

The block takes the channels the wedge reaches out of the network, carved as #178 describes:
- `nieuwe-waterweg-mouth` and `nieuwe-waterweg`: Hoek van Holland to Botlek, 16.9 km, with the Maeslant barrier;
- `nieuwe-maas`: Botlek to Kinderdijk, 23.5 km;
- `oude-maas-west`: Botlek to the Spui's top, 11.3 km.

That is 51.7 km and one junction inside the block, at Botlek.

Since #153 (1 Dec 2026), the network cuts the same water into more channels. The Nieuwe Maas is cut at the Waalhaven and at the Hollandsche IJssel's mouth, and the Oude Maas at the Hartelkanaal's mouth. `experiment.py` carries the cuts:
- the block is the same water, plus the Hollandsche IJssel at the Kinderdijk cut, a dead end walled at Gouda;
- the Hartelkanaal joins the block at a single-layer port, so its sea water enters the upper layer;
- the port's basins at Botlek and the Waalhaven, pools on junctions inside the block, are left out of the layered runs.

The cuts are at existing network nodes (Kinderdijk and the Spui's top), so each port is "at a node" (#178), and the network's remaining channels are unchanged. #178's rule for placing them: a cut is placed upstream of the salt's historical drought maximum, so that no what-if pushes the wedge past it. What must stay inside is the *lower layer*. Salt in the upper layer crosses a single-layer seam correctly. Salt reached Kinderdijk (41 km) in Nov 2026 (95th percentile 1761 mg/L). Kinderdijk measures at one depth only, so its record cannot say whether that salt came as a wedge. Brienenoord's bridge (34.5 km) measures at two depths since 1985 and Lekhaven (24.5 km) at three since 1995 (section 10). In Aug 2022 Brienenoord's two sensors differed little (section 2): by then the salt was mostly mixed through the depth. So a lower layer reaching Kinderdijk is unlikely. Those two records, drought by drought, are the test of where the lower layer ends. If a what-if takes it past Kinderdijk, the cut moves up the Lek and the Noord (question 8).

### The cut, from the data

**The rule** (the owner's, item 4 of section 0), made exact:
- a day is mixed top to bottom when the day's median, over readings taken at the same moment, of the deepest sensor's chloride over the shallowest's is at most 1.1;
- a day counts with at least 72 paired readings (half a day's);
- the cut goes where the water is mixed on at least 95% of days, June to October.

The 1.1 and the 95% are FDMR's choices. `experiment.py cut` computes it, and its results are in `tools/validation/salt_wedge/results.json`.

| Station (km from Hoek van Holland) | 2018: days, share mixed, median ratio | 2022: days, share mixed, median ratio |
|---|---|---|
| Hoek van Holland (0) | no record at two levels | 79, 0%, 1.58 |
| Spijkenisse, Oude Maas bridge (21.0) | 87, 39%, 1.16 | 52, 4%, 1.39 |
| Rotterdam, Lekhaven (24.5) | 37, 8%, 1.17 | 149, 7%, 1.18 |
| Rotterdam, Brienenoordbrug (34.5) | 153, 92%, 1.05 | 124, 100%, 1.03 |

**The result.** Brienenoord's bridge is the first station landward where the water is mixed on nearly all days: 96% of the two summers' 277 days together. Lekhaven, 10 km seaward, is mixed on fewer than one day in ten. So the data put the cut at Brienenoord, 34.5 km, "below Rotterdam" in the owner's words; the Kinderdijk node, 40.4 km, is the other run.

On the Oude Maas, the Spijkenisse bridge is layered on most days and no station further up measures at two levels. So the cut stays at the Spui's top, 28.2 km.

The experiment's runs at both cuts are scored on the same stations (section 8). Brienenoord's sensors then lie in the network at the Brienenoord cut, and in the block at the Kinderdijk cut.

### Its descriptor

```toml
[block]
id = "nieuwe-waterweg"
type = "estuary-1d-layered"
contract = "0.1"
dims = 1

[block.laws]
flow = "two-layer-shallow-water"
interface = "interfacial-quadratic-stress"
entrainment = "entrainment-velocity"
"salt-exchange" = "interfacial-salt-exchange"
"unstable-interface" = "instability-mixing"
salinity = "two-layer-advection-dispersion"
"salinity-from-chloride" = "knudsen-chlorinity"
vertical = "two-layer"

[[block.port]]
id = "sea"
joins = "boundary:tide:rws-hoekvanholland"
role = "takes-level"
layers = { scheme = "two-layer" }
quantities = ["level", "discharge", "layer_thickness", "interface_level", "salinity"]

[[block.port]]
id = "kinderdijk"
kind = "node"
joins = "tidal:node:kinderdijk"
role = "takes-level"
layers = { scheme = "two-layer", remap = "conservative-overlap" }
quantities = ["level", "discharge", "salinity", "parcels"]

[[block.port]]
id = "spui-top"
kind = "node"
joins = "tidal:node:spui-top"
role = "takes-level"
layers = { scheme = "two-layer", remap = "conservative-overlap" }
quantities = ["level", "discharge", "salinity", "parcels"]
```

The network's side of each landward port is single-layer and `takes-flow`, as the contract's roles pair them (section 4). The quantities are the registry's (`contract/quantities.toml`): `layer_thickness` and `interface_level` exist already, and nothing new is needed.

### What crosses each port

| Port | Scheme | Given to the block | Returned by the block |
|---|---|---|---|
| sea (Hoek van Holland) | two-layer | the level (measured, then Rijkswaterstaat's forecast); on inflow, each layer's salinity from the station's sensors at 2.5, 4.5 and 9 m below NAP, by depth | each layer's discharge, thickness and salinity; the interface's level |
| Kinderdijk, the Spui's top | two-layer on the block's side, single on the network's | the node's level; on inflow into the block, the network's salinity at the node, into the upper layer | the total discharge as an interval total over the network's step; the salt it carries, as a mass total; parcels |

**At a landward port, two layers meet one.** The remapping is the contract's `conservative-overlap` (section 3), as the Bay's join already uses it:
- leaving the block, both layers' water and salt are summed: the network's node gets the total volume and the total salt mass, so its concentration is the flux-weighted mean;
- entering the block, the network's water joins the upper layer;
- if the lower layer reaches a cut, the remap still conserves everything, but the wedge is being cut off. The block raises #181's "salt reaching a seam" flag, and the run says so.

**Inflows and outflows are separate terms.** At a node, the block's inflow and outflow each carry their own salt, as the transport block gives them apart (`node_inflow`, `node_outflow`). Netting them lost a salt before (#173, fixed in d216bec).

### The junction at Botlek

Inside the block, three two-layer channels meet. Per layer, volume and salt are conserved at the junction. The surface level is common to all three, as in the network's junctions. So is the interface's level: the lower layer's pressure must match, as the surface's does. The layers' salts mix by flow at once, as the network's junctions do. Momentum is not carried through the junction, as in the network. Whether a common interface is right where a 19 m deep channel meets a 13 m one is question 9. A sill can hold the interface apart from one side to the other (internal hydraulic control, Schijf and Schönfeld pp. 323-324).

### The Maeslant barrier

The barrier stands in `nieuwe-waterweg-mouth`. Open, it is not in the water. Closed (a storm surge above its closing level, `tidal.toml` [gates]), both layers' flow through it is zero, as the network's gate makes the single layer's.

## 6. The sea's boundary

At Hoek van Holland:

1. **The level** is given: Hoek van Holland's measured level, then Rijkswaterstaat's forecast, as the network takes it today.
2. **Ebb.** Where the upper layer leaves and the flow there is internally subcritical, the mouth is held at internal critical flow: the composite Froude number G² = F1² + F2² = 1 (Krvavica et al., eqs. 29-30, p. 54). This is Schijf and Schönfeld's condition at the mouth of an arrested wedge (p. 324), with both layers moving. Where the flow is already supercritical, the internal waves all leave, and nothing more is given.
3. **Flood.** Water entering takes the sea's salinity by layer: the sensors above the interface give the upper layer's, those below it the lower layer's, by the contract's overlap rule. Hoek van Holland's sensors reach only 9 m below NAP, and the bed is 18 m below. So the lower layer's inflow takes the deepest sensor's reading, and the assumptions page lists that as an assumption (question 10). That sensor is already near the sea's own water (a median 15 514 mg/L over 13-27 Nov 2026, at most 18 247), so the error is likely small on the flood. It is larger on the ebb's last hours, when the 9 m sensor may lie in the upper layer.
4. **The external tide** enters through the level alone, as in the network. The internal waves' condition (2 or 3) is set by the characteristics: one condition per incoming characteristic.

## 7. Numerics

### The scheme, as built

The design first chose Castro et al.'s Q-scheme (2004), as Krvavica et al. implement it (2017, eqs. 11-25). With N layers it needs a 2N by 2N Roe matrix decomposed at every face and step, and its eigenvalues turn complex wherever the layers' shear is strong (Krvavica et al., p. 53).

So the block uses instead the scheme of our own flooded-area block (`fdmr_math::shallow2d`), carried to layers:
- **Arakawa's C grid:** each layer's area and salt at cell centres, its velocity on the faces between cells.
- **Explicit stepping,** momentum first and then the areas with the new velocities. Momentum is carried by first-order upwind differences along each face's line.
- **The pressure** on a layer at a face is the difference of the two columns' hydrostatic pressure at the layer's mean level. This is exact for the two-layer terms of section 4. It needs no eigenvalues, and still water over an uneven bed stays still to round-off (`still_layers_over_an_uneven_bed_stay_still`).
- **A layer on one side of a face only** pushes where it stands above the other side's bed. Below, the bed holds it: the toe's rule of Krvavica et al. (p. 53).
- **The stresses** between layers, on the banks and on the bed are taken implicitly, a tridiagonal system across the layers at each face. They use the layer's mean area on the face's two sides. Using the upwind side's area held the toe back: there that side's area is a film.
- **A layer's flow** through a face uses the two sides' mean area where both hold the layer, and the upwind side's where only one does. With upwind areas everywhere, a flow that swings to and fro carried a net flow landward (from the thicker side on the flood, the thinner on the ebb), and the test's wedge crept 4% too long. A cell never gives a layer more water than it holds, so areas stay at or above zero.
- **Water and salt are conserved to round-off:** everything that crosses a port is summed, in and out apart (`water_and_salt_crossing_the_ports_balance_what_the_block_holds`).
- **The step** holds the fastest external wave to a Courant number of 0.7.

The salt in each layer is carried upwind (first order) on the layer's face flows, with QUAL's dispersion λ|Q|/dx per layer. The design's flux limiter is left for later; numerical diffusion is the price meanwhile. Entrainment, exchange and the instability mixing are applied cell by cell after each substep.

Where the layers' shear passes the long-wave limit, (Δu)² > g'(h_k + h_k+1), the cell is counted as unstable and its exchange is raised by `instability_exchange` (section 4).

**Why not inside the network's Preissmann system** (a `shares` port, as #178 prefers):
- an implicit two-layer Preissmann scheme can be written, but it does not capture internal jumps;
- the toe (a layer appearing and vanishing) and the loss of hyperbolicity are both singular for a Newton solve;
- Krvavica et al.'s results rest on the explicit, shock-capturing form.

So the block steps apart from the network, as #178's notes allow where a finer block must, and its fluxes cross as interval totals (contract section 5).

### Grid and time step

- **Grid (the design):** cells of 100 m along the channels, 517 cells over the block's 51.7 km. The experiment's runs use 200 m (260 cells) to keep the fits' cost down. Krvavica et al. used 10 m in a 1 km estuary (p. 54). The Nieuwe Waterweg's wedge is 10-20 km long and its toe moves about 9 km a tide, so 100 m puts 100 or more cells along it. The grid is to be checked by halving: the toe's excursion and the stations' scores must not change by more than a stated amount.
- **Time step:** the external wave limits it. The speed is √(gH) plus the flow, about 15 m/s in 19 m of water. At a Courant number of 0.8 on 100 m cells, the step is about 5 s, so about 55 substeps in each of the network's 300 s steps.
- **Cost, measured:** on 200 m cells with 2 layers, coupled to the network, 11-17 s of CPU per simulated day on one core of this development PC (WSL; 8 days in 88 s at first, and 17 s a day over the test fortnight); 3 layers take about 21 s a day (section 8). The network's own share is under a second. The rest is the block, about two block steps per network step while the ports are iterated. It goes in `docs/run-times.md` once it is measured on the model runner.

### Coupling to the network each step, as built

The network steps every 300 s by Preissmann's scheme with Newton's method; the block steps every 9 s or so (200 m cells). Within each network step (`fdmr_plugins.layered.Coupled`):

1. Both are saved (`save`, added to the solver's binding for this).
2. The network steps with a guess of each port's flow as an inflow at its node (the block's flow over the step before).
3. The block steps over the same 300 s, each landward port given its node's level going linearly from the step's start to the network's end, with all the water there in the top layer at the network's salinity.
4. If any port's water differs from the guess by more than 1% of what crossed, both go back and step again with the guess moved 70% of the way to the block's flow. At most four tries are made; on the network's fortnights the mean was about two.
5. **What still differs is carried:** the network takes it on top of its next step's flow. Over a run, the water the network took and the water the block passed differ only by the last step's carry (`test_coupled_ports_pass_the_water_the_network_takes`).

The design's characteristic relation (the port's flow as a function of the node's level inside the network's Newton system) was not needed for this. It is the next step if the iteration misbehaves.

The transport block takes each port's salt as interval totals, inflow and outflow apart:
- the block's outflow carries its summed salt in;
- the network's outflow into the block carries the node's water;
- they are given to the transport as separate terms (`node_inflow` with its load, `node_outflow`), as #173's fix requires.

### Conservation, checked

- Volume and salt are each conserved by the block, junction included, to round-off (the block's test).
- Across a coupled port, the water agrees over a run up to the last step's carry (the coupling's test, against a toy network of two ponds).

## 8. Validation

### Standard problems (tests, before any field data)

1. **The arrested wedge** of section 4: the length within 2% of Schijf and Schönfeld's, for F0 = 0.1, 0.2 and 0.4 (74.4, 15.5 and 2.1 km at H = 16 m, ε = 0.0244, c_i = 1e-3). Also the interface's thickness at the mouth: h1 = H F0^(2/3).
2. **The wedge expelled** for F0 ≥ 1 (Schijf and Schönfeld, p. 325).
3. **Water at rest stays at rest** over an uneven bed with an interface, a wedge toe and a dry lower layer: velocities below round-off after a day.
4. **Internal waves travel at the internal wave speed** of linear two-layer theory (Schijf and Schönfeld's c_i±, p. 322) in a flat channel, within 2%.
5. **Conservation:** volume and salt per layer, and in total, through the junction and across the ports, over a tide with entrainment and exchange on.
6. **The toe** advances and retreats over a sloping bed without spurious water appearing in dry cells (Krvavica et al.'s extended C-property, p. 53).
7. **A single layer is the network's channel:** with the lower layer absent everywhere, the block's flow, level and salt equal the network's on the same channel within its tolerances.

### Against the measurements

Fit on one fortnight, judge the next, held out, as `tools/validation/rhine_meuse_tidal/check.py` does. Fitted: c_i, E and k_s, three numbers for the block. The network keeps its fitted Manning's n.

**Measures, at every sensor.** A sensor at a fixed level z below NAP is in the upper layer when z is above the model's interface there, and in the lower layer when below. The model's value at that sensor and time is that layer's salinity. Per sensor:
- RMSE, bias and Willmott's skill of chloride;
- the median and 95th percentile, model against measured.

Per station:
- **the stratification:** the deepest sensor less the shallowest, its median and 95th percentile, model against measured. A single layer scores zero here by construction, which is the point;
- **the depth mean:** the mean over the station's sensors. This is the very measure the network's check uses today, so the two runs compare like for like.

**On the validation page**, as #179 asks:
- the two-layer run is scored beside the single-layer run at the same stations and fortnights;
- the single-layer run with its 3 km dispersion length (`network-advection-dispersion`) is the plain run;
- the page shows both, per station, with the stratification row empty for the single layer;
- adopted by choice: the region's descriptor names the block where it wins.

**Periods, as run.** The owner asked for the constants to be set on some years and scored on others, for example set on 2018 and scored on 2022. The records decided otherwise:
- Hoek van Holland's sensors, which give the block's sea its layers, have no readings at two levels in summer 2018 (only the 9 m sensor in September and October).
- In 2022 they are complete in June and October and patchy in July to September.
- The Waal's discharge at Millingen, the network's inflow there, starts only in late 2025. Before it, the experiment takes Tiel's discharge 12 h later (Tiel is 36.9 km above Gorinchem, Millingen 83.4 km: the region's 27 h lag scaled by the distance).

So the constants are set on **1-15 Oct 2022** and scored on **13-27 Nov 2026**, the network check's own held-out fortnight. Both follow a 7-day spin-up from fresh water.

The design's other periods are still to run:
- the summer droughts (the toe's farthest reach), now the cut is settled;
- a high flow;
- de Nijs et al.'s survey of 11 Apr 2006 (a toe moving 11 to 20 km near the bed at a Rhine flow of about 4000 m³/s): within the sea's sensors' record (from 1989), and a held-out check of the toe's motion.

The settings searched, one at a time in this order, the rest held (`GRID` in `experiment.py`), each kept at the value with the lowest median RMSE over the block's sensors on the training fortnight:
- λi (c_i) in {1e-4, 5e-4, 2e-3}, from 5e-4 (section 4a);
- k_s in {1e-5, 1e-4, 1e-3} m/s, from 0;
- E in {0, 1e-4, 1e-3}, from 0;
- the instability exchange in {0, 1e-3, 1e-2} m/s, from 0.

Manning's n stays the network's fitted 0.038, and the dispersion within each layer is left at 0.

**Windy days** are the third of each fortnight's days with the most wind, by the day's mean speed at Hoek van Holland (FDMR's choice).

### Results, 13-27 Nov 2026 (held out)

**The constants fitted** on 1-15 Oct 2022, the same for 2 and 3 layers: λi = 1e-4, k_s = 1e-5 m/s, E = 1e-4, no instability exchange.
- On the training fortnight, λi barely mattered: over 1e-4 to 2e-3 the median RMSE moved by 2 mg/L. The exchange and entrainment moved it by up to 90 mg/L (2 layers) and 210 mg/L (3 layers).
- The best training medians were 1 218 mg/L (2 layers) and 1 102 mg/L (3 layers).

**The summary**, medians over the block's nine sensors (Lekhaven 3, Brienenoord 2, the Spijkenisse bridge 3, Beerenplaat 1), chloride in mg/L. The Kinderdijk sensor lies in the network in every run and is left out of the medians.

| Run | Median RMSE | windy days | calm days | Willmott's skill |
|---|---|---|---|---|
| Single layer (the network) | 2 047 | 2 619 | 1 390 | 0.69 |
| 1 layer, cut at Kinderdijk | 3 494 | 4 413 | 2 284 | 0.46 |
| 1 layer, cut at 34.5 km | 3 494 | 4 413 | 2 284 | 0.46 |
| 2 layers, cut at Kinderdijk | 2 251 | 2 489 | 1 645 | 0.68 |
| 2 layers, cut at 34.5 km | 2 260 | 2 539 | 1 645 | 0.68 |
| 3 layers, cut at Kinderdijk | 1 632 | 2 040 | 1 220 | 0.83 |
| 3 layers, cut at 34.5 km | 1 634 | 2 019 | 1 223 | 0.83 |

**Per sensor**, RMSE over all days (mg/L; the level is cm on NAP):

| Sensor | Single | 1 layer | 2 layers | 3 layers | 2 layers, 34.5 km | 3 layers, 34.5 km |
|---|---|---|---|---|---|---|
| Lekhaven −250 | 2 047 | 3 465 | 2 251 | 1 622 | 2 260 | 1 634 |
| Lekhaven −500 | 2 278 | 3 689 | 2 483 | 1 864 | 2 490 | 1 868 |
| Lekhaven −700 | 3 008 | 4 413 | 3 200 | 2 569 | 3 205 | 2 572 |
| Brienenoord −250 | 1 054 | 1 657 | 1 555 | 1 346 | 1 533 | 1 282 |
| Brienenoord −650 | 1 229 | 1 843 | 1 743 | 1 535 | 1 722 | 1 477 |
| Spijkenisse bridge −250 | 1 861 | 3 494 | 2 087 | 1 632 | 2 075 | 1 610 |
| Spijkenisse bridge −450 | 2 186 | 3 811 | 2 433 | 1 964 | 2 421 | 1 945 |
| Spijkenisse bridge −900 | 3 499 | 5 041 | 3 486 | 2 747 | 3 475 | 2 731 |
| Beerenplaat −200 | 1 041 | 1 938 | 1 391 | 1 003 | 1 380 | 986 |
| Kinderdijk −500 (network) | 456 | 681 | 675 | 649 | 633 | 528 |

The 1-, 2- and 3-layer columns are at the Kinderdijk cut. Every number, with the bias, the windy and calm days, the stratification and the depth mean, is in `tools/validation/salt_wedge/results.json`.

**What the scores say.**
- **Three layers beat the single layer** at 7 of the 9 sensors and in the median, by a fifth (1 632 against 2 047 mg/L), on windy and calm days alike. Lekhaven's windy days gain most (−250: 1 371 against 2 500).
- **Two layers do not.** They are worse than the single layer at 8 of the 9 sensors, and level at the ninth.
- **One layer is much worse** (3 494). The block carries no dispersion along the channel (it is set to 0), while the network carries its fitted dispersion. So one layer shows what that dispersion supplies. Part of the layered runs' gain is their exchange flow doing the dispersion's work.
- **Every run is too fresh.** The bias at Lekhaven is −1 570 to −2 400 mg/L for the single layer and −1 270 to −2 100 for 3 layers. The network shares this deficit, so it is not the block's alone.
- **Brienenoord is worse in every coupled run** (its −250 sensor: 1 282-1 657 against 1 054), and so is Kinderdijk outside the block (528-681 against 456). Less salt crosses the block's landward port than the network's dispersion carries.
- **The two cuts score alike**, within 1% in the median. Brienenoord scores better when it lies in the network (the 34.5 km cut).
- **No run stratifies at the sensors.** The model's stratification, deepest sensor less shallowest, has median 0 at all three stations. Measured, the medians are 435 mg/L at Lekhaven, 10 at Brienenoord and 140 at the Spijkenisse bridge. The 95th percentile is 0 too, except at the Spijkenisse bridge with 3 layers (9 210-9 260 against 5 300 measured).

**Why the stratification is missing.** The interfaces were followed over the test's first 3 days and its 7-day spin-up:
- **At Lekhaven** (bed −15.3 m NAP), the lowest interface lay at a median −11.8 m with 2 layers. Even at its highest tenth it was −10.1 m. With 3 layers, the upper interface's median was −10.8 m and its highest tenth −9.0 m.
- The sensors are at −2.5, −5 and −7 m, so all three sit in the top layer, and the salt lies in a lower layer too thin and too deep.
- **At the Spijkenisse bridge** (bed −14.6 m), the 3-layer upper interface rose above the −9 m sensor in about a tenth of the records. Those are the only times a sensor sees the salt below.
- **At Brienenoord** (bed −8.6 m), the lower layers stayed empty: the modelled wedge never reached 34.5 km.

The measured stratification at Lekhaven reaches the −2.5 m sensor, so the field's salt is spread higher than the block's interface. The next runs follow from this:
- the Richardson-number laws of section 4a, which thicken the middle layer where shear is strong;
- the numerical-mixing test;
- an entrainment search finer than 0 / 1e-4 / 1e-3;
- the sea's interfaces taken from the profile rather than fixed midway between the sensors.

**Cost.** Each test run is a 21-day run on 200 m cells, from one core of this development PC under WSL:
- 2 layers: 350-365 s of CPU, about 17 s per simulated day;
- 3 layers: 420-480 s, about 21 s per simulated day.

The port iteration took 2.0-2.1 tries per network step on average.

### The flag

#181's stratification flag (Fischer's estuarine Richardson number per channel) can be scored on the same data: it should be on in the block's reach and off upstream of the lower layer's end.

## 9. What is region-neutral

The block knows no place. Everything regional is in its descriptor and the region's files:
- the channels' geometry, from the network's sections;
- the ports and their joins;
- the sea's boundary series and sensors' depths;
- the fitted c_i, E and k_s, each with its source.

The engine's parts are general:
- the equations and the scheme;
- the toe, the junction and the coupling;
- the laws, registered once in the maths register under `estuary-1d-layered`.

**Brought to the Bay-Delta:**
- **Where:** Carquinez Strait and Suisun Bay. They are partly stratified at high outflow (#181) and lie between the Bay's mesh and the Delta's network. A two-layer block there would join the Bay's port, which publishes three sigma layers (#122), and the Delta's network at its western nodes.
- **The sea port becomes a join to the Bay.** The Bay's three layers are remapped to two by the same `conservative-overlap` law, at the model's interface. That is a remap the contract already describes, so it needs no new kind of join.
- **What must be fitted again:** c_i, E and k_s. The Rhine-Meuse's values are not the Bay's, and the page says so.
- **What differs:** the Bay's tide range and currents are larger relative to the river. So the instability mixing (section 4) will be on more of the time, and the block may spend much of a tide nearly well mixed. That is a result to be found, not assumed. Where it is mixed most of the time, the plain single-layer channel is the right block, and #181's flag says where.

## 10. The data

All of it is Rijkswaterstaat's, public and keyless, through the WaterWebservices API (DDAPI 2.0, ref:rws_ddapi), the same service the model reads live.

**Fixed stations at several depths.** Rijkswaterstaat's catalogue (read 30 Nov 2026) lists chloride, conductivity or salinity at about 100 places in and around the Nieuwe Waterweg, the Nieuwe Maas, the Oude Maas, the Lek and the Hollandsche IJssel. Many are on the Hollandsche IJssel and the Lek. The stations on the wedge's path, counted by `tools/validation/salt_wedge/profiles.py inventory` (30 Nov 2026), are below. Levels are below NAP (fixed levels, not depths below the moving surface). Readings are every 10 minutes where they are continuous.

| Station (code) | km from Hoek van Holland | Chloride sensors, m below NAP | Years | Readings per sensor |
|---|---|---|---|---|
| Hoek van Holland (`hoekvanholland`) | 0 | 2.5, 4.5, 9 | 1989-2026 | 2 027 066 |
| Nieuwe Waterweg, buoy NW2 (`nieuwewaterweg.meetboeinw2`) | 15.0 | 3, 6, 9, 11 below the surface | 1997-1999 | 62 496 |
| Rotterdam, Lekhaven (`rotterdam.lekhaven`) | 24.5 | 2.5, 5, 7 | 1995-2026 | 1 631 527 |
| Rotterdam, Brienenoordbrug (`rotterdam.brienenoordbrug`) | 34.5 | 2.5; 6.5; 8 | 1978-2026; 1985-2026; 1979-1984 | 2 445 680; 2 078 787; 279 489 |
| Kinderdijk (`kinderdijk.lek`) | 41.0 | 5 only | 2025-2026 | 69 554 |
| Spijkenisse, Oude Maas bridge (`spijkenisse.oudemaas.brug`) | 21.0 (by Botlek) | 2.5 and 9; 4.5 | 1978-2026; 1989-2026 | 2 411 029; 2 023 252 |
| Spijkenisse, Beerenplaat (`spijkenisse.beerenplaat`) | 27.5 (by Botlek) | 2 only | 1993-2026 | 1 739 527 |
| Krimpen aan de IJssel, Hollandsche IJssel (`krimpenaandeijssel.hollandscheijssel`) | off the block | 4; 5.5 | 1991-2026; 1993-2026 | 1 928 855; 1 806 487 |

- Every sensor with chloride also has conductivity.
- Hoek van Holland's sensors have salinity as well since 2025.
- The distances are along the network's channel lines (`tidal.json`), to the nearest 0.5 km.
- The Oude Maas's are through Botlek, 16.9 km up.
- Maassluis (11.5 km), Vlaardingen (19.0), Pernis (22.0) and Hoogvliet (18.5 on the Oude Maas) have no continuous sensors in the API, only the bottle samples below.

**How much.** On the wedge's path, five stations measure chloride at two or more fixed levels every 10 minutes: Hoek van Holland, buoy NW2, Lekhaven, Brienenoord's bridge and Spijkenisse's bridge. Together they hold about 23 million readings, some 435 sensor-years. The long records are complete year by year: 52 560 readings a year at each sensor in 2025, one every 10 minutes. They cover the droughts of 2018 and 2022 and the high flows between. Only buoy NW2, in the middle of the Nieuwe Waterweg, measured deeper than 9 m, and only in 1997-1999. In 2015 a few ship profiles (0.5 to 10 m below the surface) were taken at Nieuwe Maas km 993, Lek km 988 and Noord km 983, one or two each.

**Older records.** Rijkswaterstaat's monitoring also took bottle samples 1 m below the surface (`WATSGL`): one to two a month from 1960 to 1992 at Maassluis, Vlaardingen, Pernis and Hoogvliet, and to 2026 at Maassluis and Brienenoord. A few samples in 1976 were taken 1 and 2 m above the bed. These are useful for long-term means but not for the wedge's motion.

**Not in the API.** Vertical profiles from ships, such as de Nijs et al.'s 2006 survey, are not in WaterWebservices. They would be had from Rijkswaterstaat or Deltares on request (question 11).

**How to fetch.**

    python tools/validation/salt_wedge/profiles.py inventory --json <file>
    python tools/validation/salt_wedge/profiles.py fetch rotterdam.lekhaven 2026-10-30 2026-11-27 --out <file.csv>

- `inventory` counts readings per station, quantity, depth and year (one request per station and quantity, about a minute each).
- `fetch` writes one station's readings over a period as a CSV, each depth kept apart (in 30-day requests).
- Nothing is written into the repository.

A sample: Lekhaven on 20 Nov 2026 gave 145 readings at each of 2.5, 5 and 7 m below NAP. Chloride ranged 563-3648 mg/L at the top (median 2202) and 904-5268 mg/L at the bottom (median 3153). The bottom read a median 1.49 times the top, and 1.06 to 2.35 times it for 90% of the readings.

## 11. Order of work

Done (1 Dec 2026):
1. The owner settled the open questions (section 0).
2. The prototype in the Rust solver behind the feature `layered` (`fdmr-math`, on by default in `fdmr-py`). Its tests: the arrested wedge, still water over an uneven bed, conservation across the ports with every process on, and the wind on one layer and on the top of two.
3. The block on the Rhine-Meuse network, coupled and iterated at its ports, run with 1, 2 and 3 layers beside the single-layer run, at both cuts (section 8).

Next:
4. The standard problems not yet written as tests: the wedge expelled at F0 ≥ 1, the internal wave's speed, the toe on a sloping bed, and a single layer matching the network's channel.
5. The scores on the validation page (`validation/checks.toml`), and the run time on the model runner in `docs/run-times.md`.
6. The interface too deep at Lekhaven (section 8): the Richardson-number laws of section 4a, coded in the block (Grubert's and the refitted eq. 32 for 2 layers; the stratification-over-shear law, the Riδ switch and marginal stability for 3; Arita and Jirka's friction), the numerical-mixing test, a finer entrainment search, and the sea's interfaces from the profile.
7. Scoring by discharge and by ebb and flood; a resolution study (100 m cells).
8. The droughts, a high flow and de Nijs et al.'s survey; the port basins as side basins; the Rječina's surveys as a field benchmark for the block.
9. Adoption by the owner's choice; then Carquinez and Suisun.

## 12. Open questions for the owner

Asked 30 Nov 2026; answered or decided 1 Dec 2026 (section 0). Kept as asked, for the record.

1. **Dynamic two-layer, not Fischer's prescribed wedge.** This design solves the layers' momentum so that the wedge moves in what-ifs. Fischer's 1975 model prescribes the shape from measurements and is cheaper and well proven for transport. It cannot follow a changed channel or flow, by its own caveat (p. 8). Is the dynamic form the right first block?
2. **Stepping apart from the network.** The block is explicit on about 5 s steps beside the network's implicit 300 s steps. It is joined by a characteristic relation and iterated interval totals (section 7), not solved inside one Newton system as #178 prefers. Is that acceptable for the first block?
3. **Fitted, constant laws first.** c_i, E and k_s constant per block, fitted on a fortnight, as Manning's n is. Or should a Richardson-number law be in from the start? That waits on reading the papers (question 6).
4. **Mixing where two layers cannot hold.** When the layers' shear passes the double-critical value, the block mixes them by a law (`instability-mixing`) and flags it, rather than adding friction (section 4). Its rate is a new fitted number. Agreed?
5. **Sublayers.** Fischer split the upper layer into sublayers because it was itself stratified (p. 5). Lekhaven's sensors suggest both layers are graded here. Start with two layers and add sublayers if the stratification measure says so?
6. **The papers behind paywalls.** Arita and Jirka (1987), Sargent and Jirka (1987), Ellison and Turner (1959), and Fischer et al. (1979, the stratified-flow chapters) hold the candidate entrainment and friction laws. Can the owner supply copies? *Outcome, 1 Dec 2026:* the first three cannot be obtained; their laws are used as open sources quote them (section 4a). Fischer et al. will come as page photos.
7. **The port basins.** Schijf and Schönfeld put storing basins first among the Dutch estuaries' agents of salt intrusion (pp. 331-333), and #153 found the network's harbours missing. Should the block add the harbours as two-layer side basins in its first version, or after the plain block is scored?
8. **The cuts.** Kinderdijk and the Spui's top, unless the drought records show the lower layer passing them; then the block grows up the Lek and the Noord. Or the opposite: Brienenoord's sensors in Aug 2022 suggest the salt above Lekhaven is mostly mixed through the depth, so the two-layer block might end below Rotterdam with the single-layer network above it. That is a shorter block, and a seam the salt does cross. Kinderdijk, and the drought records to decide?
9. **The junction at Botlek.** A common interface level across the junction is the simplest rule. A sill or a depth change can hold the interface apart from one side to the other. Start with the common level?
10. **The sea's lower layer.** Hoek van Holland measures only to 9 m below NAP, half the depth. Take the deepest sensor for the lower layer's inflow, or use a North Sea value from another station (Noorderdam, the Beerkanaal and the Maasvlakte stations offshore also measure salinity)?
11. **Ship profiles.** Should we ask Rijkswaterstaat or Deltares for survey profiles (such as de Nijs et al.'s) to check the interface's height, not only the fixed sensors?

## References

- ref:fischer1975pp917: Fischer (Part I) and Stoner, Haushild and McConnell (Part II), 1975, USGS Professional Paper 917.
- ref:schijf1953: Schijf and Schönfeld, 1953, Rijkswaterstaat's two-layer theory.
- ref:krvavica2017: Krvavica, Kožar, Travaš and Ožanić, 2017, the two-layer finite-volume solver and the Rječina.
- ref:castro2004twolayer: Castro et al., 2004, the two-layer Q-scheme in irregular channels (through Krvavica et al.).
- ref:krvavica2018roe: Krvavica, Tuhtan and Jelenić, 2018, a closed-form Roe matrix (not read).
- ref:denijs2011: de Nijs, Pietrzak and Winterwerp, 2011, the Rotterdam Waterway's wedge surveyed.
- ref:arita1987, ref:sargent1987, ref:ellison1959: entrainment and friction laws and laboratory wedges (not obtainable).
- ref:krvavica2016efm: Krvavica, Travaš and Ožanić, 2016, the Rječina's friction and entrainment, and the laws quoted from it.
- ref:grubert1990, ref:cenedese2010: entrainment laws, used as quoted (not read).
- ref:sorgard1990, ref:sorgard1991, ref:macdonald2004: field friction at stationary and tidal wedges, and the three-layer model.
- ref:yang2019wedge, ref:holleman2016, ref:ralston2017mixing: the shear layer above the interface, marginal stability, and numerical mixing.
- ref:knmi_uurgegevens, ref:wu1982wind: the wind and its drag.
- ref:unesco1981: the equation of state.
- ref:vanleer1974, ref:sweby1984: the flux limiter.
- ref:rws_ddapi, ref:rws_bodemhoogte: Rijkswaterstaat's measurements and bed.
