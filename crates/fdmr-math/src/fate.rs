//! What happens to a released substance apart from where the water carries it
//! (#32): its weathering. Pure calculation, nothing about any place.
//!
//! A parcel carries the mass of one substance (its carrier: an oil, or a
//! sewage's oxygen demand). Over its life the carrier
//!
//! - breaks down at a first-order rate (a half-life), into `decayed`;
//! - evaporates by its age, by Fingas's empirical laws (`Evaporation`),
//!   into `to air`;
//!
//! and may carry companions released with it in fixed proportion, each lost
//! at its own first-order rate (a sewage's ammonia and bacteria), and the
//! oxygen deficit their breakdown leaves in the water, which the air
//! restores (Streeter and Phelps). Each companion's and the deficit's share
//! of the carrier rides with the parcel (`Weathering::share`), so a parcel
//! carries one mass and the rest follows. The rates are worked out at
//! release, from the water where it is released (temperature, depth, speed),
//! and worked out again each step from the water where the parcel is
//! (#137: `Weathering::advance`, by each rate's `Laws`); where that water is
//! not known, the last rates are held. Each step takes the shares on by the
//! closed form for rates held over the step, so with rates that never change
//! a parcel's shares are Streeter and Phelps's, by its age alone.
//!
//! The laws, each with its source:
//! - first-order breakdown with temperature, k(T) = k20 θ^(T-20) (`arrhenius`;
//!   Chapra 1997, ref:chapra1997);
//! - evaporation of oils, %Ev = (a + b T) ln t or (a + b T) √t, t in minutes
//!   (Fingas 2013, ref:fingas2013);
//! - the oxygen sag below a release of oxygen demand (Streeter and Phelps,
//!   Chapra 1997 Lecture 21, ref:chapra1997), reaeration by O'Connor and
//!   Dobbins (`reaeration`) and saturation (`oxygen_saturation`), both as
//!   QUAL2K gives them (ref:chapra2008qual2k);
//! - bacteria die-off with salinity, temperature and light (`bacteria_die_off`;
//!   Mancini 1978, ref:mancini1978, as Bowie et al. 1985 give it, ref:bowie1985);
//! - a floating parcel meeting a channel's banks by lateral mixing
//!   (`bank_meeting_rate`; Fischer et al. 1979, ref:fischer1979).

/// Seconds in a day.
const DAY: f64 = 86_400.0;

/// How evaporation grows with time (Fingas 2013, ref:fingas2013): most oils
/// as the logarithm of time, diesel-like oils as its square root.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum EvaporationLaw {
    Logarithmic,
    SquareRoot,
}

/// An oil's evaporation by its age: the percentage of the mass released that
/// has evaporated after t minutes is (a + b T) ln t, or (a + b T) √t, at the
/// water's temperature T, °C (Fingas 2013, ref:fingas2013), up to `most`.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Evaporation {
    pub law: EvaporationLaw,
    pub a: f64,
    pub b: f64,
    /// The water's temperature, °C, held over the parcel's life.
    pub temperature: f64,
    /// The most that can evaporate, as a fraction of the mass released (the
    /// part of the oil that boils off; 1 for all of it).
    pub most: f64,
}

impl Evaporation {
    /// The fraction of the mass released that has evaporated by `age` s.
    #[must_use]
    pub fn fraction(&self, age: f64) -> f64 {
        let minutes = age / 60.0;
        let f = match self.law {
            // Fingas's logarithmic law starts at one minute (ln 1 = 0).
            EvaporationLaw::Logarithmic => {
                if minutes > 1.0 {
                    minutes.ln()
                } else {
                    0.0
                }
            }
            EvaporationLaw::SquareRoot => minutes.max(0.0).sqrt(),
        };
        let pct = (self.a + self.b * self.temperature) * f;
        (pct / 100.0).clamp(0.0, self.most.clamp(0.0, 1.0))
    }

    /// The age, s, at which `fraction` of the mass released has evaporated
    /// (the law turned round); infinite if it never does.
    #[must_use]
    pub fn age_at(&self, fraction: f64) -> f64 {
        let rate = (self.a + self.b * self.temperature) / 100.0;
        if fraction <= 0.0 {
            return 0.0;
        }
        if rate <= 0.0 || fraction > self.most.clamp(0.0, 1.0) {
            return f64::INFINITY;
        }
        let minutes = match self.law {
            EvaporationLaw::Logarithmic => (fraction / rate).exp(),
            EvaporationLaw::SquareRoot => (fraction / rate).powi(2),
        };
        minutes * 60.0
    }
}

/// A companion of the carrier, released with it in fixed proportion and lost
/// at its own first-order rate: a sewage's ammonia, or its bacteria.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Companion {
    /// Amount per kg of the carrier at release (kg, or a count for bacteria).
    pub per_carrier: f64,
    /// Its first-order loss rate, 1/s.
    pub rate: f64,
    /// Oxygen its loss takes from the water, kg O2 per unit (4.57 for
    /// ammonia nitrogen nitrified; 0 for none).
    pub oxygen: f64,
}

/// The most companions a parcel carries.
pub const COMPANIONS: usize = 2;

/// The most bank types a region may give (`Weathering::shores`).
pub const BANK_TYPES: usize = 8;

/// The most kinds of place a region may give its channels and pools
/// (`Weathering::areal`): a channel, a tidal wetland, a flooded island, ...
pub const PLACE_TYPES: usize = 4;

/// What a floating substance does where it meets one type of bank. The
/// default strands nothing. (Single precision keeps a parcel's weathering small.)
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct Shore {
    /// The share of its meetings with the bank at which it strands, 0 to 1.
    pub stick: f32,
    /// How long it stays stranded before the water takes it back: a
    /// half-life, s. 0: it stays.
    pub refloat: f32,
}

impl Shore {
    /// The rate at which it strands, 1/s, meeting the bank at `meeting` 1/s.
    #[must_use]
    pub fn strand_rate(self, meeting: f64) -> f64 {
        meeting * f64::from(self.stick.clamp(0.0, 1.0))
    }

    /// The rate at which a stranded parcel is taken back, 1/s.
    #[must_use]
    pub fn refloat_rate(self) -> f64 {
        let h = f64::from(self.refloat);
        if h.is_finite() && h > 0.0 {
            std::f64::consts::LN_2 / h
        } else {
            0.0
        }
    }
}

/// What happens to a parcel's mass besides being carried. `Default` is a
/// conservative substance that does not float.
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct Weathering {
    /// The carrier's half-life, s: its first-order breakdown. None for none.
    pub half_life: Option<f64>,
    /// The carrier's evaporation by age, for an oil.
    pub evaporation: Option<Evaporation>,
    /// Oxygen the carrier's breakdown takes from the water, kg per kg (1 for
    /// oxygen demand, BOD; 0 for none).
    pub oxygen: f64,
    pub companions: [Option<Companion>; COMPANIONS],
    /// Where oxygen is taken: the reaeration rate that restores it, 1/s.
    pub reaeration: Option<f64>,
    /// Whether it floats (an oil): it can strand on a bank.
    pub floats: bool,
    /// What it does at each bank type, for a floating substance (`Shore`).
    pub shores: [Shore; BANK_TYPES],
    /// The share of the wind at 10 m a floating parcel moves with besides the
    /// surface current (windage, issue #114), as the low and high ends of a
    /// range each parcel draws its own from (0, 0 for none).
    pub windage: [f32; 2],
    /// Its windage is a leeway: the wind's and the waves' drift together,
    /// measured against the water, so no Stokes drift is added (#114).
    pub leeway: bool,
    /// Its uptake by place: an areal removal rate, m/s, for each kind of
    /// place (`PLACE_TYPES`), lost at that rate over the water's depth there
    /// (the first-order areal model of treatment wetlands, Kadlec and Wallace
    /// 2009, ref:kadlec2009). 0 where it is not taken up.
    pub areal: [f32; PLACE_TYPES],
    /// A containment boom where it is released: it is held there while the
    /// current stays below this speed, m/s, and escapes for good once it
    /// does not (`held`). 0 for no boom.
    pub boom: f32,
    /// When its mass was released, s; set when its first parcel is made
    /// (`released_at`), and kept as it passes from reach to reach.
    pub origin: Option<f64>,
    /// Where it has been (`crate::visits`): kept as it passes from reach to
    /// reach, so a parcel that leaves an area and comes back is known as one
    /// coming back (#162, #197).
    pub visits: crate::visits::Visits,
    /// How its rates follow the water it is in (#137): with these, every
    /// rate is worked out again where the parcel is, each step
    /// (`Weathering::advance`); without, the rates it was given are held.
    pub laws: Laws,
    /// Each companion's amount and the oxygen deficit, per kg of carrier,
    /// as its rates have taken them so far (`advance`), then an oil's water
    /// content, its emulsion's share of water (`emulsion`); None before its
    /// first step (each companion then its `per_carrier`, no deficit, no water).
    pub along: Option<[f64; COMPANIONS + 3]>,
    /// An oil's emulsion (#137): from when it takes up water, and the most it holds.
    pub emulsion: Option<Emulsion>,
    /// Whether the parcel is frozen inside frazil/sheet ice (`#275`, `ref:fingashollebone2003`),
    /// halting evaporation, decay, emulsification, and transformation clocks until spring melt-out.
    pub encapsulated: bool,
    /// Instantaneous first-order transformation rate (`1/s`) into `Part::Transformed` (`#278`).
    pub transformation_rate: f64,
}

/// Mackay's emulsification rate constant, 1/s: an oil takes up water at
/// `dY/dt = C2 (W/W0 + 1)^2 (1 - Y / Y_max)`, W the wind at 10 m, W0 1 m/s
/// (Mackay et al. 1979, as MEDSLIK-II gives it: De Dominicis et al. 2013,
/// ref:dedominicis2013, eq. B15 and Table 2, C2 = 1.6e-6 /s).
pub const EMULSION_RATE: f64 = 1.6e-6;

/// An oil's emulsion (#137): it starts once `onset` of the oil has
/// evaporated, and holds at most `y_max` water (its ADIOS record).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Emulsion {
    pub onset: f64,
    pub y_max: f64,
}

/// The water content of an emulsion after `dt` s from `y`, by Mackay's law
/// with the wind `wind` m/s at 10 m held over the step (`EMULSION_RATE`):
/// `Y_max - (Y_max - Y) e^(-C2 (W + 1)^2 dt / Y_max)`.
#[must_use]
pub fn emulsify(y: f64, y_max: f64, wind: f64, dt: f64) -> f64 {
    let y_max = y_max.clamp(0.0, 0.99);
    if y_max <= 0.0 || dt <= 0.0 {
        return y.clamp(0.0, y_max.max(0.0));
    }
    let k = EMULSION_RATE * (wind.abs() + 1.0).powi(2) / y_max;
    y_max - (y_max - y.min(y_max)) * (-k * dt).exp()
}

/// The water where a parcel is, for its rates along its path (#137). NaN
/// for what is not known there: the rate it was given is kept.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Water {
    /// °C.
    pub temperature: f64,
    /// Practical salinity.
    pub salinity: f64,
    /// m.
    pub depth: f64,
    /// Mean speed, m/s.
    pub speed: f64,
    /// Suspended sediment, mg/L, for the light's extinction.
    pub ssc: f64,
    /// The wind's speed at 10 m, m/s, for an oil's emulsion.
    pub wind: f64,
    /// Dissolved oxygen, mg/L, for hypoxia-triggered pollutant transformation (`#278`).
    pub dissolved_oxygen: f64,
}

impl Water {
    /// Nothing known: every rate held.
    pub const UNKNOWN: Self = Self {
        temperature: f64::NAN,
        salinity: f64::NAN,
        depth: f64::NAN,
        speed: f64::NAN,
        ssc: f64::NAN,
        wind: f64::NAN,
        dissolved_oxygen: f64::NAN,
    };
}

impl Default for Water {
    fn default() -> Self {
        Self::UNKNOWN
    }
}

/// How a companion's loss follows the water (#137).
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum CompanionLaw {
    /// First order: its rate at 20 °C, 1/s, and θ (`arrhenius`).
    FirstOrder { k20: f64, theta: f64 },
    /// Bacteria by Mancini's law (`bacteria_die_off`): with the temperature
    /// and salinity, and sunlight where `Laws::sun` is given.
    Bacteria,
}

/// Sunlight on a parcel (#137): where the sun is reckoned from, and how
/// fast the water takes the light away with depth.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Sun {
    /// Degrees north and east.
    pub lat: f64,
    pub lon: f64,
    /// The share of the clear-sky light that reaches the water, 0 to 1 (1:
    /// a clear sky, the most it can be).
    pub clear: f64,
    /// The light's extinction, ke = `ke0` + `ke_per_ssc` SSC, 1/m with SSC in
    /// mg/L (a linear law on the suspended sediment, as Cloern 1987 fits it).
    pub ke0: f64,
    pub ke_per_ssc: f64,
}

/// Environment-triggered transformation of an inert carrier into a bioavailable
/// daughter species under hypoxic/anoxic conditions (`#278`; Ullrich et al. 2001,
/// `ref:ullrich2001`; Guimaraes et al. 2000, `ref:guimaraes2000`).
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct TransformationLaw {
    /// Dissolved-oxygen threshold, mg/L, below which anaerobic microbial methylation ramps up.
    pub do_threshold_mg_l: f64,
    /// Transformation rate at 20 °C under full anoxia (`DO -> 0`), 1/s.
    pub k20_anoxic_per_s: f64,
    /// Baseline oxic transformation rate at 20 °C when `DO >= do_threshold_mg_l`, 1/s.
    pub k20_oxic_per_s: f64,
    /// Arrhenius temperature factor `theta` (`k(T) = k20 * theta^(T - 20)`).
    pub theta: f64,
}

impl TransformationLaw {
    /// Instantaneous transformation rate `k_trans(T, DO)` (`1/s`).
    #[must_use]
    pub fn rate_at(&self, temp_c: f64, do_mg_l: f64) -> f64 {
        let t = if temp_c.is_finite() { temp_c } else { 20.0 };
        let k20 = if do_mg_l.is_finite()
            && self.do_threshold_mg_l > 0.0
            && do_mg_l < self.do_threshold_mg_l
        {
            let anoxic_share = ((self.do_threshold_mg_l - do_mg_l.max(0.0))
                / self.do_threshold_mg_l)
                .clamp(0.0, 1.0);
            self.k20_oxic_per_s.max(0.0)
                + anoxic_share
                    * (self.k20_anoxic_per_s.max(0.0) - self.k20_oxic_per_s.max(0.0)).max(0.0)
        } else {
            self.k20_oxic_per_s.max(0.0)
        };
        arrhenius(k20, self.theta.max(0.1), t).max(0.0)
    }
}

/// How a parcel's rates follow the water it is in (#137): each rate's value
/// at 20 °C with its temperature factor, so it can be worked out again where
/// the parcel is (`Weathering::advance`). Default: none, every rate held.
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct Laws {
    /// The carrier's breakdown: its rate at 20 °C, 1/s, and θ.
    pub carrier: Option<(f64, f64)>,
    pub companions: [Option<CompanionLaw>; COMPANIONS],
    /// Reaeration's θ: O'Connor and Dobbins's rate from the speed and depth
    /// where it is (`reaeration`).
    pub reaeration: Option<f64>,
    /// Each kind of place's areal rate at 20 °C, m/s, and its θ (0, 0 for none).
    pub areal: [(f32, f32); PLACE_TYPES],
    /// Sunlight on its bacteria; None: in the dark.
    pub sun: Option<Sun>,
    /// Whether an oil's evaporation follows the water's temperature.
    pub evaporation: bool,
    /// Optional hypoxia-triggered carrier-to-daughter species transformation (`#278`).
    pub transformation: Option<TransformationLaw>,
}

impl Laws {
    /// Whether any rate follows the water.
    #[must_use]
    pub fn any(&self) -> bool {
        self.carrier.is_some()
            || self.companions.iter().any(Option::is_some)
            || self.reaeration.is_some()
            || self.areal.iter().any(|a| a.0 > 0.0)
            || self.evaporation
            || self.transformation.is_some()
    }
}

/// What became of a parcel's mass over one step, kg.
#[derive(Debug, Clone, Copy, PartialEq, Default)]
pub struct Loss {
    pub kept: f64,
    pub decayed: f64,
    pub to_air: f64,
}

/// Which part of a parcel to count or show.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum Part {
    /// The carrier itself.
    #[default]
    Carrier,
    /// Companion `i`.
    Companion(usize),
    /// The oxygen deficit left in the water, kg O2.
    Deficit,
    /// The carrier dissolved in the water: not bound to sediment.
    Dissolved,
    /// The water an oil's emulsion has taken up, as m³ per m³ of oil (#137).
    Emulsion,
    /// Bioavailable transformed daughter share of a conservative carrier (e.g. `MeHg` from Hg, `#278`).
    Transformed,
}

impl Weathering {
    /// Breakdown by half-life alone (the release of #16), s; None or a
    /// non-positive or non-finite value for none.
    #[must_use]
    pub fn decaying(half_life: Option<f64>) -> Self {
        Self {
            half_life: half_life.filter(|h| h.is_finite() && *h > 0.0),
            ..Self::default()
        }
    }

    /// The same, released at `t` unless its release time is already known.
    #[must_use]
    pub fn released_at(self, t: f64) -> Self {
        Self {
            origin: self.origin.or(Some(t)),
            ..self
        }
    }

    /// The age of its mass at `t`, s.
    #[must_use]
    pub fn age(&self, t: f64) -> f64 {
        self.origin.map_or(0.0, |o| (t - o).max(0.0))
    }

    /// The carrier's first-order rate, 1/s.
    #[must_use]
    pub fn rate(&self) -> f64 {
        self.half_life.map_or(0.0, |h| std::f64::consts::LN_2 / h)
    }

    /// What becomes of `mass` (kg) over `dt` s from time `t`: evaporated by
    /// its age first, then broken down by its half-life.
    #[must_use]
    pub fn step(&self, mass: f64, t: f64, dt: f64) -> Loss {
        if self.encapsulated || dt <= 0.0 {
            return Loss {
                kept: mass,
                decayed: 0.0,
                to_air: 0.0,
            };
        }
        let mut kept = mass;
        let mut to_air = 0.0;
        if let Some(ev) = &self.evaporation {
            let (a0, a1) = (self.age(t), self.age(t + dt));
            let (e0, e1) = (ev.fraction(a0), ev.fraction(a1));
            let left = if e0 < 1.0 {
                ((1.0 - e1) / (1.0 - e0)).clamp(0.0, 1.0)
            } else {
                0.0
            };
            to_air = kept * (1.0 - left);
            kept *= left;
        }
        let r = crate::decay::remaining_fraction(dt, self.half_life);
        let decayed = kept * (1.0 - r);
        Loss {
            kept: kept * r,
            decayed,
            to_air,
        }
    }

    /// What becomes of `mass` (kg) over `dt` s from time `t`, in `water`
    /// (#137): its rates worked out again for the water where it is (where
    /// it has `laws` and the water is known; held where not), then its
    /// companions and oxygen deficit taken on by those rates, then its
    /// carrier evaporated and broken down (`step`).
    pub fn advance(&mut self, mass: f64, t: f64, dt: f64, water: &Water) -> Loss {
        if self.encapsulated {
            if dt > 0.0 {
                if let Some(o) = &mut self.origin {
                    *o += dt;
                }
            }
            return Loss {
                kept: mass,
                decayed: 0.0,
                to_air: 0.0,
            };
        }
        if self.laws.any() {
            self.retune(water, t + dt / 2.0);
        }
        self.carry(dt);
        self.emulsify(t, dt, water.wind);
        self.step(mass, t, dt)
    }

    /// An oil's emulsion over `dt` s from `t` (#137): once the share of it
    /// evaporated by its age reaches the onset, it takes up water by
    /// Mackay's law (`emulsify`) in the wind there, `wind` m/s at 10 m (calm
    /// where not known: the slowest it can be).
    pub fn emulsify(&mut self, t: f64, dt: f64, wind: f64) {
        let (Some(em), Some(ev)) = (self.emulsion, self.evaporation) else {
            return;
        };
        let start = ev.age_at(em.onset);
        let (a0, a1) = (self.age(t), self.age(t + dt));
        if a1 <= start {
            return;
        }
        let w = if wind.is_finite() { wind } else { 0.0 };
        let mut s = self.along.unwrap_or_else(|| self.released_shares());
        s[COMPANIONS + 1] = emulsify(s[COMPANIONS + 1], em.y_max, w, a1 - a0.max(start));
        self.along = Some(s);
    }

    /// Each part's share at release: every companion's `per_carrier`, no
    /// deficit, no water.
    fn released_shares(&self) -> [f64; COMPANIONS + 3] {
        let mut s = [0.0; COMPANIONS + 3];
        for (i, c) in self.companions.iter().enumerate() {
            s[i] = c.map_or(0.0, |c| c.per_carrier);
        }
        s
    }

    /// Every rate with a law worked out for `water` at time `t` (s, UTC);
    /// a rate whose water is not known is left as it was.
    pub fn retune(&mut self, water: &Water, t: f64) {
        let l = self.laws;
        let temp = water.temperature;
        let known = |v: f64| v.is_finite();
        if known(temp) {
            if let Some((k20, theta)) = l.carrier {
                let k = arrhenius(k20, theta, temp);
                self.half_life = if k > 0.0 {
                    Some(std::f64::consts::LN_2 / k)
                } else {
                    None
                };
            }
            for (i, a) in l.areal.iter().enumerate() {
                if a.0 > 0.0 {
                    #[allow(clippy::cast_possible_truncation)]
                    let k = arrhenius(f64::from(a.0), f64::from(a.1), temp) as f32;
                    self.areal[i] = k;
                }
            }
            if let (true, Some(ev)) = (l.evaporation, self.evaporation.as_mut()) {
                ev.temperature = temp;
            }
        }
        for (i, law) in l.companions.iter().enumerate() {
            let (Some(law), Some(c)) = (law, self.companions[i].as_mut()) else {
                continue;
            };
            match *law {
                CompanionLaw::FirstOrder { k20, theta } if known(temp) => {
                    c.rate = arrhenius(k20, theta, temp).max(0.0);
                }
                CompanionLaw::Bacteria if known(temp) => {
                    let sea = if known(water.salinity) {
                        100.0 * water.salinity / 35.0
                    } else {
                        0.0
                    };
                    let (light, ke, h) = match l.sun {
                        Some(s) if known(water.ssc) && known(water.depth) && water.depth > 0.0 => (
                            clear_sky_shortwave(s.lat, s.lon, t)
                                * s.clear.clamp(0.0, 1.0)
                                * LY_PER_H_PER_W_M2,
                            s.ke0 + s.ke_per_ssc * water.ssc.max(0.0),
                            water.depth,
                        ),
                        _ => (0.0, 0.0, 1.0),
                    };
                    c.rate = bacteria_die_off(temp, sea, light, ke, h);
                }
                _ => {}
            }
        }
        if let (Some(theta), Some(_)) = (l.reaeration, self.reaeration) {
            if known(water.speed) && known(water.depth) && water.depth > 0.01 {
                let t20 = if known(temp) { temp } else { 20.0 };
                let ka = arrhenius(reaeration(water.speed, water.depth), theta, t20);
                if ka > 0.0 {
                    self.reaeration = Some(ka);
                }
            }
        }
        if let Some(tr) = l.transformation {
            if known(temp) || known(water.dissolved_oxygen) {
                self.transformation_rate = tr.rate_at(temp, water.dissolved_oxygen);
            }
        }
    }

    /// Its companions and oxygen deficit, per kg of carrier, taken on over
    /// `dt` s at its rates now (each held over the step): a companion lost at
    /// `k_i` keeps `e^(-(k_i - k_c) dt)` of its share of a carrier lost at
    /// `k_c`; the deficit is restored at `k_a` and grows by each oxygen-taking part's
    /// Streeter-Phelps sag over the step (`sag`; Chapra 1997, ref:chapra1997).
    /// With rates that never change this is `share`'s closed form exactly.
    pub fn carry(&mut self, dt: f64) {
        if dt <= 0.0 {
            return;
        }
        let kc = self.rate();
        let mut s = self.along.unwrap_or_else(|| self.released_shares());
        if let Some(ka) = self.reaeration {
            let grow = (kc * dt).exp();
            let mut d = s[COMPANIONS] * (-(ka - kc) * dt).exp();
            if self.oxygen > 0.0 && kc > 0.0 {
                d += self.oxygen * sag(kc, ka, dt) * grow;
            }
            for (i, c) in self.companions.iter().enumerate() {
                if let Some(c) = c {
                    if c.oxygen > 0.0 && c.rate > 0.0 && s[i] > 0.0 {
                        d += c.oxygen * s[i] * sag(c.rate, ka, dt) * grow;
                    }
                }
            }
            s[COMPANIONS] = d;
        }
        for (i, c) in self.companions.iter().enumerate() {
            if let Some(c) = c {
                s[i] *= (-(c.rate - kc) * dt).exp();
            }
        }
        if self.transformation_rate > 0.0 {
            let prev = s[COMPANIONS + 2].clamp(0.0, 1.0);
            s[COMPANIONS + 2] =
                (1.0 - (1.0 - prev) * (-self.transformation_rate * dt).exp()).clamp(0.0, 1.0);
        }
        self.along = Some(s);
    }

    /// How much of `part` a parcel holds per kg of its carrier, at `t`: as
    /// its rates have taken it along its path (`carry`), or, before its
    /// first step, as released.
    #[must_use]
    pub fn share(&self, part: Part, t: f64) -> f64 {
        let Some(s) = self.along else {
            return match part {
                Part::Carrier | Part::Dissolved => 1.0,
                Part::Companion(i) => self
                    .companions
                    .get(i)
                    .copied()
                    .flatten()
                    .map_or(0.0, |c| c.per_carrier),
                Part::Deficit | Part::Transformed => self.held_share(part, t),
                Part::Emulsion => 0.0,
            };
        };
        match part {
            Part::Carrier | Part::Dissolved => 1.0,
            Part::Companion(i) => {
                if self.companions.get(i).copied().flatten().is_some() {
                    s[i]
                } else {
                    0.0
                }
            }
            Part::Deficit => {
                if self.reaeration.is_some() {
                    s[COMPANIONS]
                } else {
                    0.0
                }
            }
            Part::Emulsion => {
                let y = s[COMPANIONS + 1].clamp(0.0, 0.99);
                y / (1.0 - y)
            }
            Part::Transformed => s[COMPANIONS + 2].clamp(0.0, 1.0),
        }
    }

    /// The closed form of `share` for rates held over a parcel's life since
    /// its release, by its age at `t` alone. Exact while the carrier is lost
    /// by its half-life alone (no evaporation), as for oxygen demand.
    #[must_use]
    pub fn held_share(&self, part: Part, t: f64) -> f64 {
        let a = self.age(t);
        let kc = self.rate();
        match part {
            Part::Carrier | Part::Dissolved => 1.0,
            Part::Emulsion => 0.0,
            Part::Transformed => {
                if self.transformation_rate > 0.0 {
                    (1.0 - (-self.transformation_rate * a).exp()).clamp(0.0, 1.0)
                } else {
                    0.0
                }
            }
            Part::Companion(i) => self
                .companions
                .get(i)
                .copied()
                .flatten()
                .map_or(0.0, |c| c.per_carrier * (-(c.rate - kc) * a).exp()),
            Part::Deficit => {
                let Some(ka) = self.reaeration else {
                    return 0.0;
                };
                // Each oxygen-taking part j, released at X_j0 per kg of carrier,
                // leaves y_j k_j X_j0 / (ka - k_j) (e^(-k_j a) - e^(-ka a)) of
                // deficit (Streeter-Phelps); over the carrier's e^(-kc a).
                let mut takers = vec![(self.oxygen, kc, 1.0)];
                takers.extend(
                    self.companions
                        .iter()
                        .flatten()
                        .map(|c| (c.oxygen, c.rate, c.per_carrier)),
                );
                takers
                    .into_iter()
                    .filter(|(y, k, x)| *y > 0.0 && *k > 0.0 && *x > 0.0)
                    .map(|(y, k, x)| y * x * sag(k, ka, a) * (kc * a).exp())
                    .sum()
            }
        }
    }
}

impl Weathering {
    /// Its rate of uptake, 1/s, in a place of kind `place` where the water is
    /// `depth` m deep: its areal rate over the depth (none in water shallower
    /// than a centimetre, which the model does not hold).
    #[must_use]
    pub fn uptake_rate(&self, place: usize, depth: f64) -> f64 {
        let k = self.areal.get(place).copied().map_or(0.0, f64::from);
        if k > 0.0 && depth > 0.01 {
            k / depth
        } else {
            0.0
        }
    }

    /// Whether a boom holds it in a current of `speed` m/s.
    #[must_use]
    pub fn held(&self, speed: f64) -> bool {
        self.boom > 0.0 && speed.abs() < f64::from(self.boom)
    }
}

/// The share of `mass` a first-order rate `rate`, 1/s, takes over `dt` s.
#[must_use]
pub fn taken(mass: f64, rate: f64, dt: f64) -> f64 {
    if rate > 0.0 {
        mass * (1.0 - (-rate * dt).exp())
    } else {
        0.0
    }
}

/// A skimmer's effective recovery, m³/s, from its rated throughput, m³/h,
/// and the share of it that is oil in practice (the US Coast Guard's 20%
/// for its effective daily recovery capacity, ref:cfr33part154).
#[must_use]
pub fn effective_recovery(rated_m3_h: f64, efficiency: f64) -> f64 {
    rated_m3_h.max(0.0) * efficiency.clamp(0.0, 1.0) / 3_600.0
}

/// The rate, 1/s, at which skimmers recovering `capacity` kg/s take a slick
/// of `afloat` kg over a window of `dt` s: what the capacity can take, spread
/// over the slick, and all of it where it can take more than there is.
#[must_use]
pub fn skim_rate(capacity: f64, afloat: f64, dt: f64) -> f64 {
    if capacity <= 0.0 || afloat <= 0.0 || dt <= 0.0 {
        return 0.0;
    }
    let share = (capacity * dt / afloat).min(0.999);
    -(1.0 - share).ln() / dt
}

/// Burial of what has settled, 1/s: the bed's accretion, m/s, over the depth
/// of its mixed surface layer, m (the settled matter is buried as the bed
/// grows past it).
#[must_use]
pub fn burial_rate(accretion: f64, mixed: f64) -> f64 {
    if accretion > 0.0 && mixed > 0.0 {
        accretion / mixed
    } else {
        0.0
    }
}

/// The oxygen deficit at age `a` s left by one unit of something lost at
/// rate `k` and restored at `ka`, both 1/s: k (e^(-k a) - e^(-ka a)) / (ka - k),
/// or k a e^(-k a) where the two rates are equal (Streeter-Phelps; Chapra
/// 1997, ref:chapra1997).
#[must_use]
pub fn sag(k: f64, ka: f64, a: f64) -> f64 {
    if (ka - k).abs() < 1e-12 * ka.abs().max(1e-30) {
        k * a * (-k * a).exp()
    } else {
        k * ((-k * a).exp() - (-ka * a).exp()) / (ka - k)
    }
}

/// A first-order rate at temperature `t_c`, °C, from its rate at 20 °C and
/// its temperature factor θ: k20 θ^(T - 20) (Chapra 1997, ref:chapra1997).
#[must_use]
pub fn arrhenius(k20: f64, theta: f64, t_c: f64) -> f64 {
    k20 * theta.powf(t_c - 20.0)
}

/// O'Connor and Dobbins's reaeration rate at 20 °C, 1/s, for a mean speed
/// `u` m/s and depth `h` m: 3.93 u^0.5 / h^1.5 per day (QUAL2K eq. 156,
/// ref:chapra2008qual2k). Its temperature factor θ is 1.022 to 1.024
/// (ref:bowie1985, p. 126; `arrhenius`).
#[must_use]
pub fn reaeration(u: f64, h: f64) -> f64 {
    if h <= 0.0 {
        return 0.0;
    }
    3.93 * u.abs().sqrt() / h.powf(1.5) / DAY
}

/// Oxygen at saturation, mg/L, in fresh water at `t_c` °C at sea level
/// (APHA's equation, QUAL2K eq. 153, ref:chapra2008qual2k). Salt water holds less.
#[must_use]
pub fn oxygen_saturation(t_c: f64) -> f64 {
    let ta = t_c + 273.15;
    let ln = -139.344_11 + 1.575_701e5 / ta - 6.642_308e7 / ta.powi(2);
    let ln = ln + 1.243_800e10 / ta.powi(3) - 8.621_949e11 / ta.powi(4);
    ln.exp()
}

/// Mancini's light term for faecal coliform, `k_l`, cm²/cal (ref:bowie1985,
/// Table 8-7).
pub const MANCINI_LIGHT: f64 = 0.042;

/// Bacteria die-off rate, 1/s (Mancini 1978, ref:mancini1978, as Bowie et al.
/// 1985 give it, eqs. 8-10 and 8-13, ref:bowie1985): (0.8 + 0.006 p)
/// 1.07^(T - 20) per day in the dark, `p` the percentage of seawater, plus
/// `k_l` times the light over the depth per hour, I0 (1 - e^(-ke H)) / (ke H),
/// I0 the day's mean light at the surface in cal/cm² an hour (langleys an
/// hour), ke its extinction, 1/m, H the depth, m.
#[must_use]
pub fn bacteria_die_off(t_c: f64, seawater_pct: f64, light_ly_per_h: f64, ke: f64, h: f64) -> f64 {
    let dark = (0.8 + 0.006 * seawater_pct.clamp(0.0, 100.0)) * 1.07_f64.powf(t_c - 20.0);
    let keh = ke * h;
    let mean = if light_ly_per_h > 0.0 && keh > 0.0 {
        light_ly_per_h * (1.0 - (-keh).exp()) / keh
    } else {
        light_ly_per_h.max(0.0)
    };
    (dark + 24.0 * MANCINI_LIGHT * mean) / DAY
}

/// Langleys an hour in one W/m² (1 ly = 41,840 J/m²).
pub const LY_PER_H_PER_W_M2: f64 = 3_600.0 / 41_840.0;

/// The solar constant, W/m² (FAO-56, ref:allen1998fao56).
const SOLAR_CONSTANT: f64 = 1_367.0;

/// Clear-sky shortwave radiation at the surface, W/m², at `lat`, `lon`
/// (degrees north and east) at sea level, at `t` s UTC: FAO-56's
/// extraterrestrial radiation for the sun's angle at that moment (eqs. 21-25
/// and 31-33, the equation of time included) times 0.75 (eq. 37 at sea
/// level), as the river's heat budget takes it (Allen et al. 1998,
/// ref:allen1998fao56). 0 at night.
#[must_use]
pub fn clear_sky_shortwave(lat: f64, lon: f64, t: f64) -> f64 {
    use std::f64::consts::PI;
    let day = day_of_year(t);
    let b = 2.0 * PI * (day - 81.0) / 364.0;
    let sc = 0.1645 * (2.0 * b).sin() - 0.1255 * b.cos() - 0.025 * b.sin();
    let hour = t.rem_euclid(DAY) / 3_600.0;
    let w = PI / 12.0 * (hour + lon / 15.0 + sc - 12.0);
    let dr = 1.0 + 0.033 * (2.0 * PI * day / 365.0).cos();
    let decl = 0.409 * (2.0 * PI * day / 365.0 - 1.39).sin();
    let phi = lat.to_radians();
    let cos_z = phi.sin() * decl.sin() + phi.cos() * decl.cos() * w.cos();
    0.75 * SOLAR_CONSTANT * dr * cos_z.max(0.0)
}

/// The day of the year, 1 to 366, of `t` s UTC (the proleptic Gregorian
/// calendar, from the days since 1970-01-01).
#[allow(clippy::cast_possible_truncation)]
fn day_of_year(t: f64) -> f64 {
    let days = (t / DAY).floor() as i64;
    // Howard Hinnant's days-from-civil, turned round (civil_from_days).
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let doy_mar = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy_mar + 2) / 153;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = yoe + era * 400 + i64::from(month <= 2);
    let leap = (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
    // Day of the year from the March-based day: March 1 is day 60 (61 in a leap year).
    let jan_feb = 59 + i64::from(leap);
    let doy = if doy_mar >= 306 {
        doy_mar - 306 + 1
    } else {
        doy_mar + jan_feb + 1
    };
    #[allow(clippy::cast_precision_loss)]
    let d = doy as f64;
    d
}

/// The rate at which a floating parcel in a channel meets its banks, 1/s:
/// one over the mean time for something spread evenly across a channel of
/// width `w` m to first reach either bank by lateral mixing of coefficient
/// `eps` m²/s, w² / (12 eps) (the first passage of a random walk between two
/// absorbing walls). `eps` is Fischer et al.'s transverse mixing in natural
/// channels, 0.6 d u* (ref:fischer1979, `transverse_mixing`).
#[must_use]
pub fn bank_meeting_rate(w: f64, eps: f64) -> f64 {
    if w <= 0.0 || eps <= 0.0 {
        return 0.0;
    }
    12.0 * eps / (w * w)
}

/// Transverse mixing in a natural channel, m²/s: 0.6 d u* (Fischer et al.
/// 1979, section 5.1, ref:fischer1979), `d` the depth, m, `u_star` the shear
/// velocity, m/s.
#[must_use]
pub fn transverse_mixing(d: f64, u_star: f64) -> f64 {
    0.6 * d.max(0.0) * u_star.abs()
}

/// Shear velocity from Manning's law, m/s: n |u| √g / d^(1/6) (Chow 1959,
/// ref:chow1959), the hydraulic radius taken as the depth (a wide channel).
#[must_use]
pub fn manning_shear_velocity(u: f64, d: f64, n: f64) -> f64 {
    if d <= 0.0 {
        return 0.0;
    }
    n * u.abs() * crate::G.sqrt() / d.powf(1.0 / 6.0)
}

/// A channel's Manning's n with its banks' own (#139): the bed's n over the
/// bed's width `w` and the banks' n over both banks, each as deep as the
/// water `d` (the rectangular channel the lateral mixing takes), composed by
/// Horton's and Einstein's rule, each part of the wetted perimeter carrying
/// its share of the flow at the section's mean velocity:
/// `n = ((w n_bed^1.5 + 2 d n_bank^1.5) / (w + 2 d))^(2/3)` (Chow 1959, p.
/// 136, ref:chow1959; as Arcement and Schneider 1989 summarize it, p. 2,
/// ref:arcement1989). The bank's n is its type's (substances/banks.toml); a
/// bank n that is not a number leaves the bed's.
#[must_use]
pub fn composite_manning(n_bed: f64, n_bank: f64, w: f64, d: f64) -> f64 {
    if !n_bank.is_finite() || w + 2.0 * d <= 0.0 {
        return n_bed;
    }
    let (w, d) = (w.max(0.0), d.max(0.0));
    ((w * n_bed.powf(1.5) + 2.0 * d * n_bank.powf(1.5)) / (w + 2.0 * d)).powf(2.0 / 3.0)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_channels_n_is_its_bed_and_banks_by_wetted_perimeter() {
        // The same n everywhere is that n.
        assert!(close(
            composite_manning(0.03, 0.03, 100.0, 5.0),
            0.03,
            1e-12
        ));
        // A wide channel is its bed's; a deep narrow slot its banks'.
        assert!(close(composite_manning(0.025, 0.1, 1e6, 1.0), 0.025, 1e-5));
        assert!(close(composite_manning(0.025, 0.1, 1e-6, 10.0), 0.1, 1e-5));
        // 100 m wide, 5 m deep: the banks are 10 of the 110 m of wetted perimeter.
        let n = composite_manning(0.025, 0.104, 100.0, 5.0);
        let want =
            ((100.0 * 0.025_f64.powf(1.5) + 10.0 * 0.104_f64.powf(1.5)) / 110.0).powf(2.0 / 3.0);
        assert!(close(n, want, 1e-12) && n > 0.025 && n < 0.104);
        // An untyped bank leaves the bed's.
        assert!(close(
            composite_manning(0.025, f64::NAN, 100.0, 5.0),
            0.025,
            1e-12
        ));
    }

    fn close(a: f64, b: f64, tol: f64) -> bool {
        (a - b).abs() <= tol
    }

    #[test]
    fn evaporation_follows_fingas_logarithmic_law() {
        // %Ev = (a + b T) ln t: with a = 2, b = 0.1, T = 10, after e^2 minutes, 6%.
        let ev = Evaporation {
            law: EvaporationLaw::Logarithmic,
            a: 2.0,
            b: 0.1,
            temperature: 10.0,
            most: 1.0,
        };
        assert!(close(ev.fraction(60.0 * 2f64.exp()), 0.06, 1e-12));
        assert!(close(ev.fraction(30.0), 0.0, 1e-12)); // none before a minute
        let sq = Evaporation {
            law: EvaporationLaw::SquareRoot,
            ..ev
        };
        assert!(close(sq.fraction(60.0 * 100.0), 0.30, 1e-12)); // 3% x √100
        let capped = Evaporation { most: 0.2, ..sq };
        assert!(close(capped.fraction(60.0 * 1e6), 0.2, 1e-12));
        // Turned round: the age at which a fraction has gone.
        for e in [ev, sq] {
            assert!(close(e.fraction(e.age_at(0.15)), 0.15, 1e-12));
        }
        assert!(capped.age_at(0.5).is_infinite());
    }

    #[test]
    fn evaporation_in_steps_adds_up_to_fingas() {
        // The mass sent to the air step by step is the law's fraction of the release.
        let w = Weathering {
            evaporation: Some(Evaporation {
                law: EvaporationLaw::Logarithmic,
                a: 3.0,
                b: 0.05,
                temperature: 15.0,
                most: 0.6,
            }),
            ..Weathering::default()
        }
        .released_at(0.0);
        let (mut m, mut air) = (1.0, 0.0);
        let mut t = 0.0;
        while t < 3.0 * DAY {
            let l = w.step(m, t, 60.0);
            m = l.kept;
            air += l.to_air;
            t += 60.0;
        }
        let want = w.evaporation.unwrap().fraction(3.0 * DAY);
        assert!(close(air, want, 1e-9), "{air} {want}");
        assert!(close(m + air, 1.0, 1e-12));
    }

    #[test]
    fn breakdown_by_half_life_is_unchanged() {
        let w = Weathering::decaying(Some(3_600.0)).released_at(0.0);
        let l = w.step(2.0, 0.0, 3_600.0);
        assert!(close(l.kept, 1.0, 1e-12) && close(l.decayed, 1.0, 1e-12));
        assert!(close(l.to_air, 0.0, 0.0));
        assert_eq!(Weathering::decaying(Some(f64::NAN)), Weathering::default());
    }

    #[test]
    fn age_is_kept_from_the_first_release() {
        let w = Weathering::default().released_at(100.0);
        assert_eq!(w.released_at(500.0).origin, Some(100.0)); // handed on: still its first release
        assert!(close(w.age(400.0), 300.0, 1e-12));
    }

    #[test]
    fn the_sag_is_streeter_phelps() {
        // Chapra-style check: the deficit's peak is at t_c = ln(ka/kd)/(ka - kd).
        let (kd, ka) = (0.3 / DAY, 0.9 / DAY);
        let tc = (ka / kd).ln() / (ka - kd);
        let d = |a: f64| sag(kd, ka, a);
        assert!(d(tc) > d(tc * 0.9) && d(tc) > d(tc * 1.1));
        // Equal rates: the limit k a e^(-k a).
        assert!(close(sag(kd, kd, DAY), kd * DAY * (-kd * DAY).exp(), 1e-12));
        // A carrier of oxygen demand: deficit share times carrier = the sag of the release.
        let w = Weathering {
            half_life: Some(std::f64::consts::LN_2 / kd),
            oxygen: 1.0,
            reaeration: Some(ka),
            ..Weathering::default()
        }
        .released_at(0.0);
        let left = (-kd * 2.0 * DAY).exp();
        assert!(close(
            w.share(Part::Deficit, 2.0 * DAY) * left,
            d(2.0 * DAY),
            1e-9
        ));
    }

    #[test]
    fn a_companion_follows_its_own_rate() {
        let (kc, kn) = (0.2 / DAY, 0.5 / DAY);
        let w = Weathering {
            half_life: Some(std::f64::consts::LN_2 / kc),
            companions: [
                Some(Companion {
                    per_carrier: 0.1,
                    rate: kn,
                    oxygen: 4.57,
                }),
                None,
            ],
            ..Weathering::default()
        }
        .released_at(0.0);
        let t = 3.0 * DAY;
        let carrier = (-kc * t).exp();
        assert!(close(
            w.held_share(Part::Companion(0), t) * carrier,
            0.1 * (-kn * t).exp(),
            1e-12
        ));
        assert!(close(w.held_share(Part::Companion(1), t), 0.0, 0.0));
    }

    /// A sewage-like parcel: oxygen demand with an ammonia companion, and reaeration.
    fn sewage() -> Weathering {
        let (kc, kn, ka) = (0.3 / DAY, 0.75 / DAY, 0.9 / DAY);
        Weathering {
            half_life: Some(std::f64::consts::LN_2 / kc),
            oxygen: 1.0,
            reaeration: Some(ka),
            companions: [
                Some(Companion {
                    per_carrier: 0.13,
                    rate: kn,
                    oxygen: 4.57,
                }),
                None,
            ],
            ..Weathering::default()
        }
        .released_at(0.0)
    }

    #[test]
    fn carried_step_by_step_with_held_rates_is_the_closed_form() {
        // Taken on a minute at a time, the companion and the deficit per kg of
        // carrier are Streeter-Phelps's closed form, whatever the steps.
        let mut w = sewage();
        let held = w;
        let (mut m, mut t) = (1.0, 0.0);
        for dt in [60.0, 600.0, 3_600.0].iter().cycle().take(300) {
            m = w.advance(m, t, *dt, &Water::UNKNOWN).kept;
            t += dt;
        }
        for part in [Part::Companion(0), Part::Deficit] {
            let (a, b) = (w.share(part, t), held.held_share(part, t));
            assert!(close(a, b, 1e-9 * b.abs().max(1e-6)), "{part:?} {a} {b}");
        }
        assert!(close(m, (-0.3 * t / DAY).exp(), 1e-9));
        // Before its first step a parcel holds what it was released with.
        assert!(close(held.share(Part::Companion(0), 5.0), 0.13, 0.0));
    }

    #[test]
    fn rates_follow_the_water_along_the_path() {
        let mut w = sewage();
        w.laws = Laws {
            carrier: Some((0.3 / DAY, 1.047)),
            companions: [
                Some(CompanionLaw::FirstOrder {
                    k20: 0.75 / DAY,
                    theta: 1.085,
                }),
                None,
            ],
            reaeration: Some(1.024),
            ..Laws::default()
        };
        let warm = Water {
            temperature: 25.0,
            speed: 0.5,
            depth: 2.0,
            ..Water::UNKNOWN
        };
        w.retune(&warm, 0.0);
        assert!(close(w.rate() * DAY, 0.3 * 1.047f64.powi(5), 1e-12));
        let kn = w.companions[0].unwrap().rate * DAY;
        assert!(close(kn, 0.75 * 1.085f64.powi(5), 1e-12));
        let ka = w.reaeration.unwrap();
        assert!(close(ka, reaeration(0.5, 2.0) * 1.024f64.powi(5), 1e-15));
        // Water not known: the rates are held.
        let before = w;
        w.retune(&Water::UNKNOWN, 0.0);
        assert_eq!(w, before);
        // Cooler water downstream: slower breakdown, so more of it left.
        let mut cold = sewage();
        cold.laws = w.laws;
        let (mut mw, mut mc) = (1.0, 1.0);
        let mut t = 0.0;
        for i in 0..2_000 {
            let water = Water {
                temperature: if i < 1_000 { 25.0 } else { 10.0 },
                ..warm
            };
            mw = w.advance(mw, t, 60.0, &warm).kept;
            mc = cold.advance(mc, t, 60.0, &water).kept;
            t += 60.0;
        }
        assert!(mc > mw);
        // At 20 C throughout, the rates are the release's.
        let mut same = sewage();
        same.laws = w.laws;
        let twenty = Water {
            temperature: 20.0,
            speed: f64::NAN,
            ..warm
        };
        let held = sewage();
        let mut m = 1.0;
        for i in 0..500 {
            m = same.advance(m, f64::from(i) * 60.0, 60.0, &twenty).kept;
        }
        let t = 500.0 * 60.0;
        assert!(close(
            same.share(Part::Deficit, t),
            held.held_share(Part::Deficit, t),
            1e-12
        ));
        assert!(close(m, (-0.3 * t / DAY).exp(), 1e-9));
    }

    #[test]
    fn bacteria_die_faster_in_the_sun_along_the_path() {
        let bact = |sun: Option<Sun>| {
            let mut w = Weathering {
                companions: [
                    Some(Companion {
                        per_carrier: 1.0,
                        rate: 0.8 / DAY,
                        oxygen: 0.0,
                    }),
                    None,
                ],
                laws: Laws {
                    companions: [Some(CompanionLaw::Bacteria), None],
                    sun,
                    ..Laws::default()
                },
                ..Weathering::default()
            };
            let water = Water {
                temperature: 20.0,
                salinity: 0.0,
                depth: 2.0,
                ssc: 20.0,
                ..Water::UNKNOWN
            };
            // 2026-06-21 at 20:00 UTC: about noon at 122 W.
            w.retune(&water, 1_782_072_000.0);
            w.companions[0].unwrap().rate * DAY
        };
        let sun = Sun {
            lat: 38.0,
            lon: -122.0,
            clear: 1.0,
            ke0: 0.77,
            ke_per_ssc: 0.06,
        };
        assert!(close(bact(None), 0.8, 1e-12));
        let lit = bact(Some(sun));
        let i0 = clear_sky_shortwave(38.0, -122.0, 1_782_072_000.0) * LY_PER_H_PER_W_M2;
        let keh: f64 = (0.77 + 0.06 * 20.0) * 2.0;
        assert!(close(
            lit - 0.8,
            24.0 * MANCINI_LIGHT * i0 * (1.0 - (-keh).exp()) / keh,
            1e-9
        ));
        assert!(lit > 0.8);
    }

    #[test]
    fn an_oil_takes_up_water_by_mackays_law_after_its_onset() {
        // The closed form: Y_max - Y_max e^(-C2 (W+1)^2 t / Y_max) from none.
        let y = emulsify(0.0, 0.73, 5.0, 3_600.0);
        let want = 0.73 * (1.0 - (-EMULSION_RATE * 36.0 * 3_600.0 / 0.73).exp());
        assert!(close(y, want, 1e-12));
        // In steps it is the same.
        let mut z = 0.0;
        for _ in 0..60 {
            z = emulsify(z, 0.73, 5.0, 60.0);
        }
        assert!(close(z, y, 1e-12));
        // Calm water takes it up 36 times slower at first; never past Y_max.
        assert!(emulsify(0.0, 0.73, 0.0, 3_600.0) < y);
        assert!(emulsify(0.0, 0.73, 20.0, 1e7) <= 0.73);
        // A parcel starts once its onset has evaporated, and shows its water as m3 per m3 of oil.
        let ev = Evaporation {
            law: EvaporationLaw::Logarithmic,
            a: 2.86,
            b: 0.045,
            temperature: 15.0,
            most: 1.0,
        };
        let mut w = Weathering {
            evaporation: Some(ev),
            emulsion: Some(Emulsion {
                onset: 0.305,
                y_max: 0.73,
            }),
            ..Weathering::default()
        }
        .released_at(0.0);
        let onset = ev.age_at(0.305);
        let windy = Water {
            wind: 8.0,
            ..Water::UNKNOWN
        };
        let mut t = 0.0;
        while t + 600.0 <= onset {
            w.advance(1.0, t, 600.0, &windy);
            t += 600.0;
        }
        assert!(close(w.share(Part::Emulsion, t), 0.0, 0.0));
        let end = onset + 2.0 * 3_600.0;
        while t < end {
            let dt = (end - t).min(600.0);
            w.advance(1.0, t, dt, &windy);
            t += dt;
        }
        let y = emulsify(0.0, 0.73, 8.0, 2.0 * 3_600.0);
        assert!(close(w.share(Part::Emulsion, t), y / (1.0 - y), 1e-9));
    }

    #[test]
    fn clear_sky_sunlight_by_fao56() {
        assert!(close(day_of_year(0.0), 1.0, 0.0)); // 1970-01-01
        assert!(close(day_of_year(1_767_225_600.0), 1.0, 0.0)); // 2026-01-01
        assert!(close(day_of_year(1_772_323_200.0), 60.0, 0.0)); // 2026-03-01
        assert!(close(day_of_year(1_735_603_200.0), 366.0, 0.0)); // 2024-12-31
        assert!(close(day_of_year(1_709_251_200.0), 61.0, 0.0)); // 2024-03-01
                                                                 // Midnight at the equinox on the Greenwich meridian: dark; noon: near 0.75 Gsc.
        let eq = 1_773_964_800.0; // 2026-03-20 00:00 UTC
        assert!(close(clear_sky_shortwave(0.0, 0.0, eq), 0.0, 0.0));
        let noon = clear_sky_shortwave(0.0, 0.0, eq + 12.0 * 3_600.0);
        assert!(
            noon > 0.97 * 0.75 * SOLAR_CONSTANT && noon < 1.04 * 0.75 * SOLAR_CONSTANT,
            "{noon}"
        );
        // The daily mean at 38 N in June is FAO-56's Rso: about 340 W/m2 (29 MJ/m2/d).
        let start = 1_782_000_000.0 - 1_782_000_000.0 % DAY;
        let mean = (0..1_440)
            .map(|m| clear_sky_shortwave(38.0, 0.0, start + f64::from(m) * 60.0))
            .sum::<f64>()
            / 1_440.0;
        assert!(mean > 300.0 && mean < 380.0, "{mean}");
    }

    #[test]
    fn rates_with_temperature() {
        assert!(close(arrhenius(0.3, 1.047, 20.0), 0.3, 1e-15));
        assert!(close(arrhenius(1.0, 1.024, 30.0), 1.024f64.powi(10), 1e-12));
        // O'Connor-Dobbins: 0.5 m/s over 2 m: 3.93 x 0.7071 / 2.828 = 0.982 per day.
        assert!(close(reaeration(0.5, 2.0) * DAY, 0.9826, 1e-3));
    }

    #[test]
    fn oxygen_saturation_textbook_values() {
        // Fresh water at 20 °C holds 9.09 mg/L at saturation; at 0 °C, 14.6.
        assert!(close(oxygen_saturation(20.0), 9.09, 0.01));
        assert!(close(oxygen_saturation(0.0), 14.62, 0.02));
    }

    #[test]
    fn bacteria_die_faster_in_salt_warmth_and_light() {
        let base = bacteria_die_off(20.0, 0.0, 0.0, 1.0, 2.0) * DAY;
        assert!(close(base, 0.8, 1e-12));
        assert!(close(
            bacteria_die_off(20.0, 100.0, 0.0, 1.0, 2.0) * DAY,
            1.4,
            1e-12
        ));
        let warm = bacteria_die_off(25.0, 0.0, 0.0, 1.0, 2.0);
        assert!(warm > bacteria_die_off(20.0, 0.0, 0.0, 1.0, 2.0));
        // Light averaged over the depth, 24 k_l I0 (1 - e^-keH)/(keH) a day.
        let lit = bacteria_die_off(20.0, 0.0, 10.0, 1.0, 2.0) * DAY;
        let want = 24.0 * 0.042 * 10.0 * (1.0 - (-2f64).exp()) / 2.0;
        assert!(close(lit - 0.8, want, 1e-12));
    }

    #[test]
    fn banks_are_met_by_lateral_mixing() {
        // A random walk between absorbing walls: mean first passage w²/(12 eps).
        let (w, eps) = (100.0, 0.05);
        assert!(close(
            1.0 / bank_meeting_rate(w, eps),
            w * w / (12.0 * eps),
            1e-9
        ));
        assert!(close(transverse_mixing(5.0, 0.04), 0.12, 1e-12));
        let us = manning_shear_velocity(1.0, 1.0, 0.03);
        assert!(close(us, 0.03 * crate::G.sqrt(), 1e-12));
    }

    #[test]
    fn uptake_is_the_areal_rate_over_the_depth() {
        let mut w = Weathering::default();
        w.areal[1] = 1e-6; // m/s
        assert!(close(w.uptake_rate(1, 2.0), 5e-7, 1e-12));
        assert!(close(w.uptake_rate(0, 2.0), 0.0, 0.0));
        assert!(close(w.uptake_rate(1, 0.001), 0.0, 0.0));
        assert!(close(w.uptake_rate(9, 2.0), 0.0, 0.0));
        assert!(close(
            taken(10.0, 1e-3, 1_000.0),
            10.0 * (1.0 - (-1f64).exp()),
            1e-12
        ));
    }

    #[test]
    fn a_boom_holds_below_its_speed() {
        let w = Weathering {
            boom: 0.35,
            ..Weathering::default()
        };
        assert!(w.held(0.2) && w.held(-0.3) && !w.held(0.4));
        assert!(!Weathering::default().held(0.0));
    }

    #[test]
    fn skimmers_take_their_capacity() {
        // 1 kg/s over 600 s from 6,000 kg: a tenth of it.
        let r = skim_rate(1.0, 6_000.0, 600.0);
        assert!(close(taken(6_000.0, r, 600.0), 600.0, 1e-9));
        // More capacity than slick: nearly all of it.
        assert!(taken(10.0, skim_rate(1.0, 10.0, 600.0), 600.0) > 9.98);
        // 20% of a 100 m³/h skimmer: 20 m³ an hour.
        assert!(close(effective_recovery(100.0, 0.2) * 3_600.0, 20.0, 1e-12));
        assert!(close(burial_rate(0.01, 0.1), 0.1, 1e-15));
    }

    #[test]
    fn first_passage_matches_a_simulated_walk() {
        // The rate's w²/(12 eps) is the mean time a walker started evenly
        // across the channel takes to reach either bank.
        let mut rng = crate::rng::Rng::new(7);
        let (w, eps, dt): (f64, f64, f64) = (10.0, 0.5, 0.005);
        let s = (2.0 * eps * dt).sqrt();
        let n = 4_000;
        let mut total = 0.0;
        for _ in 0..n {
            let mut y = rng.uniform() * w;
            let mut t = 0.0;
            while y > 0.0 && y < w {
                y += s * rng.normal();
                t += dt;
            }
            total += t;
        }
        let mean = total / f64::from(n);
        let want = w * w / (12.0 * eps);
        assert!((mean / want - 1.0).abs() < 0.08, "{mean} {want}");
    }

    #[test]
    fn ice_encapsulation_halts_fingas_evaporation_and_resumes_fresh_volatility_on_melt() {
        let ev = Evaporation {
            law: EvaporationLaw::Logarithmic,
            a: 2.86,
            b: 0.045,
            temperature: 2.0,
            most: 1.0,
        };
        let mut w = Weathering {
            evaporation: Some(ev),
            encapsulated: false,
            ..Weathering::default()
        }
        .released_at(0.0);

        // 1 hour open water before frazil encapsulation
        let loss_1h = w.advance(100.0, 0.0, 3_600.0, &Water::UNKNOWN);
        assert!(loss_1h.to_air > 8.0 && loss_1h.kept < 92.0);

        // Encapsulated inside winter ice lid for 90 days: ZERO evaporation!
        w.encapsulated = true;
        let mut m = loss_1h.kept;
        let mut t = 3_600.0;
        for _ in 0..90 {
            let l = w.advance(m, t, DAY, &Water::UNKNOWN);
            assert!(l.to_air.abs() < 1e-15 && l.decayed.abs() < 1e-15);
            m = l.kept;
            t += DAY;
        }
        assert!((m - loss_1h.kept).abs() < 1e-12);
        // Effective weathering age held at 1 hour across all 90 frozen days!
        assert!((w.age(t) - 3_600.0).abs() < 1e-9);

        // Spring breakup melt-out: resumes Fingas evaporation smoothly from age = 1 hour!
        w.encapsulated = false;
        let after_melt = w.advance(m, t, 3_600.0, &Water::UNKNOWN);
        let expected_2h_kept = 100.0 * (1.0 - ev.fraction(7_200.0));
        assert!((after_melt.kept - expected_2h_kept).abs() < 1e-9);
    }

    #[test]
    fn mercury_stays_inert_in_oxic_mainstem_and_methylates_in_warm_anoxic_floodplain() {
        let tr = TransformationLaw {
            do_threshold_mg_l: 2.0,
            k20_anoxic_per_s: 0.015 / DAY,
            k20_oxic_per_s: 0.0001 / DAY,
            theta: 1.07,
        };
        let mut oxic_parcel = Weathering {
            laws: Laws {
                transformation: Some(tr),
                ..Laws::default()
            },
            ..Weathering::default()
        }
        .released_at(0.0);
        let mut anoxic_parcel = oxic_parcel;

        let oxic_mainstem = Water {
            temperature: 26.0,
            dissolved_oxygen: 7.4,
            ..Water::UNKNOWN
        };
        let anoxic_floodplain = Water {
            temperature: 28.0,
            dissolved_oxygen: 0.3,
            ..Water::UNKNOWN
        };

        let mut m_ox = 10.0;
        let mut m_an = 10.0;
        let mut t = 0.0;
        for _ in 0..14 {
            m_ox = oxic_parcel.advance(m_ox, t, DAY, &oxic_mainstem).kept;
            m_an = anoxic_parcel.advance(m_an, t, DAY, &anoxic_floodplain).kept;
            t += DAY;
        }
        // Total elemental + methylated Hg carrier mass (10 kg) is strictly conserved in both!
        assert!((m_ox - 10.0).abs() < 1e-12);
        assert!((m_an - 10.0).abs() < 1e-12);

        let mehg_oxic = oxic_parcel.share(Part::Transformed, t);
        let mehg_anoxic = anoxic_parcel.share(Part::Transformed, t);
        assert!(mehg_oxic < 0.005); // < 0.5% in oxygenated mainstem
        assert!(mehg_anoxic > 0.25); // > 25% methylated after 14 days in warm anoxic floodplain!
    }
}
