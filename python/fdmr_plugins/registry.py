"""Which maths runs in which kind of water (issue #10): the register.

Every model kind (a reach's `kind` in region.toml) is made of parts: how its
flow is found, how heat and salt move, how particles are carried, and so on.
For each part this register names the maths that does it: what it is, where
it comes from, and the code that runs it. A region may choose, per reach, a
different registered implementation of a part (region.toml, the reach's
`maths = { part = "name" }`); an unknown choice is refused, never swapped
silently. Each cycle records the maths every reach ran (index.json, a reach's
`maths`), and the documentation (#20) is written from this register, so the
two cannot drift apart.

To add maths: write it, register it here under its kind and part with its
source, give the runner a dispatch for it, and name the standard problems it
passes (CHECKS below). A part with one entry has no alternative yet.

The standard problems (the test harness, #10): every registered maths names
the tests it must pass, as `path::test` (a Python test or a Rust test
function), such as pure advection, a dispersing pulse recovering its
dispersion coefficient, mass kept, a known textbook value; an external model
(DSM2, NOAA's forecast) names the checks against stations it is judged by in
every cycle, as `check: ...`. A replacement passes the same problems, then is
judged against today's choice on the nightly hindcasts (#9).

Candidates (issue #26): maths or settings that cannot be sourced yet are not
registered and never run live. They are listed in CANDIDATES, with what is
known and why each is not in, so the documentation shows them beside the
maths that runs. A registered alternative can be tried on a hindcast,
labelled and scored apart (`fdmr_runner.trial`); adopting anything stays a
change made by hand, with its source.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Maths:
    name: str
    what: str
    source: str
    code: str


REGISTER: dict[str, dict[str, list[Maths]]] = {
    "river-routing": {
        "flow": [Maths("gauge-blend-lag-route",
                       "Flow between two gauges as a blend of their records, each shifted by the flood wave's travel time; "
                       "below the last gauge, its delayed record plus explicit routed tributary and configured virtual-gauge inflows. "
                       "Upstream tributaries are already included in downstream gauges. The live field uses translation without reservoir attenuation; "
                       "the separate lag-and-route library includes a linear reservoir",
                       "Hydrological routing (Chow, Maidment and Mays 1988, Applied Hydrology, ch. 8; ref:chow1988); gauge blending and handoff accounting are FDMR's implementation",
                       "fdmr_plugins.river_routing.model, fdmr_runner.river_handoffs; separate library: crates/fdmr-math routing.rs")],
        "channel": [Maths("power-law-hydraulic-geometry",
                          "Cross-section area and top width as power laws of flow, fitted to each gauge's recent USGS channel measurements; "
                          "a hinged power law (two regimes joined at a break flow) where the measurements show one by more than 10 in BIC",
                          "Leopold and Maddock 1953, USGS Professional Paper 252 (hydraulic geometry; ref:leopold1953); the hinge's "
                          "evidence threshold Kass and Raftery 1995 (ref:kassraftery1995), adopted on held-out measurements "
                          "(empirical, FDMR: tools/validation/channel_hinge)",
                          "fdmr_plugins.river_routing.channel"),
                    Maths("wide-channel-uniform-flow",
                          "Where no field measurements are published: a main channel of sourced width, water-surface slope and "
                          "roughness, depth from flow by uniform flow (Chezy or Manning, hydraulic radius as depth); width held, so "
                          "valid below bankfull",
                          "Chow 1959, Open-Channel Hydraulics, chapters 5-6 (ref:chow1959); each region's width, slope and roughness "
                          "with their own sources", "fdmr_plugins.river_routing.channel.wide_channel")],
        "travel-time": [Maths("measured-release-waves",
                              "Wave scale and water factor per segment, from release changes measured arriving at the next gauge, refitted nightly",
                              "Empirical, FDMR: refitted nightly to the release changes measured arriving downstream, and judged on the "
                              "days after each fit, which it never saw (fdmr_runner.ledger); the travel-time law as lag-and-route (ref:chow1988)",
                              "fdmr_plugins.river_routing.calibration, wave")],
        "temperature": [Maths("surface-heat-budget",
                              "The release's measured temperature carried down at the water's speed, with the surface heat budget "
                              "(sunlight, sky and water long-wave, evaporation, conduction) under each element's nearest airport's weather, "
                              "corrected toward temperature stations",
                              "Chapra 1997, Surface Water-Quality Modeling, Lecture 30 (ref:chapra1997); cloud term as QUAL2K (ref:chapra2008qual2k); "
                              "FAO-56 clear-sky sunlight (ref:allen1998fao56)",
                              "fdmr_plugins.river_routing.heat, fdmr_runner.publish river_temperature")],
        "dispersion": [Maths("cross-channel-shear",
                             "Parcels spread by the mechanism behind the dispersion coefficient: each has a place across the channel, "
                             "moves downstream at the speed there (a parabolic profile, U (1 + c (1/3 - eta^2)), c set so that Taylor's "
                             "long-time K is Fischer's with Elder's lateral mixing 0.23 d u*), and wanders across at a natural river's lateral "
                             "mixing, Deng et al.'s (0.145 + (U/u*)(W/d)^1.38 / 3520) d u* (#145; Elder's until then), reflected at the "
                             "banks; far from a release it spreads at Taylor's K for that mixing, near it as lopsided as the shear makes it",
                             "Fischer 1966, Longitudinal Dispersion in Laboratory and Natural Streams, sections II-F and III-F, eqs. 23, "
                             "40 and 57 (ref:fischer1966); Taylor's integral for the profile (FDMR, crates/fdmr-math dispersion.rs); "
                             "the lateral mixing Deng, Singh and Bengtsson 2001, eqs. 22-23 (ref:deng2001), judged on the Maryland and "
                             "Rhine dye clouds (tools/validation/maryland_dye, rhine_dye)",
                             "crates/fdmr-math dispersion.rs shear_profile_c, crates/fdmr-compute river.rs, crates/fdmr-math parcel.rs, fdmr_plugins.river_routing.fields lateral_field"),
                       Maths("fischer-longitudinal",
                             "Longitudinal dispersion coefficient from width, depth, velocity and shear velocity; "
                             "each element also publishes how far below a release it holds (fickian_m: six Lagrangian "
                             "time scales, Fischer 1966 eq. 57, ref:fischer1966)",
                             "Fischer, List, Koh, Imberger and Brooks 1979, Mixing in Inland and Coastal Waters, ch. 5 (ref:fischer1979)",
                             "crates/fdmr-math dispersion.rs")],
        "dead-zone-storage": [Maths("groyne-field-storage",
                                    "Where the region gives a reach groyne fields: parcels are held in the water between the groynes, "
                                    "into it at a fixed exchange rate and out at that rate over the dead-zone ratio beta, so a cloud lags "
                                    "the water by beta. State probabilities use the exact two-state solution for constant rates; "
                                    "within-step mobile residence remains approximate. Beta and the velocity head follow the discharge at the place's gauge, and the "
                                    "exchange is switched off below a velocity head of 0.01 m, fully on above 0.02 m. Does nothing elsewhere",
                                    "van Mazijk 1996, section 4.4, Figs 4.4.10-4.4.15, p. 217 (ref:vanmazijk1996); the exchange rate "
                                    "1e-5/s empirical, FDMR (fitted on one measured cloud, judged on another branch's: tools/validation/rhine_dye)",
                                    "fdmr_plugins.river_routing.storage, fdmr_runner.publish storage_field, crates/fdmr-compute river.rs, crates/fdmr-math parcel.rs")],
        "ungauged-inflow": [Maths("nwm-storm-part-then-curve-number",
                                  "Where the region names one, a virtual gauge: an ungauged catchment's storm water added where it joins below "
                                  "the reach's last gauge, an estimate labelled as one. First a real gauge on the catchment where one reports; "
                                  "then the National Water Model's flow at the catchment's outlet flowline (its analysis, then its 18-hour "
                                  "forecast), its storm part only: each hour's flow above its own least of the 72 hours before, since its base "
                                  "flow can be far off a small creek's; where the model has nothing, the NRCS curve-number runoff of the rain "
                                  "measured (and then forecast) over the catchment at the average antecedent condition, spread by the watershed "
                                  "lag and the triangular unit hydrograph. Nothing where the region names none",
                                  "NOAA National Water Model (ref:nwm), through the NWPS (ref:nwps); NRCS NEH 630 chapter 10 (runoff equation; "
                                  "ref:nrcs2004neh630ch10), chapter 15 (watershed lag; ref:nrcs2010neh630ch15), chapter 16 (unit hydrograph; "
                                  "ref:nrcs2007neh630ch16); curve numbers GCN250 (ref:gcn250); rain ref:nws_precip. The storm-part rule empirical, "
                                  "FDMR: judged with both on held-out storms (tools/validation/virtual_gauges): the model's storm part nearer the "
                                  "measured storm water than leaving the water out in 98% of 65 storms, the curve number in 69% of 130",
                                  "fdmr_runner.virtual, fdmr_adapters.nwps, fdmr_plugins.river_routing.runoff, fdmr_plugins.river_routing.model build (inflows)")],
        "release": [Maths("held-or-rule",
                          "A dam's release ahead: the River Forecast Center's forecast where given; else following its release forecast "
                          "upstream; else the flood-control rule (storage against the Corps' top of conservation); else held",
                          "US Army Corps of Engineers daily Flood Control Requirements (ref:usace_fcr); NOAA CNRFC (ref:cnrfc)", "fdmr_runner.releases")],
    },
    "1d-tidal-network": {
        "flow": [Maths("dsm2-hydro", "One-dimensional unsteady flow in a channel network (St Venant equations, four-point implicit scheme)",
                       "California DWR, DSM2 HYDRO (v8.5.1; ref:dsm2), run unchanged on live inputs", "fdmr_plugins.dsm2.study, fdmr_runner.delta"),
                 Maths("saint-venant-preissmann",
                       "Our own (#118, #120, #126): the St Venant equations in a channel network by Preissmann's four-point "
                       "implicit scheme, solved by Newton's method, each reach between two points integrated at its ends "
                       "and, where a section is given there, at its middle, as FOURPT and DSM2's HYDRO integrate theirs (#143), "
                       "with pools, gates (DSM2's weir and pipe laws) operated by "
                       "the region's own rules, from its inputs through a driver (DWR's DSM2 inputs: fdmr_plugins.dsm2.driver; "
                       "a network built from open data, #23: fdmr_plugins.open_network); flooded areas in two dimensions "
                       "(#121), and the ground beside the water as one (#125): it takes water only once the level outside is "
                       "over its bank's crest, which the water crosses as a broad-crested weir, critical over the crest until "
                       "the far side drowns it; the areas' free surface semi-implicit, so their step is held by the flow's "
                       "speed, not the gravity wave's (#174), and each step's water through each of their faces kept, for "
                       "what carries a substance through them",
                       "Cunge, Holly and Verwey 1980 (ref:cunge1980); USGS FOURPT (ref:delong1997fourpt); DSM2's gate laws and "
                       "rule language (ref:dsm2); DWR's inputs (ref:dwr2026dsm2input); shallow water, Vreugdenhil 1994 "
                       "(ref:vreugdenhil1994); semi-implicit, Casulli 1990 (ref:casulli1990) with theta as Casulli and "
                       "Cattani 1994 (ref:casulli1994); the weir, Henderson 1966 (ref:henderson1966); the ground, USGS 3DEP "
                       "(ref:usgs3dep_image)",
                       "crates/fdmr-math saint_venant, fdmr_plugins.tidal_network, fdmr_plugins.dsm2.driver, fdmr_plugins.dsm2.ours, "
                       "fdmr_plugins.open_network")],
        "salinity": [Maths("dsm2-qual-ec", "Advection-dispersion of conductance (EC) along the channels and through junctions and reservoirs",
                           "California DWR, DSM2 QUAL (ref:dsm2)", "fdmr_plugins.dsm2.study"),
                     Maths("network-advection-dispersion",
                           "Our own (#124, #156): EC carried on a tidefile's flows (HYDRO's or our solver's), or on our solver's "
                           "own water with no tidefile, in equal cells along each "
                           "channel, its water spread evenly and its flow linear between the ends as QUAL takes them; advection "
                           "flux-limited (van Leer's limiter in Sweby's form) within each channel and through a junction that only "
                           "passes water on, so that it smears no salt of its own; dispersion as QUAL's exchange flow lambda |Q| / dx "
                           "between neighbouring cells, lambda DWR's dispersion length per channel; junctions mix by flow at once; "
                           "pools well mixed; a flooded area's cells (flooded ground, #174) each well mixed, upwind between them "
                           "and taken implicitly, over its bank faces as a pool's openings; QUAL's own inflow concentrations",
                           "van Leer 1974 (ref:vanleer1974); Sweby 1984 (ref:sweby1984); implicit upwind cells, Patankar 1980 "
                           "(ref:patankar1980); QUAL's dispersion law and DWR's channel "
                           "values (ref:dsm2, qual/route.f90; ref:dwr2026dsm2input); the variance budget that tells the "
                           "scheme's own mixing from dispersion's, Burchard and Rennau 2008 (ref:burchard2008), online as "
                           "Schlichting et al. 2023 (ref:schlichting2023)",
                           "fdmr_plugins.transport, fdmr_plugins.transport.state, fdmr_plugins.dsm2.qual_driver")],
        "land-return-salinity": [Maths("prescribed",
                                       "What the land's drains return carries the given series, whatever the land took in "
                                       "(DWR's fixed seasonal cycles for island drainage and managed wetlands)",
                                       "DWR's DSM2 inputs (ref:dwr2026dsm2input), as QUAL takes them",
                                       "fdmr_plugins.transport.land, fdmr_plugins.dsm2.qual_driver"),
                                 Maths("salt-balance",
                                       "Each land unit returns the salt it takes: its drain's given salinity scaled, window by "
                                       "six-month window, by the salt it took over the salt it returned in the window before",
                                       "Rath, Hutton and Roy 2025, section 3.3 (ref:rath2025salt), in one pass and node by node",
                                       "fdmr_plugins.transport.land"),
                                 Maths("soil-store",
                                       "Each land unit (the land draining to a node) a block of its own (#128): its root zone a "
                                       "well-mixed store of water, its area times its land type's available water times root "
                                       "depth; what it takes brings salt in at the node's concentration, its drain carries the "
                                       "store's, evaporation leaves the salt behind; from the drain's given salinity. "
                                       "Optionally (soil-store+<source>, #191) the salt the land adds itself, per land type "
                                       "and soil per area per year: groundwater, fertilizer, peat",
                                       "Areas, soils and node shares, available water and root depths from DWR's DeltaCD and "
                                       "DETAW (ref:dwr_deltacd); the balance Rath, Hutton and Roy 2025 enforce by passes "
                                       "(ref:rath2025salt), here in the step; the land's own salt as land.toml sources it",
                                       "fdmr_plugins.transport.land, regions/<id>/land.toml, tools/land_units.py")],
        "well-mixed-check": [Maths("estuarine-richardson",
                                   "Where a depth-averaged network's well-mixed profile breaks (#181): Fischer's estuarine "
                                   "Richardson number (drho/rho) g Q_f / (W U_t^3) for each channel over a lunar day centred on "
                                   "each step (Q_f its mean flow, W its width, U_t the rms of its velocity, drho its saltiest "
                                   "water's over its freshest, the salt difference the tide carries past it, by EOS-80; one "
                                   "under 0.5 psu counts as none); above 0.8, where the block assumes well "
                                   "mixed, flagged stratified; and salt above the fresh-water limit within a tidal excursion "
                                   "of a junction whose other side carries no salt or one layer, flagged a seam",
                                   "Fischer 1972 (ref:fischer1972); the thresholds 0.08 and 0.8, Fischer et al. 1979, ch. 7 "
                                   "(ref:fischer1979); density by EOS-80 (ref:unesco1981); the fresh-water limit 0.5, the Venice "
                                   "system (ref:venice1958)",
                                   "fdmr_plugins.stratification, fdmr_runner.network_run, fdmr_runner.delta vertical_checks")],
        "temperature": [Maths("dsm2-qual-heat", "QUAL's surface heat budget for every channel under the region's weather",
                              "California DWR, DSM2 QUAL (heat; ref:dsm2)", "fdmr_plugins.dsm2.temperature"),
                        Maths("operated-surface-heat", "Experimental atmospheric heat flux across the wetted channel width",
                              "Surface heat balance (ref:chapra2008qual2k)",
                              "fdmr_plugins.transport.surface_exchange, fdmr_plugins.dsm2.operated_quality")],
        "island-water-use": [Maths("live-ndcu-follow",
                                   "DWR's per-node island water use for the same days of a reference year, each day's net "
                                   "(diversion and seepage less drainage) moved to the live Delta net channel depletion by adding "
                                   "to the uses in proportion to each node's, among nodes that use water net; a day using less than DWR's is kept as DWR's",
                                   "DWR's island water use series in DSM2's inputs (ref:dwr2026dsm2input); Reclamation's daily "
                                   "net channel depletion (ref:usbr_cvo)",
                                   "fdmr_plugins.dsm2.study adjust_depletion, fdmr_runner.delta live_depletion")],
        "sediment": [Maths("gtm-cohesive-settled-bed",
                           "Suspended mud carried on HYDRO's flows by DSM2's General Transport Model; deposition ws*c, erosion "
                           "M(tau_b/tau_ce - 1) (Partheniades) from a bed that holds only what has settled on it; bed shear from "
                           "Manning's n; inflow SSC from gauges, turbidity through published Delta relations",
                           "Achete, van der Wegen, Roelvink and Jaffe 2015 (set-up and calibrated values; ref:achete2015); Partheniades 1965 "
                           "(ref:partheniades1965); California DWR, DSM2 GTM v8.5.1 (ref:dsm2) with runner/dsm2/gtm-sediment.patch",
                           "fdmr_plugins.dsm2.sediment, fdmr_runner.delta ssc_series"),
                     Maths("operated-fine-bed", "Experimental finite mud bed with settling and shear-driven resuspension",
                           "Delta sediment parameters (ref:achete2015) and shear erosion (ref:partheniades1965)",
                           "fdmr_plugins.transport.surface_exchange, fdmr_plugins.dsm2.operated_quality")],
        "bound-pollutant": [Maths("partition-settle-scour",
                                  "A release that sticks to sediment splits at release by its partition coefficient, Kd c / (1 + Kd c) bound "
                                  "(c the local suspended sediment); bound parcels settle at the mud's ws / depth and are scoured back up at the "
                                  "sediment run's erosion over its settled mass; no exchange after release",
                                  "Linear equilibrium partitioning as in Chapra 1997 (ref:chapra1997); settling and scour from the sediment run "
                                  "(ref:achete2015, runner/dsm2/gtm-sediment.patch)",
                                  "crates/fdmr-compute network/sediment.rs add_bound_release, network/mod.rs step_to")],
        "stranding": [Maths("lateral-mixing-to-typed-banks",
                            "A floating parcel in a channel whose banks the region types meets them at 12 eps / w^2, one over "
                            "the mean time for something spread evenly across a channel of width w to first reach either bank "
                            "by lateral mixing eps = 0.6 d u* (u* by Manning's law); at a meeting it strands at its bank "
                            "type's share, and is taken back at the type's removal rate. Ashore it does not move. u* takes the "
                            "channel's own n for its bed and its bank type's n for its two banks, each as deep as the water, "
                            "composed over the wetted perimeter (#139)",
                            "Transverse mixing in natural channels, Fischer et al. 1979 ch. 5 (ref:fischer1979); Manning's law "
                            "(ref:chow1959); the composite n of Horton and Einstein (Chow 1959 p. 136, ref:chow1959); each bank "
                            "type's n by its material and vegetation, Arcement and Schneider 1989 Tables 1 and 2 (ref:arcement1989); "
                            "a channel's bank type from the shoreline nearest it (FDMR); first passage of a random walk between absorbing walls (FDMR, checked by simulation); "
                            "each substance's removal by shore type from Gundlach and Reed 1986 in Etkin et al. 2007 (ref:etkin2007)",
                            "crates/fdmr-math fate.rs bank_meeting_rate composite_manning, crates/fdmr-compute network/banks.rs, "
                            "network/mod.rs step_to; fdmr_plugins.banks")],
        "uptake-by-place": [Maths("areal-first-order",
                                  "A substance taken up at its own areal rate for the kind of place it is in (a channel, a "
                                  "tidal wetland, a flooded island, a forebay: the region's places.toml), over the water's depth "
                                  "there; a river carries it through",
                                  "The first-order areal model of free-water-surface treatment wetlands, Kadlec and Wallace 2009 "
                                  "(ref:kadlec2009); each substance's rate and theta in substances/substances.toml",
                                  "crates/fdmr-math fate.rs Weathering::uptake_rate, crates/fdmr-compute network/places.rs")],
        "pool-settling": [Maths("settle-without-scour",
                                "A parcel bound to the mud settles in a pool (a flooded island, a wetland, a forebay) at the "
                                "mud's settling velocity over the pool's depth, and stays: DSM2's sediment run has no bed in the "
                                "pools to scour it from",
                                "Settling at ws / depth as the channels' (ref:achete2015); burial by accretion over the mixed "
                                "layer where a region gives one (none yet)",
                                "crates/fdmr-compute network/mod.rs step_to, crates/fdmr-math fate.rs burial_rate")],
    },
    "2d-field": {
        "marsh-storage": [Maths("tidal-storage",
                                "Tidal marsh and flats beside the mesh that its triangles leave out (#134): each unit a level pool "
                                "over its own ground, at the mesh's level at its mouth, so it takes in its tidal prism over a "
                                "rising tide and gives it back as the tide falls; its water well mixed; a parcel within reach "
                                "of the mouth goes in at the rate the water there does, a stored one comes back at the rate "
                                "its water leaves. Capture uses exponential turnover of the fixed near-mouth volume; drainage uses "
                                "the fraction of the shrinking store that leaves. Its creeks' lag behind the mouth is not taken",
                                "A marsh basin's discharge from its hypsometry and the creek's level, Boon 1975 (ref:boon1975); "
                                "the ground, USGS 3DEP (ref:usgs3dep_image); the areas, OpenStreetMap (ref:osm); the tide's "
                                "datums, NOAA CO-OPS (ref:noaa_coops_mdapi)",
                                "crates/fdmr-math tidal_storage.rs, crates/fdmr-compute mesh/storage.rs, fdmr_runner.marsh_build, "
                                "fdmr_runner.bay storage_units")],
        "flow": [Maths("noaa-fvcom-forecast", "NOAA's operational FVCOM forecast for the bay, coarsened: currents depth-averaged; "
                       "temperature and salinity depth-averaged and in the region's layers (from NOAA's sigma layers, layer-remap)",
                       "NOAA CO-OPS operational forecast system (ref:noaa_ofs; FVCOM: Chen, Liu and Beardsley 2003, ref:chen2003fvcom)", "fdmr_plugins.fvcom")],
        "outflow-correction": [Maths("network-outflow-match", "The mesh's reported section flow across its join made to carry the network's; "
                                     "not a proof of local water continuity or conservative ambient salt/heat coupling",
                                     "Continuity across the join (ref:chow1959); the least change that does it, the gradient of a potential "
                                     "(zero at the open sea, no flow through land), as in mass-consistent field adjustment (Sherman 1978, ref:sherman1978)",
                                     "fdmr_plugins.fvcom.correct")],
        "extension": [Maths("tides-plus-outflow-fit", "Past NOAA's 48 hours: at each node a least-squares fit of tidal constituents plus river outflow, plus Csanady frictional-slab spin-down of the last native subtidal velocity anomaly (#236), "
                            "and, where the region names a place for the wind, the wind's pseudo-stress there remembered over its memory "
                            "(a slab with linear friction), driven past NOAA's wind by the Weather Service's forecast",
                            "Harmonic analysis as in Pawlowicz, Beardsley and Lentz 2002 (T_TIDE; ref:pawlowicz2002), extended with an outflow term; "
                            "constituent speeds from Schureman 1958 (ref:schureman1958); the wind term: subtidal shelf currents regressed on "
                            "the wind stress (Winant, Beardsley and Davis 1987, ref:winant1987; Largier, Magnell and Winant 1993, ref:largier1993), "
                            "stress as W|W| (Large and Pond 1981, ref:large1981), the frictional slab's memory (Csanady 1982, ref:csanady1982); "
                            "its memory empirical, FDMR: scored on held-out weeks every refit",
                            "fdmr_plugins.fvcom.extend")],
        "floating": [Maths("windage-stokes-stranding", "What floats on the mesh: the surface current, plus its windage of the wind at "
                           "10 m (each parcel its own in its substance's range), plus the waves' surface Stokes drift on the sea's side of "
                           "the mouth; it strands where it meets a typed shore with its substance's share, and refloats at its half-life",
                           "Windage 1-4% as NOAA's GNOME (Zelenke et al. 2012, ref:zelenke2012); Stokes drift of a narrow-banded sea "
                           "(Kenyon 1969, ref:kenyon1969); shores from NOAA's ESI classes (ref:cdfw_ds3115) and the substances' stranding "
                           "and removal rates (substances/substances.toml, ref:etkin2007)",
                           "crates/fdmr-compute mesh/mod.rs advance_floating, strands; fdmr_runner.waves")],
        "exchange": [Maths("parcel-exchange", "At the mouth: each ebb's water followed through the next floods (the return fraction); each "
                           "flood's water traced back in time (its catchment); each bay's water traced back to where it entered (its age); "
                           "beside the ocean's share from salinity",
                           "Jet-sink exchange at a tidal inlet (Stommel and Farmer 1952, as Fischer et al. 1979, ch. 7, give it, "
                           "ref:fischer1979); backward tracking with the advection reversed and the random walk's drift kept (Anderson 1982, "
                           "ref:anderson1982; Thomson 1987, ref:thomson1987; Flesch, Wilson and Yee 1995, ref:flesch1995)",
                           "fdmr_runner.exchange; crates/fdmr-compute mesh/mod.rs step_back_to")],
        "quality-correction": [Maths("station-misfit-spread", "Each station's daily misfit spread along the water by inverse distance squared; left-out checks",
                                     "Inverse-distance weighting (Shepard 1968, ref:shepard1968), distance taken through the water; its 1,000 m "
                                     "softening empirical, FDMR: judged every cycle on stations left out of the spread (fdmr_runner.bay)",
                                     "fdmr_runner.bay correct_quality, fdmr_plugins.fvcom.correct")],
    },
    # A coastal ROMS model's output as a mesh reach, joined inside a bay mesh's
    # open boundary (issue #113).
    "coastal-field": {
        "flow": [Maths("noaa-roms-forecast",
                       "NOAA's operational ROMS forecast for the coast, cut to the region's box: each water cell split into two "
                       "triangles; the current, temperature and salinity of the water carried (the top `upper_m`, or the whole "
                       "depth where shallower), each s-level weighted by its share of it; temperature and salinity also in the "
                       "region's layers (layer-remap)",
                       "NOAA CO-OPS operational forecast system (ref:wcofs; Kurapov et al. 2022, ref:kurapov2022); ROMS's grid and "
                       "s-coordinates (Shchepetkin and McWilliams 2005, ref:shchepetkin2005; ROMS's set_depth, ref:roms_set_depth)",
                       "fdmr_plugins.roms"),
                 Maths("z-level-forecast",
                       "A shelf model's hourly analysis and forecast on fixed depths (Copernicus Marine), cut to the region's box: "
                       "each grid point of water a node, triangles between; the current, temperature and salinity of the water "
                       "carried (the top `upper_m`, or the whole depth where shallower), each depth weighted by the water it stands "
                       "for (halfway to the depths above and below, cut at the bed); the sea level as the model gives it",
                       "Copernicus Marine's North-West Shelf analysis and forecast (ref:cmems_nws_phy); the depths' weights, "
                       "the midpoint rule over the column",
                       "fdmr_runner.sea")],
        "time-steps": [Maths("spline-between-outputs",
                             "The model's 3-hourly output filled to every hour: the current and level by a not-a-knot cubic spline "
                             "through the output times, temperature, salinity and wind by straight lines",
                             "Cubic spline interpolation (de Boor 1978, ref:deboor1978); checked against the model's own hourly level "
                             "(2.2 cm mean miss against a tide of 0.59 m, 29 Nov 2026)",
                             "fdmr_plugins.roms.fields between")],
        "join-correction": [Maths("mesh-join-match",
                                  "The coastal mesh's reported section flow across its join with the bay mesh, part by part, made the bay's each hour; "
                                  "source levels and local continuity remain separate unresolved checks",
                                  "Continuity across the join (ref:chow1959); the least change that does it, the gradient of a potential "
                                  "(zero at the open sea, no flow through land), as in mass-consistent field adjustment (Sherman 1978, ref:sherman1978)",
                                  "fdmr_plugins.meshjoin, fdmr_plugins.fvcom.correct match_crossings")],
        "extension": [Maths("tides-plus-wind-fit",
                            "Past the model's 72 hours: Csanady spin-down of the last native subtidal velocity anomaly (#236) plus at each node a least-squares fit of the tidal constituents the record can tell "
                            "apart and of the wind's remembered pseudo-stress",
                            "Harmonic analysis as in Pawlowicz, Beardsley and Lentz 2002 (T_TIDE; ref:pawlowicz2002); Rayleigh's criterion "
                            "(Godin 1972, ref:godin1972); the wind term as the bay's (ref:largier1993; ref:csanady1982)",
                            "fdmr_plugins.fvcom.extend")],
    },
    "canal-network": {
        "flow": [Maths("export-carried", "The network's own export at the intake, the same all along the canal",
                       "Continuity in a channel without gains or losses (Chow 1959, ch. 1, ref:chow1959)", "fdmr_plugins.canal, fdmr_runner.canals")],
        "quality": [Maths("intake-lagged", "The intake's water quality carried down at the water's travel time, otherwise unchanged",
                          "Plug flow: advection without mixing along the channel (Chapra 1997, ref:chapra1997)", "fdmr_plugins.canal carried")],
    },
    # Published from the reaches' fields after each cycle: not a kind of water,
    # but maths the page shows (#73).
    "derived": {
        "isohaline": [Maths("tidally-averaged-isohaline",
                            "Where the tidally averaged conductance along the estuary's axis first falls below the region's "
                            "threshold, walking up from the sea, interpolated between channel midpoints (X2 where the threshold "
                            "is 2.64 mS/cm); missing where no full tidal window fits",
                            "Jassby et al. 1995, X2 as a habitat indicator (ref:jassby1995); D-1641's X2 objective as 2.64 mmhos/cm "
                            "surface conductance (ref:swrcb_d1641); Godin's tidal filter (ref:godin1972)",
                            "fdmr_runner.isohaline")],
        "sturgeon-forecast": [Maths("published-habitat-rules",
                                    "Per day and element: white sturgeon scored by season times salinity band, temperature outside "
                                    "the catches' range listed, rising river flows in the migration months flagged; green sturgeon's "
                                    "tracked season, temperature and salinity ranges marked to avoid. Rules only, fitted to nothing",
                                    "The region's fishing.toml, every number with its source (sf-bay-delta: Heublein et al. 2017, "
                                    "ref:heublein2017; Schaffter 1997, ref:schaffter1997; Kelly et al. 2007, ref:kelly2007; "
                                    "Sellheim et al. 2022, ref:sellheim2022; Patton et al. 2020, ref:patton2020; and the rest it cites)",
                                    "crates/fdmr-math biology.rs, fdmr_plugins.biology.fishing")],
        "bloom-forecast": [Maths("temperature-salinity-gates",
                                 "Per day and element: Microcystis unlikely where salinity is at or above the limit or the water is "
                                 "colder than the season's gate, possible above the gate, likely above the temperature at which it "
                                 "outgrows diatoms. Rules only, fitted to nothing",
                                 "The region's blooms.toml, every number with its source (sf-bay-delta: Berg and Sutula 2015, "
                                 "ref:bergsutula2015; Lehman et al. 2005, ref:lehman2005; Kurobe et al. 2022, ref:kurobe2022; "
                                 "and the rest it cites)",
                                 "crates/fdmr-math biology.rs, fdmr_plugins.biology.blooms")],
    },
    "all": {
        "particles": [Maths("advection-random-walk", "Parcels carried by the local velocity plus a random step for dispersion",
                            "Random-walk particle tracking (e.g. Fischer et al. 1979, ref:fischer1979); well-mixed drift term "
                            "(Dimou and Adams 1993, ref:dimou1993; Visser 1997, ref:visser1997)", "crates/fdmr-math parcel.rs, crates/fdmr-compute")],
        "backtrace": [Maths("parcel-backtrace", "Where did this come from? Parcels released at a place and time and run back "
                            "on the published flows reversed, through the networks and meshes and across their joins: at a "
                            "junction up one of the ways water came in, by its flow; out of a pool at the rate water came in; a "
                            "parcel reaching the sea or an inflow (a river, a drain, a boundary flow, a canal's pumps traced on "
                            "into the Delta) is booked there. A conservative tracer: decay, settling and uptake are not reversed",
                            "Backward tracking with the advection reversed and the random walk's drift kept (Anderson 1982, "
                            "ref:anderson1982; Thomson 1987, ref:thomson1987; Flesch, Wilson and Yee 1995, ref:flesch1995)",
                            "crates/fdmr-compute backtrace.rs, network/backward.rs, mesh/mod.rs step_back_to, region.rs step_back_to; "
                            "ui/src/compute worker.ts backtrace")],
        "salinity-from-conductance": [Maths("pss-78", "Practical salinity from specific conductance", "UNESCO 1981, the Practical Salinity Scale 1978 (ref:unesco1981)",
                                            "crates/fdmr-math salinity.rs")],
        "salinity-from-chloride": [Maths("knudsen-chlorinity", "Salinity from chloride, S = 1.80655 Cl (chlorinity in g/kg; a "
                                         "litre of the water taken as a kilogram)",
                                         "Wooster, Lee and Dietrich 1969 (ref:wooster1969)", "fdmr_runner.network_run salinity_from_chloride")],
        "decay": [Maths("first-order", "First-order decay by half-life", "First-order reaction kinetics (Chapra 1997, ref:chapra1997)",
                        "crates/fdmr-math decay.rs")],
        # A released substance's weathering (#32): crates/fdmr-math fate.rs, its numbers in substances/.
        "rates-with-temperature": [Maths("theta-correction",
                                         "A substance's first-order rates at the water's temperature, k20 theta^(T - 20), "
                                         "worked out again where each parcel is as it travels (#137), and held where the "
                                         "water there is not known",
                                         "Chapra 1997 (ref:chapra1997); each rate's theta from Bowie et al. 1985 (ref:bowie1985)",
                                         "crates/fdmr-math fate.rs arrhenius, ui/src/compute worker.ts substanceFor")],
        "evaporation": [Maths("fingas-empirical",
                              "An oil's evaporated share by its age, (a + b T) ln t or (a + b T) sqrt t percent, t in minutes, "
                              "at the water's temperature along its path (frozen to zero while encapsulated in ice, #275), up to the whole oil",
                              "Fingas 2013 (ref:fingas2013), eqs. 33-37 and Table 2; ice encapsulation Fingas and Hollebone 2003 (ref:fingashollebone2003); each oil's a and b from NOAA's ADIOS Oil "
                              "Database (ref:adios_ec00507, ref:adios_ec00567) or Fingas's table",
                              "crates/fdmr-math fate.rs Evaporation, Weathering::step")],
        "oxygen-demand": [Maths("streeter-phelps-with-companions",
                                "A sewage's oxygen demand broken down at first order; its ammonia and bacteria carried with it, "
                                "each lost at its own rate; the oxygen deficit their breakdown leaves, restored by the air: each "
                                "a share of the carrier, taken on step by step at the rates where the parcel is (each step "
                                "Streeter-Phelps's closed form), so one parcel carries them all",
                                "Streeter-Phelps, Chapra 1997 Lectures 19-21 (ref:chapra1997); 4.57 g O2 per g N nitrified "
                                "(ref:bowie1985, p. 159)",
                                "crates/fdmr-math fate.rs Weathering::share, sag")],
        "reaeration": [Maths("oconnor-dobbins",
                             "The air's restoring of oxygen, 3.93 u^0.5 / h^1.5 per day at 20 C, for the speed and depth "
                             "where the substance is released",
                             "O'Connor and Dobbins 1958, as QUAL2K gives it (eq. 156, ref:chapra2008qual2k); theta 1.024 "
                             "(ref:bowie1985, p. 126)",
                             "crates/fdmr-math fate.rs reaeration")],
        "bacteria-die-off": [Maths("mancini-with-sunlight",
                                   "Faecal bacteria die-off, (0.8 + 0.006 % seawater) 1.07^(T - 20) per day, plus sunlight's "
                                   "share, k_l I0 (1 - e^(-ke H)) / (ke H), worked out along each parcel's path (#137): I0 the "
                                   "clear-sky sunlight at that moment, ke the light's extinction from the suspended sediment "
                                   "there (the region's fit, ke = a + b SSC); in the dark where the region gives no light or "
                                   "the sediment is not known",
                                   "Mancini 1978 (ref:mancini1978), as Bowie et al. 1985 give it, eqs. 8-10 and 8-13 and Table "
                                   "8-7, k_l 0.042 cm2/cal (ref:bowie1985); FAO-56 clear-sky sunlight (ref:allen1998fao56); "
                                   "San Francisco Bay's extinction, ke = 0.77 + 0.06 SPM (Cloern 1987, ref:cloern1987)",
                                   "crates/fdmr-math fate.rs bacteria_die_off, clear_sky_shortwave, Weathering::retune")],
        "emulsification": [Maths("mackay-water-uptake",
                                 "An oil's emulsion: once the share of it evaporated reaches its onset (its ADIOS record), it "
                                 "takes up water at dY/dt = C2 (W + 1)^2 (1 - Y / Y_max), W the wind at 10 m where the parcel "
                                 "floats (calm where not known), C2 1.6e-6 /s, Y_max the oil's own; a change of the slick's "
                                 "volume, not of where its oil goes",
                                 "Mackay et al. 1979, as MEDSLIK-II gives it (De Dominicis et al. 2013, ref:dedominicis2013, "
                                 "eq. B15 and Table 2); onset and Y_max from NOAA's ADIOS Oil Database (ref:adios_ec00507)",
                                 "crates/fdmr-math fate.rs emulsify, Weathering::emulsify")],
        "partition-by-organic-carbon": [Maths("koc-foc",
                                              "A pesticide's partition coefficient from its organic-carbon one: Kd = Koc foc, "
                                              "with foc the organic share of the suspended mud",
                                              "Each pesticide's Koc from the Pesticide Properties DataBase (ref:ppdb_bifenthrin, "
                                              "ref:ppdb_chlorpyrifos); foc the region's (its places.toml)",
                                              "ui/src/compute worker.ts kdOf")],
        "risk-to-fish": [Maths("bioaccumulation-factor",
                               "Where the sturgeon forecast puts its fish today, the highest of the substance's dissolved "
                               "concentration: in their tissue, a field bioaccumulation factor times the share of it in the "
                               "form fish take up (the most a fish living long there would reach), or in the water, each "
                               "against its criterion",
                               "Mercury: EPA's trophic level 4 factor for dissolved methylmercury and its 0.3 mg/kg criterion "
                               "(ref:epa2001mehg), the share methylated from the region or anaerobic hypoxia transformation below 2 mg O2/L (#278, ref:ullrich2001, ref:guimaraes2000), and any stricter objective the region's; "
                               "selenium (#135): up the food web, the product of the region's links (the Bay's: Presser and "
                               "Luoma 2013, ref:presser2013se), against EPA's 2016 criterion (ref:epa2016se) or the North "
                               "Bay TMDL's target (ref:sfbrwqcb2015se); PFOS and PFOA: EPA's 2024 median field factors and "
                               "tissue and water criteria (ref:epa2024pfos, ref:epa2024pfoa); copper, zinc and cadmium: "
                               "EPA's chronic criteria (ref:epa2002criteria, ref:epa_nrwqc_aquatic, ref:epa2016cd); "
                               "pesticides: EPA's chronic fish benchmarks (ref:epa_opp_benchmarks)",
                               "ui/src/compute worker.ts riskAt, crates/fdmr-compute element_concentration")],
        "cleanup": [Maths("boom-and-skimmers",
                          "A containment boom holds a floating release where it is made while the current there stays below "
                          "its escape speed; skimmers recover 20% of their rated throughput as oil, shared over the whole "
                          "slick each exchange window",
                          "The escape speed of most booms, 0.35 m/s (ITOPF 2011, ref:itopf2011booms); the US Coast Guard's "
                          "effective daily recovery capacity (ref:cfr33part154)",
                          "crates/fdmr-math fate.rs Weathering::held, skim_rate, effective_recovery; crates/fdmr-compute region.rs set_skimming")],
        "oxygen-saturation": [Maths("apha-fresh-water",
                                    "Oxygen at saturation in fresh water, mg/L, at the water's temperature: shown beside the deficit",
                                    "APHA's equation as QUAL2K gives it (eq. 153, ref:chapra2008qual2k)",
                                    "crates/fdmr-math fate.rs oxygen_saturation")],
        "layer-remap": [Maths("conservative-overlap",
                              "Values moved from one layer scheme to another (a model's own layers to the published ones, or the "
                              "two sides of a port) by how much each source layer overlaps each destination layer: a state takes the "
                              "overlap-weighted mean, a per-layer flux is split by thickness, so the depth integral is kept exactly; "
                              "one layer spreads evenly (well mixed). A correction that would take a layer below zero salinity "
                              "scales the layers' departures from their depth mean just enough, keeping the mean",
                              "First-order conservative remapping (Jones 1999, ref:jones1999; the SCRIP user's guide, ref:scrip_guide), "
                              "over depth instead of area; the floor by Zhang and Shu's scaling about the mean (2010, ref:zhangshu2010)",
                              "fdmr_plugins.layers")],
    },
}


def choices(kind: str, chosen: dict | None = None) -> dict[str, Maths]:
    """The maths a reach of this kind runs, part by part: the first registered
    for each part unless the reach chose another. An unknown kind, part or
    name is an error. ("derived" is the cycle's own products, not a reach's.)"""
    if kind not in REGISTER or kind == "derived":
        raise ValueError(f"no maths registered for kind {kind!r}")
    parts = {**REGISTER[kind], **REGISTER["all"]}
    out = {p: impls[0] for p, impls in parts.items()}
    for part, name in (chosen or {}).items():
        if part not in parts:
            raise ValueError(f"kind {kind!r} has no part {part!r}")
        match = [m for m in parts[part] if m.name == name]
        if not match:
            raise ValueError(f"no maths {name!r} registered for {kind!r} {part!r}: {[m.name for m in parts[part]]}")
        out[part] = match[0]
    return out


def record(kind: str, chosen: dict | None = None) -> dict:
    """The maths a reach ran, for its index.json entry: part -> {name, source}."""
    return {p: {"name": m.name, "source": m.source} for p, m in choices(kind, chosen).items()}


# The standard problems each registered maths passes (module docstring).
CHECKS: dict[str, tuple[str, ...]] = {
    "live-ndcu-follow": (
        "python/tests/test_depletion.py::test_adjust_depletion_meets_the_daily_total_and_keeps_the_pattern",
        "python/tests/test_depletion.py::test_wetter_days_can_be_left_as_the_reference",
        "python/tests/test_depletion.py::test_live_depletion_holds_the_last_dry_day_ahead",
    ),
    "tidally-averaged-isohaline": (
        "python/tests/test_isohaline.py::test_crossing_walks_up_from_the_sea",
        "python/tests/test_isohaline.py::test_series_is_tidally_averaged_and_hourly",
        "python/tests/test_isohaline.py::test_a_missing_day_leaves_its_hours_missing_and_the_days_after_in_place",
    ),
    "published-habitat-rules": (
        "crates/fdmr-math/src/biology.rs::band_scores_and_bloom_gates_match_published_rules",
        "python/tests/test_fishing.py::test_salinity_bands_follow_the_rules",
        "python/tests/test_fishing.py::test_white_sturgeon_scores_season_times_salinity",
        "python/tests/test_fishing.py::test_closed_month_scores_zero",
        "python/tests/test_fishing.py::test_green_sturgeon_flags_its_observed_ranges",
        "python/tests/test_biology.py::test_delta_fish_bloom_and_vegetation_sweep_through_biology_module",
    ),
    "temperature-salinity-gates": (
        "crates/fdmr-math/src/biology.rs::band_scores_and_bloom_gates_match_published_rules",
        "python/tests/test_blooms.py::test_temperature_gates_and_salinity_masks",
    ),
    "gauge-blend-lag-route": (
        "python/tests/test_model.py::test_steady_flow_is_matched_everywhere",
        "python/tests/test_model.py::test_a_release_change_moves_downstream",
        "crates/fdmr-math/src/routing.rs::steady_flow_passes_unchanged",
        "crates/fdmr-math/src/routing.rs::pure_lag_delays_a_step_by_the_travel_time",
        "crates/fdmr-math/src/routing.rs::attenuation_smooths_but_conserves_volume",
    ),
    "power-law-hydraulic-geometry": (
        "crates/fdmr-math/src/geometry.rs::recovers_an_exact_power_law",
        "python/tests/test_channel.py::test_recovers_shape_and_velocity",
        "python/tests/test_channel.py::test_a_floodplain_is_fitted_with_a_hinge",
        "python/tests/test_channel.py::test_one_regime_stays_a_single_power_law",
    ),
    "wide-channel-uniform-flow": ("python/tests/test_channel.py::test_wide_channel_is_uniform_flow_in_a_fixed_width",),
    "measured-release-waves": (
        "python/tests/test_wave.py::test_recovers_a_known_travel_time_law",
        "python/tests/test_calibration.py::test_tracer_events_find_the_water_travel_time",
    ),
    "surface-heat-budget": (
        "python/tests/test_heat.py::test_with_no_heat_exchange_the_release_temperature_is_carried_down_at_the_water_speed",
        "python/tests/test_heat.py::test_water_far_warmer_than_still_dry_night_air_cools",
        "python/tests/test_heat.py::test_vapour_pressure_is_the_textbook_value",
        "check: river temperature against its stations, each cycle (check.html)",
    ),
    "cross-channel-shear": (
        "crates/fdmr-math/src/dispersion.rs::the_shear_profile_gives_fischers_k_by_taylors_integral",
        "crates/fdmr-math/src/dispersion.rs::transverse_mixing_is_dengs",
        "check: the Maryland and Rhine dye clouds through the engine (tools/validation/maryland_dye, rhine_dye simulate.py --check)",
        "crates/fdmr-compute/src/river.rs::shear_and_lateral_mixing_spread_a_release_at_taylors_k",
        "crates/fdmr-math/src/parcel.rs::shear_and_lateral_mixing_spread_at_taylors_k",
    ),
    "fischer-longitudinal": (
        "crates/fdmr-math/src/dispersion.rs::fischer_k_textbook",
        "crates/fdmr-math/src/dispersion.rs::change_of_moment_recovers_known_k",
        "crates/fdmr-math/src/dispersion.rs::fickian_distance_fischer_example",
        "crates/fdmr-math/src/parcel.rs::moment_method_recovers_k_from_parcels",
    ),
    "groyne-field-storage": (
        "crates/fdmr-math/src/parcel.rs::dead_zone_end_states_follow_the_two_state_mass_balance",
        "crates/fdmr-compute/src/river.rs::dead_zone_storage_delays_a_cloud_by_beta",
        "crates/fdmr-math/src/parcel.rs::dead_zone_storage_delays_a_cloud_by_beta",
        "python/tests/test_storage.py::test_the_switch_follows_the_velocity_head",
        "python/tests/test_storage.py::test_every_branchs_tables_are_sourced_and_sane",
        "check: every measured lag of the Rhine branches, 1986-1991 (tools/validation/rhine_dye/lag_rule.py)",
    ),
    "nwm-storm-part-then-curve-number": (
        "python/tests/test_runoff.py::test_a_virtual_gauge_takes_the_water_models_storm_part_first",
        "python/tests/test_runoff.py::test_the_storm_part_leaves_out_a_steady_base",
        "python/tests/test_runoff.py::test_runoff_equation_as_the_handbook_gives_it",
        "python/tests/test_runoff.py::test_no_runoff_below_the_initial_abstraction_and_a_storm_accumulates",
        "python/tests/test_runoff.py::test_the_unit_hydrograph_keeps_the_water_and_peaks_at_its_time_to_peak",
        "python/tests/test_runoff.py::test_an_inflow_joins_below_the_last_gauge",
        "python/tests/test_runoff.py::test_an_inflow_above_the_last_gauge_is_refused",
        "check: held-out storms on gauged creeks, beside the National Water Model (tools/validation/virtual_gauges)",
    ),
    "held-or-rule": (
        "python/tests/test_releases.py::test_flood_rule_raises_the_release_once_the_top_is_reached",
        "python/tests/test_releases.py::test_flood_rule_holds_while_there_is_room",
        "python/tests/test_releases.py::test_missing_inputs_hold_the_release_and_say_why",
    ),
    "saint-venant-preissmann": (
        "crates/fdmr-math/src/saint_venant/tests.rs::uniform_flow_settles_at_mannings_normal_depth",
        "crates/fdmr-math/src/saint_venant/tests.rs::a_backwater_profile_matches_the_gradually_varied_flow_equation",
        "crates/fdmr-math/src/saint_venant/tests.rs::a_tide_in_a_closed_channel_stands_as_linear_theory_says",
        "crates/fdmr-math/src/saint_venant/tests.rs::each_channels_water_changes_by_its_time_weighted_end_flows",
        "crates/fdmr-math/src/saint_venant/tests.rs::a_steady_reach_balances_fourpts_three_point_momentum",
        "crates/fdmr-math/src/saint_venant/tests.rs::with_middle_sections_each_channels_water_changes_by_its_time_weighted_end_flows",
        "python/tests/test_dsm2_network.py::test_hydros_grid_is_its_computational_points_and_its_reaches_middles",
        "python/tests/test_dsm2_network.py::test_external_flows_are_kept_at_each_records_time",
        "crates/fdmr-math/src/saint_venant/tests.rs::a_river_over_its_bank_floods_the_ground_and_the_flood_downstream_is_lower",
        "crates/fdmr-math/src/shallow2d.rs::the_weir_is_critical_until_drowned_and_continuous_between",
        "crates/fdmr-math/src/shallow2d.rs::ground_behind_a_bank_starts_dry_and_stays_dry_below_its_crest",
        "crates/fdmr-math/src/shallow2d.rs::an_overtopped_bank_floods_the_ground_by_the_water_it_passes",
        "crates/fdmr-math/src/shallow2d.rs::a_flow_given_over_a_bank_reaches_dry_ground_whole",
        "crates/fdmr-math/src/shallow2d.rs::the_semi_implicit_step_floods_ground_as_the_explicit_one_does_in_a_tenth_of_the_steps",
        "crates/fdmr-math/src/shallow2d.rs::a_seiche_keeps_its_period_on_long_semi_implicit_steps",
        "crates/fdmr-math/src/shallow2d.rs::each_cell_changes_by_exactly_the_water_its_faces_passed",
        "crates/fdmr-math/src/saint_venant/tests.rs::ground_in_a_network_records_each_cells_water_and_what_its_faces_passed",
        "python/tests/test_flooded_ground.py::test_banks_are_found_on_the_ground_with_their_crests",
        "python/tests/test_flooded_ground.py::test_ground_in_a_network_floods_only_over_its_bank",
        "python/tests/test_dsm2_driver.py::test_drive_forcing_units_signs_weighting_and_gates",
        "python/tests/test_open_network.py::test_a_tide_and_a_river_run_through_a_small_network",
        "check: Delta flows and levels against USGS and CDEC stations, each cycle (check.html)",
        "check: Rhine-Meuse tidal levels against Rijkswaterstaat's stations, a held-out fortnight (tools/validation/rhine_meuse_tidal)",
    ),
    "dsm2-hydro": (
        "python/tests/test_dsm2.py::test_gate_states_from_tidal_flow_through_the_gate",
        "check: Delta flows and levels against USGS and CDEC stations, each cycle (check.html)",
    ),
    "dsm2-qual-ec": ("check: Delta conductance against stations, each cycle (check.html)",),
    "network-advection-dispersion": (
        "python/tests/test_transport.py::test_one_concentration_stays_so",
        "python/tests/test_transport.py::test_mass_is_kept",
        "python/tests/test_transport.py::test_a_front_travels_at_the_waters_speed_without_overshoot",
        "python/tests/test_transport.py::test_a_pulse_spreads_as_its_dispersion_says",
        "python/tests/test_transport.py::test_a_junction_mixes_by_flow",
        "python/tests/test_transport.py::test_a_pool_is_well_mixed_and_a_level_boundary_brings_its_concentration",
        "python/tests/test_transport.py::test_a_pulse_crosses_a_junction_as_if_it_were_not_there",
        "python/tests/test_transport.py::test_the_variance_budget_closes_and_tells_the_schemes_mixing_from_dispersion",
        "python/tests/test_transport.py::test_dispersion_takes_its_share_and_the_rest_is_the_schemes",
        "python/tests/test_transport.py::test_a_junction_that_only_passes_water_on_mixes_nothing_of_its_own",
        "python/tests/test_transport_state.py::test_the_variance_budget_comes_through_the_driver",
        "python/tests/test_transport_state.py::test_one_concentration_stays_so_on_our_solvers_water",
        "python/tests/test_transport_state.py::test_salt_from_the_sea_is_all_accounted_for_on_our_solvers_water",
        "python/tests/test_transport_state.py::test_one_water_then_another_carries_on_as_one",
        "python/tests/test_transport_state.py::test_the_blocks_output_reads_as_quals",
        "python/tests/test_dsm2_driver.py::test_our_transport_block_runs_on_the_drivers_own_water",
        "python/tests/test_transport_flooded.py::test_each_cell_changes_by_what_its_faces_passed",
        "python/tests/test_transport_flooded.py::test_one_concentration_stays_so_through_flooded_ground",
        "python/tests/test_transport_flooded.py::test_salt_carried_onto_flooded_ground_is_all_accounted_for",
        "python/tests/test_transport_flooded.py::test_the_ground_changes_the_salt_in_the_channel_its_flow_changed",
        "check: salinity and parcels with the ground and without, 2024 (tools/validation/flooded_ground/transport.py)",
    ),
    "tidal-storage": (
        "crates/fdmr-math/src/tidal_storage.rs::fixed_near_water_uptake_matches_the_continuous_mass_balance",
        "crates/fdmr-math/src/tidal_storage.rs::a_draining_store_releases_its_volume_fraction_without_exponential_bias",
        "crates/fdmr-math/src/tidal_storage.rs::a_plain_holds_its_area_times_the_depth_over_it",
        "crates/fdmr-math/src/tidal_storage.rs::water_in_is_the_mouths_and_water_out_leaves_its_own",
        "crates/fdmr-math/src/tidal_storage.rs::parcels_go_in_and_come_out_as_the_water_does",
        "crates/fdmr-compute/src/mesh/mod.rs::parcels_go_into_a_marsh_beside_the_mesh_on_the_flood_and_come_back_on_the_ebb",
        "python/tests/test_marsh_storage.py::test_the_tide_reaches_marsh_through_its_creek_and_not_behind_a_levee",
        "python/tests/test_marsh_storage.py::test_a_units_table_is_put_on_the_meshs_datum_at_its_mouth",
        "check: the units' prisms and tidal areas (tools/validation/marsh_storage/README.md)",
    ),
    "prescribed": ("python/tests/test_transport.py::test_a_land_unit_returns_the_salt_it_took_a_window_later",),
    "salt-balance": ("python/tests/test_transport.py::test_a_land_unit_returns_the_salt_it_took_a_window_later",),
    "soil-store": (
        "python/tests/test_transport.py::test_a_soil_store_returns_what_it_takes_over_its_own_time",
        "python/tests/test_transport.py::test_a_soil_store_holds_a_dry_seasons_salt_for_the_wet_season",
        "python/tests/test_transport.py::test_the_regions_land_units_have_a_store_each",
        "python/tests/test_transport.py::test_the_lands_own_salt_lifts_the_store_by_its_rate_over_the_drain",
        "python/tests/test_transport.py::test_a_land_types_salt_sources_are_per_area_per_year",
        "python/tests/test_transport.py::test_a_soil_store_can_start_where_a_pass_before_ended",
        "python/tests/test_transport.py::test_the_regions_land_types_give_their_own_salt_with_sources",
        "check: delta-land-drains (tools/validation/land_drains/drains_128.py)",
    ),
    "operated-surface-heat": (
        "python/tests/test_operated_quality.py::test_heat_budget",
        "python/tests/test_solver_publish.py::test_operated_layers",
    ),
    "operated-fine-bed": (
        "python/tests/test_operated_quality.py::test_reversing_bed",
        "python/tests/test_solver_publish.py::test_operated_layers",
    ),
    "dsm2-qual-heat": (
        "python/tests/test_dsm2.py::test_temperature_study_gives_every_inflow_a_series",
        "python/tests/test_dsm2.py::test_wet_bulb_gives_back_the_dew_points_vapour_pressure",
        "check: Delta water temperature against stations, each cycle (check.html)",
    ),
    "gtm-cohesive-settled-bed": (
        "python/tests/test_sediment.py::test_stokes_diameter_matches_the_settling_velocity",
        "python/tests/test_sediment.py::test_study_assigns_every_inflow_and_names_its_class",
        "check: suspended sediment against turbidity stations, each Delta cycle (sediment_checks, check.html)",
    ),
    "partition-settle-scour": (
        "crates/fdmr-compute/src/network/mod.rs::a_bound_release_splits_by_the_partition_coefficient",
        "crates/fdmr-compute/src/network/mod.rs::bound_parcels_settle_at_ws_over_depth",
        "crates/fdmr-compute/src/network/mod.rs::settling_and_scouring_at_equal_rates_leave_half_on_the_bed",
    ),
    "noaa-fvcom-forecast": (
        "python/tests/test_fvcom.py::test_a_coarse_mesh_covers_the_water_and_averages_exactly",
        "check: the Bay's currents, levels, salinity and temperature against stations, each cycle (check.html)",
    ),
    "network-outflow-match": ("python/tests/test_fvcom.py::test_the_outflow_correction_in_a_channel_is_q_over_the_cross_section",),
    "noaa-roms-forecast": (
        "python/tests/test_roms.py::test_s_levels_follow_roms_transforms",
        "python/tests/test_roms.py::test_the_water_carried_is_the_depth_mean_where_shallow",
        "python/tests/test_roms.py::test_a_current_on_the_faces_is_turned_east_and_north",
        "python/tests/test_roms.py::test_each_water_cell_is_two_triangles",
        "check: the coast's sea temperature against NDBC 46026, 46012 and 46013, currents against HF radar, level against "
        "the satellites' sea level, each cycle (coast reach.json)",
    ),
    "z-level-forecast": (
        "python/tests/test_sea.py::test_the_water_carried_is_weighted_by_the_depth_each_level_stands_for",
        "python/tests/test_sea.py::test_a_run_fetches_and_publishes_the_sea_as_a_coastal_reach",
    ),
    "spline-between-outputs": (
        "python/tests/test_roms.py::test_hours_between_outputs_follow_a_tide",
    ),
    "mesh-join-match": (
        "python/tests/test_roms.py::test_the_meshes_meet_node_for_node_along_the_join",
        "python/tests/test_roms.py::test_the_outer_mesh_carries_the_inner_meshs_flow_across_the_join",
        "crates/fdmr-compute/src/region.rs::a_parcel_crosses_from_one_mesh_to_the_other_and_back",
    ),
    "tides-plus-wind-fit": (
        "python/tests/test_roms.py::test_a_short_record_fits_only_the_tides_it_can_tell_apart",
        "python/tests/test_fvcom.py::test_the_extension_joins_the_forecast_without_a_jump",
    ),
    "tides-plus-outflow-fit": (
        "python/tests/test_fvcom.py::test_the_fit_recovers_tides_and_drift_from_two_hourly_samples",
        "python/tests/test_fvcom.py::test_the_extension_joins_the_forecast_without_a_jump",
        "python/tests/test_fvcom.py::test_the_remembered_stress_follows_a_slab_with_friction",
        "python/tests/test_fvcom.py::test_the_fit_finds_the_winds_drift_and_the_held_out_weeks_show_it",
        "python/tests/test_fvcom.py::test_past_the_wind_forecast_the_regressor_relaxes_to_the_mean",
    ),
    "station-misfit-spread": ("python/tests/test_fvcom.py::test_misfits_spread_through_the_water_not_across_land",),
    "windage-stokes-stranding": (
        "crates/fdmr-compute/src/mesh/mod.rs::what_floats_moves_with_the_wind_and_the_waves_and_strands_on_a_typed_shore",
        "python/tests/test_waves.py::test_the_surface_stokes_drift_of_a_narrow_banded_sea",
        "python/tests/test_waves.py::test_a_land_edge_takes_the_class_of_the_shoreline_nearest_it",
    ),
    "parcel-exchange": (
        "python/tests/test_exchange.py::test_a_pure_tide_brings_the_ebb_back_and_a_strong_drift_does_not",
        "python/tests/test_exchange.py::test_the_waters_age_is_how_long_since_it_left_the_sea",
        "crates/fdmr-compute/src/mesh/mod.rs::backward_runs_retrace_the_flow_and_say_where_the_water_came_from",
    ),
    "export-carried": ("python/tests/test_canals.py::test_sections_area_and_width",),
    "intake-lagged": ("python/tests/test_canals.py::test_water_reaches_a_place_after_the_canal_upstream_of_it_has_filled",),
    "advection-random-walk": (
        "crates/fdmr-compute/src/mesh/geometry.rs::reflected_segment_keeps_endpoint_and_first_shore_contact",
        "crates/fdmr-compute/src/mesh/geometry.rs::narrow_channel_preserves_moves_with_more_than_nine_reflections",
        "crates/fdmr-compute/src/mesh/geometry.rs::reflection_matches_closed_form_after_rotation_and_large_translation",
        "crates/fdmr-compute/src/mesh/geometry.rs::partitioned_reflected_path_keeps_its_remaining_distance",
        "crates/fdmr-compute/src/mesh/geometry.rs::shore_advection_has_no_alongshore_drift_from_timestep_refinement",
        "crates/fdmr-math/src/parcel.rs::no_dispersion_means_pure_advection",
        "crates/fdmr-math/src/parcel.rs::moment_method_recovers_k_from_parcels",
        "crates/fdmr-compute/src/mesh/mod.rs::uniform_flow_carries_a_parcel_exactly",
        "crates/fdmr-compute/src/mesh/mod.rs::spreading_matches_diffusion_and_stays_even_over_a_sloping_bed",
        "crates/fdmr-compute/src/mesh/mod.rs::mass_is_conserved_under_spreading",
        "crates/fdmr-compute/src/mesh/mod.rs::an_even_start_stays_even_where_the_diffusivity_varies",
        "python/tests/test_transport_flooded.py::test_parcels_cross_the_bank_into_the_ground_and_back",
        "crates/fdmr-compute/src/river.rs::mass_balances_with_decay_and_outflow",
    ),
    "parcel-backtrace": (
        "crates/fdmr-compute/src/network/backward.rs::water_traced_back_through_a_confluence_splits_by_the_rivers_flows",
        "crates/fdmr-compute/src/network/backward.rs::forward_then_back_finds_the_release",
        "crates/fdmr-compute/src/region.rs::a_cloud_traced_back_from_a_station_finds_its_release_point_and_time",
        "crates/fdmr-compute/src/region.rs::water_in_the_bay_is_traced_back_through_the_delta_to_its_river",
        "python/tests/test_exchange.py::test_water_on_the_coast_is_traced_back_across_the_join_into_the_bay",
        "python/tests/test_exchange.py::test_water_in_the_bay_is_traced_back_out_to_the_sea",
        "python/tests/test_backtrace_case.py::test_a_release_carried_forward_is_found_again_tracing_back",
        "python/tests/test_backtrace_case.py::test_the_case_script_scores_a_known_case",
    ),
    "estuarine-richardson": (
        "python/tests/test_stratification.py::test_ri_e_is_fischers_number_for_a_known_estuary",
        "python/tests/test_stratification.py::test_a_wedge_is_flagged_and_fresh_water_is_not",
        "python/tests/test_stratification.py::test_salt_within_a_tidal_excursion_of_a_seam_is_flagged",
    ),
    "knudsen-chlorinity": ("python/tests/test_network_run.py::test_salinity_from_chloride_is_knudsens",),
    "pss-78": ("crates/fdmr-math/src/salinity.rs::delta_waters_read_sensibly",),
    "conservative-overlap": (
        "python/tests/test_layers.py::test_remapping_keeps_the_depth_integral_between_any_two_schemes",
        "python/tests/test_layers.py::test_one_layer_spreads_evenly_and_many_average_to_one",
        "python/tests/test_layers.py::test_amounts_split_by_thickness_keep_their_total",
        "python/tests/test_layers.py::test_a_correction_below_zero_reduces_the_stratification_and_keeps_the_mean",
        "python/tests/test_fvcom.py::test_published_layers_average_to_the_depth_mean_exactly",
        "check: the Bay's layers against USGS's cruise profiles (tools/validation/bay_layers)",
    ),
    "first-order": (
        "crates/fdmr-math/src/decay.rs::half_left_after_one_half_life",
        "crates/fdmr-math/src/decay.rs::steps_compose",
    ),
    "lateral-mixing-to-typed-banks": (
        "crates/fdmr-math/src/fate.rs::banks_are_met_by_lateral_mixing",
        "crates/fdmr-math/src/fate.rs::first_passage_matches_a_simulated_walk",
        "crates/fdmr-compute/src/network/banks.rs::floating_parcels_strand_at_the_meeting_rate",
        "crates/fdmr-compute/src/network/banks.rs::refloating_balances_stranding",
        "crates/fdmr-compute/src/network/banks.rs::what_does_not_float_or_has_no_typed_bank_never_strands",
        "crates/fdmr-math/src/fate.rs::a_channels_n_is_its_bed_and_banks_by_wetted_perimeter",
        "crates/fdmr-compute/src/network/banks.rs::a_rougher_bank_mixes_faster_by_its_share_of_the_wetted_perimeter",
        "python/tests/test_banks.py::test_a_channel_takes_the_bank_type_along_most_of_it",
    ),
    "theta-correction": (
        "crates/fdmr-math/src/fate.rs::rates_with_temperature",
        "crates/fdmr-math/src/fate.rs::rates_follow_the_water_along_the_path",
        "crates/fdmr-compute/src/network/banks.rs::rates_follow_the_channels_temperature",
    ),
    "fingas-empirical": (
        "crates/fdmr-math/src/fate.rs::evaporation_follows_fingas_logarithmic_law",
        "crates/fdmr-math/src/fate.rs::evaporation_in_steps_adds_up_to_fingas",
    ),
    "streeter-phelps-with-companions": (
        "crates/fdmr-math/src/fate.rs::the_sag_is_streeter_phelps",
        "crates/fdmr-math/src/fate.rs::a_companion_follows_its_own_rate",
        "crates/fdmr-math/src/fate.rs::carried_step_by_step_with_held_rates_is_the_closed_form",
    ),
    "oconnor-dobbins": ("crates/fdmr-math/src/fate.rs::rates_with_temperature",),
    "mancini-with-sunlight": (
        "crates/fdmr-math/src/fate.rs::bacteria_die_faster_in_salt_warmth_and_light",
        "crates/fdmr-math/src/fate.rs::bacteria_die_faster_in_the_sun_along_the_path",
        "crates/fdmr-math/src/fate.rs::clear_sky_sunlight_by_fao56",
    ),
    "mackay-water-uptake": ("crates/fdmr-math/src/fate.rs::an_oil_takes_up_water_by_mackays_law_after_its_onset",),
    "apha-fresh-water": ("crates/fdmr-math/src/fate.rs::oxygen_saturation_textbook_values",),
    "areal-first-order": (
        "crates/fdmr-math/src/fate.rs::uptake_is_the_areal_rate_over_the_depth",
        "crates/fdmr-compute/src/network/places.rs::a_place_takes_up_at_its_areal_rate_over_the_depth",
        "python/tests/test_places.py::test_places_json_gives_each_reachs_kinds_and_burial",
    ),
    "settle-without-scour": ("crates/fdmr-compute/src/network/places.rs::bound_parcels_settle_in_a_pool_and_are_buried",),
    "koc-foc": ("check: python -I tools/substances.py --check (each pesticide's Kd from its sourced Koc and foc)",),
    "bioaccumulation-factor": ("crates/fdmr-compute/src/network/places.rs::element_concentration_is_mass_over_volume",),
    "boom-and-skimmers": (
        "crates/fdmr-math/src/fate.rs::a_boom_holds_below_its_speed",
        "crates/fdmr-math/src/fate.rs::skimmers_take_their_capacity",
        "crates/fdmr-compute/src/network/places.rs::skimmers_take_what_floats",
        "crates/fdmr-compute/src/network/places.rs::a_boom_holds_until_the_current_beats_it",
    ),
}


@dataclass(frozen=True)
class Candidate:
    kind: str
    part: str
    name: str
    known: str
    why_not: str
    issue: str


# Unsourced candidates, parked (issue #26). None of them runs.
CANDIDATES: tuple[Candidate, ...] = (
    Candidate("1d-tidal-network", "sediment", "two-settling-classes",
              "Delta microflocs average 1.63 mm/s (Manning and Schoellhamer, 2015 conference abstract, preliminary, ref:manning2015egu); "
              "South Bay slow class 0.014 mm/s in autumn (Brand et al. 2015, ref:brand2015)",
              "no published Delta source for the mass split between the classes; DWR's own two-class calibration "
              "(sand and fines, 2019) was tried and is worse model-wide", "#24"),
    Candidate("1d-tidal-network", "sediment", "wind-wave-resuspension",
              "fetch-limited waves (USACE Coastal Engineering Manual II-2); measured wave heights in the Delta's "
              "flooded islands (Lacy et al. 2023, ref:lacy2023; Jones et al. 2008, ref:jones2008franks)",
              "the wave stress depends on a bed roughness z0 with no Delta value, and DSM2's flooded islands have no "
              "sediment bed in GTM", "#24"),
    Candidate("1d-tidal-network", "sediment", "depth-limited-bed",
              "critical stress rising as the bed erodes (Schoellhamer et al. 2017, ref:schoellhamer2017, p. 807)",
              "its slope comes from Franks Tract alone, r2 0.40", "#24"),
    Candidate("1d-tidal-network", "sediment-checks", "turbidity-floor",
              "USGS site fits give about 3.3 mg/L at 1 FNU; organic matter is 10-16% of suspended solids in "
              "October (Mathers et al. 2025, ref:mathers2025)",
              "a derived number, and it changes how the checks score, not the model", "#24"),
    Candidate("river-routing", "lateral-mixing", "bend-mixing",
              "Fischer 1969 (ref:fischer1969): eps_t/(d u*) = 25 (U/u*)^2 (d/R)^2; Baek and Lee 2023 (ref:baeklee2023) fit "
              "33 rivers' measured mixing on (U/u*)(d/R)",
              "raising the mixing in bends lowers the long-range spreading below Fischer's K; it needs each reach's "
              "bend radius R. Deng et al.'s law (ref:deng2001), adopted for #145, raises the mixing with W/d and U/u* "
              "instead, which every reach has", "#27"),
    Candidate("river-routing", "dead-zone-storage", "pool-riffle-storage",
              "every Maryland dye cloud (ref:nordin1974) is more skewed than shear gives (measured 0.7-3.1, predicted "
              "0.2-1.4); storage at the Rhine's exchange rate, ratio about 0.1-0.2 at the slow releases (U/u* near 2) "
              "and 0-0.05 at the faster ones, fits them (tools/validation/maryland_dye, the diagnosis)",
              "no general law for a stream's storage ratio is both verifiable and held out: Cheong and Seo 2003 and "
              "Pedersen 1977 were fitted on data that include the Maryland streams, and Thackston and Schnelle 1970 "
              "could not be read in the original", "#145"),
    Candidate("1d-tidal-network", "sediment-checks", "hls-turbidity-glint-screened",
              "HLS v2.0 reflectance (ref:hls2) through Dogliotti et al. 2015 (ref:dogliotti2015) against 20 turbidity "
              "stations, Jul-Nov 2026: with the sun 40 degrees or more from overhead, 40 matchups all within a factor of "
              "2 (median 1.10, Spearman 0.86); with a higher sun, glint, 2.9 times high (tools/validation/satellite_turbidity)",
              "the 40-degree cut was found in the same data; it needs a glint screen fixed beforehand and a held-out "
              "season before it checks the model's mud", "#16"),
    Candidate("fishing", "white-sturgeon", "salinity-bands",
              "FDMR's reading of Sellheim et al. 2022's habitat classes; CDFW's trammel-net survey agrees above "
              "16 psu, where salinity follows place",
              "moderate to weak evidence; too little survey salinity to choose new scores", "#25"),
    Candidate("all", "emulsification", "adios2-water-uptake",
              "NOAA's PyGNOME takes up water at 6 K0Y U^2 / d_max, K0Y 2.02e-6, d_max 1e-5 m, through the interfacial "
              "area (Lehr et al. 2002, the code read, the paper not); Mackay's law is registered instead",
              "Lehr et al. 2002 could not be read (closed access), so its constants are not sourced", "#137"),
    Candidate("all", "dissolution", "aromatics-mass-transfer",
              "under 0.1% (very heavy oil) to 2% (gasoline) of a spill dissolves (ref:noaa2002fate, p. 12); PyGNOME's "
              "dissolution is 'partially implemented ... not thoroughly validated', and NOAA's own notes restate Cohen, Mackay "
              "and Shiu 1980's law unchecked; MEDSLIK-II has no dissolution term (ref:dedominicis2013)",
              "too small a share to change the balance, and no validated law with constants could be read (Cohen et al. "
              "1980 and Riazi and Edalat 1996 are closed access)", "#137"),
    Candidate("1d-tidal-network", "stranding", "shore-holding-capacity",
              "how much oil a square metre of shore holds by shore type and viscosity class (Gundlach 1987, ref:gundlach1987, "
              "in Etkin et al. 2007 Table 6, ref:etkin2007): marsh 0.006 / 0.030 / 0.040 m3/m2 for light (under 30 cS), "
              "medium and heavy oils, sand 0.004 / 0.017 / 0.025, tidal flat 0.003 / 0.006 / 0.010; applied over the band "
              "the tide covers, its width from the tide's range over the shore's slope (p. 15). The only widths given are "
              "Gundlach's for a 4 m tide and 1 m swash (Table O3: marsh 10 m, tidal flat 20 m, sand 90 + 22 m)",
              "a bank takes all the oil that meets it for now: no Delta bank's slope or oiled band is published, Gundlach's "
              "widths are for a 4 m tide (the Delta's is about 1 m), and the oils' viscosities at the water's temperature "
              "were not read, so neither the band nor the class is sourced", "#137"),
    Candidate("1d-tidal-network", "uptake-by-place", "bed-denitrification",
              "the Delta's sediments denitrify 0.6-1.0 mmol N/m2/d (Cornwell, Glibert and Owens 2014, Estuaries and Coasts "
              "37, 1120-1133, by N2/Ar; Mildred Island among the sites); in March 2012, at 40-43 umol/L of nitrate, nitrate "
              "went into the flooded islands' beds at about 13-120 umol/m2/h (their Fig. 3, read off the bars), a transfer "
              "of about 0.04-0.07 m/d (our calculation); in September the beds gave nitrate out",
              "the transfer comes from one season's bars read off a figure, and in the other season the beds were a source: "
              "not a rate to put on a release's nitrate", "#136"),
    Candidate("all", "partition", "phosphate-kd",
              "exchangeable phosphate's partition on French coastal sediments ranges 30-3,800 L/kg (Andrieux-Loyer and "
              "Aminot 2023, ECSS 281, 108218); searched again for each of the model's estuaries "
              "(#136): no Kd, isotherm or EPC0 found",
              "no value for any of the model's estuaries: the one found spans two orders of magnitude", "#136"),
    Candidate("1d-tidal-network", "pool-settling", "burial-by-accretion",
              "Delta marsh peat accretes 0.03-0.49 cm/yr over millennia (Drexler et al. 2009); Richardson Bay 0.89 cm/yr over "
              "a 33 cm mixed layer (Fuller et al. 1999)",
              "no accretion rate for the Delta's flooded islands or forebays", "#32"),
    Candidate("all", "risk-to-fish", "uptake-kinetics",
              "a fish's uptake and loss rates (a one-compartment model) by substance and species; for selenium the "
              "Bay's clams lose it at 0.025/d (Schlekat et al. 2002, as the North Bay TMDL gives it, ref:sfbrwqcb2015se, "
              "Table 6), and fish take several months to come to steady state in flowing water (ref:epa2016se, p. xvi)",
              "no loss rate for a sturgeon was found for selenium, mercury or PFAS (#135: the UC Davis feeding studies give "
              "single-dose compartment rates in hours, not a whole-body rate); the steady-state factor gives the most a fish "
              "would reach", "#135"),
    Candidate("1d-tidal-network", "salinity-start", "gauge-optimal-interpolation",
              "a forecast's salt corrected toward the gauges' tidal-day means by optimal interpolation along the channels "
              "(fdmr_plugins.transport.assimilate, #192; data assimilation in estuary forecasting, ref:lai2021assim), "
              "gauges held out to judge it; built, with its hindcast skill check (tools/validation/assimilation)",
              "not yet shown to forecast the held-out gauges better than the model's own start; and the Delta's published "
              "salinity is DWR's QUAL, which cannot start from it: only our own transport block can", "#192"),
    Candidate("fishing", "white-sturgeon", "run-cue-40-m3s",
              "FDMR's reading of Schaffter 1997 and Heublein et al. 2017",
              "not calibrated: the size and the day-over-day timescale are a reading", "#25"),
    Candidate("all", "biogeomorphology", "slow-clock-five-archetypes",
              "species-blind slow-clock side-car (`crates/fdmr-math/src/biology.rs`, `fdmr_plugins.biology.sidecar`) "
              "mapping regional organism rosters onto five physical archetypes (`submerged_mat`, `floating_mat`, "
              "`bank_locker`, `porous_dam`, `mobile_disturber`) and human mechanical/chemical clearing overrides "
              "(extra Manning n, ref:arcement1989; cross-section blockage, ref:chow1959; Beer-Lambert light and "
              "herbicide decay BOD pulse, ref:chapra2008qual2k, ref:chapra1997)",
              "engine and plug-in built and unit-tested; regional organism rosters (`biology.toml`) and held-out "
              "stage/turbidity/DO field checks still to be sourced region by region", "#276"),
)
