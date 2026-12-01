# The two-layer salt-wedge block: design

A design for the first two-layer block, an `estuary-1d-layered` block (contract section 6), tried on the Rhine-Meuse's Nieuwe Waterweg and Nieuwe Maas and then brought to the Bay-Delta (#179, the owner's decision of 1 Dec 2026). Nothing here runs yet. The data to test it are listed in section 10, with the script that fetches them.

Status: a design for the owner to settle. The open questions are in section 12. No prototype has been written: the choice of numerics (section 7) and its coupling to the network depend on questions 1 to 3.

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

Two layers along a channel. The **upper layer** (1) is the river's water with what it has entrained. The **lower layer** (2) is the wedge. Distance x runs along the channel; t is time.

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
- K_k is each layer's along-channel dispersion. In the first version it is the network's law (QUAL's λ|Q|/dx, per layer).

**The laws for w_e, k_s and c_i** are the block's open physics. No law for any of the three is established for a real estuary: Fischer said so of entrainment (p. 3), and Krvavica et al. had to fit c_i. The first version takes each as a constant per block, fitted on a training fortnight and judged on the next, as the network's Manning's n and dispersion length are:

| Law (for the maths register) | Form | Value | Source |
|---|---|---|---|
| `interfacial-quadratic-stress` | τ_i = ρ1 c_i \|Δu\| Δu | c_i fitted; Krvavica et al. found 2.5e-4 to 1.3e-3 in the Rječina (p. 57) | ref:schijf1953, ref:krvavica2017 |
| `entrainment-velocity` | w_e = E \|Δu\| | E fitted; the Duwamish's w_e was 9e-6 to 3e-5 m/s (Part II, p. 17) | ref:fischer1975pp917 |
| `interfacial-salt-exchange` | k_s, a constant | fitted | (FDMR: Lekhaven's profiles) |

Laws that depend on the layers' Richardson or Froude number are candidates once read: Ellison and Turner (1959, ref:ellison1959), and Arita and Jirka (1987, ref:arita1987), whose part I is titled for exactly these two laws. Both are behind paywalls and not yet read (question 6).

**The toe.** Where the lower layer thins below a set thickness, the cell holds the upper layer alone. Its lower velocity is set to zero and its lower volume is kept, so mass is conserved. The lower layer's front advances only once it is thicker than the bed's step to the next cell (Krvavica et al., eqs. 27-28, p. 53, after Castro et al. 2005). The toe is then the last cell with a lower layer. It moves because the equations move it, not because a curve says so as in Fischer's model.

**Where two layers cannot hold.** The two-layer system loses hyperbolicity when the shear between the layers is strong: the long-wave speeds become complex (Krvavica et al., p. 53). Schijf and Schönfeld (p. 328) take this to be the corruption of Dutch wedges on the ebb: past the double-critical velocity, an interface can no longer exist. The block treats it as physics, not as a numerical fault:
- in a cell and step where it happens, the layers are mixed toward one another at a rate given by a law, `instability-mixing` (question 4), which moves salt as k_s does and makes no momentum;
- the cell is flagged, and counted on the assumptions page beside #181's stratification flag.

Adding friction in only those cells (Castro et al. 2011, in Krvavica et al., p. 53) is the numerical alternative. It keeps the system hyperbolic but mixes nothing, and Lekhaven's sensors show that the layers do mix.

### The arrested wedge: the analytic check

Take a flat, rectangular channel of depth H, the lower layer at rest, no entrainment, and a river's flow per unit width q. Then F0² = q² / (εgH³) is the densimetric Froude number of the river's flow over the full depth. The upper layer is critical at the mouth, h1 = H F0^(2/3) there (Schijf and Schönfeld, p. 324). Combining the two layers' momentum, with the surface's own slope left out (a rigid lid):

    dh1/dx = − c_i F1² H / (h2 (1 − F1²)),   F1² = q² / (εg h1³)

Integrated from the mouth to the toe, the wedge's length is

    L = (H / (4 c_i)) [ (1/5) F0^(−2) − 2 + 3 F0^(2/3) − (6/5) F0^(4/3) ]

This is Schijf and Schönfeld's (p. 324), with C_i² / g = 1 / (4 c_i). It is zero at F0 = 1, where the wedge is expelled.

With the free surface kept, integrating the two momentum equations numerically (FDMR, 30 Nov 2026) gives a length within 0.6% of this for ε up to 0.0244 and F0 from 0.1 to 0.4. Our case: H = 16 m, ε = 0.0244 (Krvavica et al.'s r = 0.9756, p. 54), c_i = 1e-3 (their arrested-wedge test, p. 54), F0 = 0.2. Then L = 15 543 m, and 15 493 m with the surface kept. A prototype must give this length within 2% on a 100 m grid.

## 5. The block in the network

### What it covers

The block takes the channels the wedge reaches out of the network, carved as #178 describes:
- `nieuwe-waterweg-mouth` and `nieuwe-waterweg`: Hoek van Holland to Botlek, 16.9 km, with the Maeslant barrier;
- `nieuwe-maas`: Botlek to Kinderdijk, 23.5 km;
- `oude-maas-west`: Botlek to the Spui's top, 11.3 km.

That is 51.7 km and one junction inside the block, at Botlek.

The cuts are at existing network nodes (Kinderdijk and the Spui's top), so each port is "at a node" (#178), and the network's remaining channels are unchanged. #178's rule for placing them: a cut is placed upstream of the salt's historical drought maximum, so that no what-if pushes the wedge past it. What must stay inside is the *lower layer*. Salt in the upper layer crosses a single-layer seam correctly. Salt reached Kinderdijk (41 km) in Nov 2026 (95th percentile 1761 mg/L). Kinderdijk measures at one depth only, so its record cannot say whether that salt came as a wedge. Brienenoord's bridge (34.5 km) measures at two depths since 1985 and Lekhaven (24.5 km) at three since 1995 (section 10). In Aug 2022 Brienenoord's two sensors differed little (section 2): by then the salt was mostly mixed through the depth. So a lower layer reaching Kinderdijk is unlikely. Those two records, drought by drought, are the test of where the lower layer ends. If a what-if takes it past Kinderdijk, the cut moves up the Lek and the Noord (question 8).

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

### The scheme

The block uses an explicit finite-volume scheme on the two-layer system: Castro et al.'s Q-scheme (2004), as Krvavica et al. implement it with bed, bank and interfacial stress (2017, eqs. 11-25).
- It treats the terms by which each layer's pressure acts on the other at the cell faces, with the fluxes: the coupling Castro et al. solved for two layers (2001, through Krvavica et al., p. 50).
- Its source terms are upwinded, so water at rest stays at rest over an uneven bed (the C-property).
- It is first order, and second order at steady state.
- Its Roe matrix is decomposed numerically at each face (4 by 4). A closed form exists (Krvavica, Tuhtan and Jelenić 2018, ref:krvavica2018roe, not read) if that proves slow.

The salt in each layer is advected on the layer's own face fluxes. The scheme is the network's transport scheme: flux-limited (van Leer's limiter in Sweby's form, ref:vanleer1974, ref:sweby1984) with QUAL's dispersion per layer. Entrainment and exchange are applied cell by cell in the step.

**Why not inside the network's Preissmann system** (a `shares` port, as #178 prefers):
- an implicit two-layer Preissmann scheme can be written, but it does not capture internal jumps;
- the toe (a layer appearing and vanishing) and the loss of hyperbolicity are both singular for a Newton solve;
- Krvavica et al.'s results rest on the explicit, shock-capturing form.

So the block steps apart from the network, as #178's notes allow where a finer block must, and its fluxes cross as interval totals (contract section 5).

### Grid and time step

- **Grid:** cells of 100 m along the channels, 517 cells over the block's 51.7 km. Krvavica et al. used 10 m in a 1 km estuary (p. 54). The Nieuwe Waterweg's wedge is 10-20 km long and its toe moves about 9 km a tide, so 100 m puts 100 or more cells along it. The grid is to be checked by halving: the toe's excursion and the stations' scores must not change by more than a stated amount.
- **Time step:** the external wave limits it. The speed is √(gH) plus the flow, about 15 m/s in 19 m of water. At a Courant number of 0.8 on 100 m cells, the step is about 5 s, so about 55 substeps in each of the network's 300 s steps.
- **Cost, estimated:** 517 cells × about 16 000 steps a day is about 8 million cell updates a simulated day, each with a 4×4 eigen-decomposition. That is of the order of 10 s of CPU per simulated day. It is to be measured and put in `docs/run-times.md` before the block is adopted (#179's requirement). It is an estimate here, not a measurement.

### Coupling to the network each step

The network steps every 300 s by Preissmann's scheme with Newton's method; the block steps every 5 s or so. At each landward port, within each network step:

1. **The block offers the network a relation, not a value.** Its outgoing characteristic gives the port's flow as a function of the node's level: Q = Q* + K (η − η*), with K = B_s c_e, the external wave's speed times the surface width. The network's Newton system takes this as an element at the node: a non-reflecting condition, as #178 asks for where a tide crosses a seam. Q* is the block's flow at the start of the step. η* is the node's level at the start of the step.
2. The network solves its step. It gives the node's level at the step's end. The volume the network assumed crossed is V_net = Δt (θ Q^(n+1) + (1 − θ) Q^n).
3. The block subcycles over the step with the port's level interpolated linearly between the step's start and end. It sums the volume V_blk and the salt mass crossing the port, each way apart.
4. If |V_blk − V_net| is above a tolerance (proposed: 1e-6 of the step's tidal volume through the port), Q* is corrected by the difference over θΔt. Steps 2 and 3 are then repeated from the saved states, at most three times.
5. **Whatever difference is left over is carried into the next step's Q*.** So no water is lost over a run: only its timing errs by at most a step.

The transport block takes each port's salt as interval totals:
- the block's outflow carries its summed mass in;
- what the block takes in carries out the network's concentration at the node at the step's start (upwind);
- so the two sides agree exactly on what crossed.

### Conservation, checked

- Volume and salt are each conserved by the block, junction included, to round-off. A test is required that holds the total, block and network together, through a fortnight.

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

**Periods.**
- The network's own fortnights (30 Oct-27 Nov 2026), so the two runs share their forcing.
- The droughts of 2018 and 2022. The toe's farthest reach, the cuts' placing and the junction's split at Botlek are judged there.
- A high flow, where the wedge should be pushed back toward the mouth.
- De Nijs et al.'s survey (11 Apr 2006): the toe's tidal excursion, 11 to 20 km near the bed, at a Rhine flow of about 4000 m³/s. It checks the toe's motion on a day held out from every fit.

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

1. The owner settles the open questions below.
2. A prototype in the Rust solver behind a feature (`two-layer`, in `fdmr-math`), with the seven standard problems of section 8 as its tests, the arrested wedge first.
3. The block on the Rhine-Meuse network, its ports and coupling, run on the network's fortnights and scored beside the single-layer run on the validation page.
4. The drought and the survey checks; the cuts confirmed.
5. Adoption by the owner's choice; then Carquinez and Suisun.

## 12. Open questions for the owner

1. **Dynamic two-layer, not Fischer's prescribed wedge.** This design solves the layers' momentum so that the wedge moves in what-ifs. Fischer's 1975 model prescribes the shape from measurements and is cheaper and well proven for transport. It cannot follow a changed channel or flow, by its own caveat (p. 8). Is the dynamic form the right first block?
2. **Stepping apart from the network.** The block is explicit on about 5 s steps beside the network's implicit 300 s steps. It is joined by a characteristic relation and iterated interval totals (section 7), not solved inside one Newton system as #178 prefers. Is that acceptable for the first block?
3. **Fitted, constant laws first.** c_i, E and k_s constant per block, fitted on a fortnight, as Manning's n is. Or should a Richardson-number law be in from the start? That waits on reading the papers (question 6).
4. **Mixing where two layers cannot hold.** When the layers' shear passes the double-critical value, the block mixes them by a law (`instability-mixing`) and flags it, rather than adding friction (section 4). Its rate is a new fitted number. Agreed?
5. **Sublayers.** Fischer split the upper layer into sublayers because it was itself stratified (p. 5). Lekhaven's sensors suggest both layers are graded here. Start with two layers and add sublayers if the stratification measure says so?
6. **The papers behind paywalls.** Arita and Jirka (1987), Sargent and Jirka (1987), Ellison and Turner (1959), and Fischer et al. (1979, the stratified-flow chapters) hold the candidate entrainment and friction laws. Can the owner supply copies?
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
- ref:arita1987, ref:sargent1987, ref:ellison1959: entrainment and friction laws and laboratory wedges (not read).
- ref:unesco1981: the equation of state.
- ref:vanleer1974, ref:sweby1984: the flux limiter.
- ref:rws_ddapi, ref:rws_bodemhoogte: Rijkswaterstaat's measurements and bed.
