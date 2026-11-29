//! Gates, weirs, barriers and culverts: a structure between two waters,
//! made of devices that each pass flow by its own law, as DWR's DSM2 HYDRO
//! models them (v8.5.1, `hydrolib/gate_calc.f90`, `calcWeirFlow` and
//! `calcPipeFlow`; ref:dsm2).
//!
//! A device passes flow `q = C n f sqrt(2 g) A sqrt(h)` from the higher
//! water to the lower:
//! - `C` is its flow coefficient for that direction, `n` how many identical
//!   devices it stands for, and `f` its operating fraction for that
//!   direction (0 shut, 1 fully open);
//! - `A` is the flow area: for a **weir**, its width times the depth over its
//!   crest on the high side, up to its height (an opening under a gate); for
//!   a **pipe**, the wetted part of a circle of its radius over its invert;
//! - `h` is the head: the difference of the two levels when the low side is
//!   above the crest or invert (drowned), else the high side's depth over it
//!   (free fall).
//!
//! Each device's flow is an unknown of its own, held by the law written as
//! `q |q| = (C n f sqrt(2 g) A)² h`, signed by direction: the form DSM2
//! solves, which stays well behaved at no head, where `sqrt(h)` has no slope.
//!
//! A structure's devices' settings may change from step to step (an operator
//! opening a gate, a barrier built): an element's parameters give them, eight
//! numbers per device after one saying whether the structure stands at all.
//! A structure taken out joins its two nodes at one level.

use super::{Context, Element, Linear, OPENING_Q_FLOOR};
use crate::G;
use std::f64::consts::PI;

/// The shape a device passes water through.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Shape {
    /// An opening with a level crest: a weir, a gate's sill, a barrier's top.
    Weir,
    /// A circular culvert.
    Pipe,
}

/// One device of a structure, oriented from its `from` side to its `to` side.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Device {
    pub shape: Shape,
    /// A weir's crest width, or a pipe's radius, m.
    pub width: f64,
    /// A weir's crest level, or a pipe's invert, m.
    pub base: f64,
    /// A weir's opening height above its crest, m: the flow area grows with
    /// depth up to it and no further. (Unused for a pipe.)
    pub height: f64,
    /// How many identical devices it stands for.
    pub count: f64,
    /// Flow coefficients for flow from -> to, and to -> from.
    pub coef: [f64; 2],
    /// Operating fractions, 0 shut to 1 open, for flow from -> to and to -> from.
    pub op: [f64; 2],
}

/// How many parameters each device takes when its settings are given.
pub const DEVICE_SETTINGS: usize = 8;

/// A device's law at two levels: `q |q|` that it allows from -> to (negative
/// for flow to -> from), and its slopes with respect to the two levels.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Law {
    pub qq: f64,
    pub d_from: f64,
    pub d_to: f64,
    /// False when no water can pass (shut, dry, or no area).
    pub open: bool,
}

impl Device {
    /// This device with its settings taken from `p` (eight numbers: width,
    /// base, height, count, coef from -> to, coef to -> from, op from -> to,
    /// op to -> from), where given. Its shape stays.
    #[must_use]
    pub fn with_settings(&self, p: &[f64]) -> Self {
        if p.len() < DEVICE_SETTINGS {
            return *self;
        }
        Self {
            shape: self.shape,
            width: p[0],
            base: p[1],
            height: p[2],
            count: p[3],
            coef: [p[4], p[5]],
            op: [p[6], p[7]],
        }
    }

    /// Its settings as parameters, the order `with_settings` reads.
    #[must_use]
    pub fn settings(&self) -> [f64; DEVICE_SETTINGS] {
        [
            self.width,
            self.base,
            self.height,
            self.count,
            self.coef[0],
            self.coef[1],
            self.op[0],
            self.op[1],
        ]
    }

    /// The flow area and its slope with depth `y` over the crest or invert.
    fn area(&self, y: f64) -> (f64, f64) {
        if y <= 0.0 {
            return (0.0, 0.0);
        }
        match self.shape {
            Shape::Weir if y < self.height => (self.width * y, self.width),
            Shape::Weir => (self.width * self.height, 0.0),
            Shape::Pipe => {
                let r = self.width;
                if y < 2.0 * r {
                    // The circular segment below the water: angle from the
                    // centre to the waterline's ends.
                    let angle = (1.0 - y / r).acos();
                    let a = r * r * angle - r * (r - y) * angle.sin();
                    (a, 2.0 * r * angle.sin())
                } else {
                    (PI * r * r, 0.0)
                }
            }
        }
    }

    /// The law at levels `z_from` and `z_to` (DSM2's `calcWeirFlow` and
    /// `calcPipeFlow`, in their squared form).
    #[must_use]
    pub fn law(&self, z_from: f64, z_to: f64) -> Law {
        let forward = z_from >= z_to;
        let (high, low, dir, sign) = if forward {
            (z_from, z_to, 0, 1.0)
        } else {
            (z_to, z_from, 1, -1.0)
        };
        let shut = Law {
            qq: 0.0,
            d_from: 0.0,
            d_to: 0.0,
            open: false,
        };
        let y = high - self.base;
        let (area, d_area) = self.area(y);
        let c = self.coef[dir] * self.count * self.op[dir] * (2.0 * G).sqrt();
        let k = c * area;
        if k <= 0.0 {
            return shut;
        }
        // Drowned when the low side stands above the crest: the head is
        // the levels' difference. Else free fall over the crest.
        let drowned = low > self.base;
        let head = if drowned { high - low } else { y };
        let d_high = sign * (2.0 * k * c * d_area * head + k * k);
        let d_low = if drowned { -sign * k * k } else { 0.0 };
        let (d_from, d_to) = if forward {
            (d_high, d_low)
        } else {
            (d_low, d_high)
        };
        Law {
            qq: sign * k * k * head,
            d_from,
            d_to,
            open: true,
        }
    }

    /// The flow it passes from -> to at the two levels, m³/s.
    #[must_use]
    pub fn flow(&self, z_from: f64, z_to: f64) -> f64 {
        let l = self.law(z_from, z_to);
        l.qq.signum() * l.qq.abs().sqrt()
    }
}

/// A structure's devices, and where its settings are found among its
/// element's parameters: the first says whether it stands (0: taken out),
/// then `DEVICE_SETTINGS` for each device in turn. Without `settings`, or
/// with too few parameters, the devices stand as given.
#[derive(Debug, Clone, PartialEq)]
pub struct Structure {
    pub devices: Vec<Device>,
    pub settings: Option<usize>,
}

impl Structure {
    /// Whether it stands this step.
    #[must_use]
    pub fn installed(&self, params: &[f64]) -> bool {
        self.settings
            .and_then(|p| params.get(p))
            .is_none_or(|&v| v != 0.0)
    }

    /// Device `d` with this step's settings.
    #[must_use]
    pub fn device(&self, d: usize, params: &[f64]) -> Device {
        let dev = self.devices[d];
        match self.settings {
            Some(p) => {
                let at = p + 1 + d * DEVICE_SETTINGS;
                params
                    .get(at..at + DEVICE_SETTINGS)
                    .map_or(dev, |s| dev.with_settings(s))
            }
            None => dev,
        }
    }

    /// Each device's equation at the iterate, its device flows `q`
    /// (from -> to) and the two levels: (residual, slope with respect to
    /// its own flow, to `z_from`, to `z_to`).
    ///
    /// The slope with respect to its own flow is taken at the larger of its
    /// flow and the flow its law gives: at a device's flow it is the exact
    /// slope, and a device opened from no flow (a gate reopened, a barrier
    /// out) then moves toward its law's flow in a step of that size, rather
    /// than in one as large as the law's flow over the slope's floor. The
    /// residual is unchanged, so the converged flow is the law's.
    pub(crate) fn device_equations(
        &self,
        q: &[f64],
        z_from: f64,
        z_to: f64,
        params: &[f64],
    ) -> Vec<[f64; 4]> {
        (0..self.devices.len())
            .map(|d| {
                let law = self.device(d, params).law(z_from, z_to);
                if law.open {
                    [
                        q[d] * q[d].abs() - law.qq,
                        2.0 * q[d].abs().max(law.qq.abs().sqrt()).max(OPENING_Q_FLOOR),
                        -law.d_from,
                        -law.d_to,
                    ]
                } else {
                    [q[d], 1.0, 0.0, 0.0]
                }
            })
            .collect()
    }
}

/// A structure joining two nodes, such as a gate across a channel's end.
/// Its unknowns are its flow from `from` to `to`, then each device's flow.
/// Standing, its flow is its devices' flows summed; taken out, it carries
/// whatever flow keeps its two nodes at one level.
#[derive(Debug, Clone, PartialEq)]
pub struct Gate {
    pub from: usize,
    pub to: usize,
    pub structure: Structure,
}

impl Element for Gate {
    fn nodes(&self) -> Vec<usize> {
        vec![self.from, self.to]
    }

    fn size(&self) -> usize {
        1 + self.structure.devices.len()
    }

    fn node_flows(&self) -> Vec<(usize, usize, f64)> {
        vec![(self.from, 0, 1.0), (self.to, 0, -1.0)]
    }

    fn at_rest(&self, _level: f64) -> Vec<f64> {
        vec![0.0; self.size()]
    }

    fn linearize(
        &self,
        own: &[f64],
        _old: &[f64],
        z: &dyn Fn(usize) -> f64,
        ctx: &Context,
        out: &mut Linear,
    ) {
        let n = self.structure.devices.len();
        let (zf, zt) = (z(self.from), z(self.to));
        if !self.structure.installed(ctx.params) {
            out.residual.push(zf - zt);
            out.d_node.push((0, self.from, 1.0));
            out.d_node.push((0, self.to, -1.0));
            for d in 0..n {
                out.residual.push(own[1 + d]);
                out.d_own.push((1 + d, 1 + d, 1.0));
            }
            return;
        }
        out.residual.push(own[0] - own[1..=n].iter().sum::<f64>());
        out.d_own.push((0, 0, 1.0));
        for d in 0..n {
            out.d_own.push((0, 1 + d, -1.0));
        }
        let eqs = self
            .structure
            .device_equations(&own[1..=n], zf, zt, ctx.params);
        for (d, [r, dq, dfrom, dto]) in eqs.into_iter().enumerate() {
            let e = 1 + d;
            out.residual.push(r);
            out.d_own.push((e, e, dq));
            if dfrom != 0.0 {
                out.d_node.push((e, self.from, dfrom));
            }
            if dto != 0.0 {
                out.d_node.push((e, self.to, dto));
            }
        }
    }

    fn volume(&self, _own: &[f64]) -> f64 {
        0.0
    }
}
