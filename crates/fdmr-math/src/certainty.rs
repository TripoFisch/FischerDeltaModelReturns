//! Lead-time display weight (legacy name "certainty", specification 8.2).
//!
//! Inside a reach's solid forecast, certainty is 1. Past it, certainty falls
//! steadily to a floor at the end of the forecast.
//! These hand-set weights are not calibrated probabilities or error bounds.
//! A value of one does not certify accurate flow or a measured historical path.

/// One reach's certainty settings. Times are seconds after "now"; the past is
/// reconstructed from model/input fields and assigned display weight 1.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ReachCertainty {
    /// End of the solid forecast, s after now.
    pub solid_until: f64,
    /// End of the forecast, s after now.
    pub forecast_end: f64,
    /// Certainty at the end of the forecast.
    pub floor: f64,
}

impl ReachCertainty {
    /// Certainty at `t` seconds after now (negative for the past).
    #[must_use]
    pub fn at(&self, t: f64) -> f64 {
        if t <= self.solid_until {
            return 1.0;
        }
        let span = self.forecast_end - self.solid_until;
        if span <= 0.0 || t >= self.forecast_end {
            return self.floor;
        }
        1.0 - (1.0 - self.floor) * (t - self.solid_until) / span
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const DAY: f64 = 86_400.0;

    fn river() -> ReachCertainty {
        ReachCertainty {
            solid_until: 5.0 * DAY,
            forecast_end: 14.0 * DAY,
            floor: 0.2,
        }
    }

    #[test]
    fn solid_then_linear_to_floor() {
        let r = river();
        assert!((r.at(-3.0 * DAY) - 1.0).abs() < f64::EPSILON);
        assert!((r.at(5.0 * DAY) - 1.0).abs() < f64::EPSILON);
        assert!((r.at(9.5 * DAY) - 0.6).abs() < 1e-12);
        assert!((r.at(14.0 * DAY) - 0.2).abs() < 1e-12);
        assert!((r.at(20.0 * DAY) - 0.2).abs() < 1e-12);
    }
}
