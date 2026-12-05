//! Read-only sampled tag support. No transport, RNG or field access occurs here.
use serde_json::{json, Value};

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum State {
    Inside,
    Outside,
    Censored,
    Unknown,
}

pub struct Support {
    start: f64,
    time: f64,
    samples: usize,
    previous: Vec<State>,
    first_exit: Vec<Option<[f64; 2]>>,
    first_return: Vec<Option<[f64; 2]>>,
    exits: Vec<usize>,
    returns: Vec<usize>,
    ever_outside: Vec<bool>,
    ever_unsupported: Vec<bool>,
    inside_left: Vec<f64>,
    outside_left: Vec<f64>,
    unsupported_left: Vec<f64>,
}

impl Support {
    /// The caller must independently establish that every pulse starts inside.
    pub fn new(count: usize, start: f64) -> Self {
        assert!(count > 0 && start.is_finite());
        Self {
            start, time: start, samples: 0, previous: vec![State::Inside; count],
            first_exit: vec![None; count], first_return: vec![None; count],
            exits: vec![0; count], returns: vec![0; count],
            ever_outside: vec![false; count], ever_unsupported: vec![false; count],
            inside_left: vec![0.0; count], outside_left: vec![0.0; count],
            unsupported_left: vec![0.0; count],
        }
    }

    pub fn observe(&mut self, time: f64, current: &[State]) {
        assert!(time.is_finite() && time > self.time);
        assert_eq!(current.len(), self.previous.len());
        let dt = time - self.time;
        let window = [self.time, time];
        for (k, &state) in current.iter().enumerate() {
            match self.previous[k] {
                State::Inside => self.inside_left[k] += dt,
                State::Outside => self.outside_left[k] += dt,
                _ => self.unsupported_left[k] += dt,
            }
            match (self.previous[k], state) {
                (State::Inside, State::Outside) => {
                    self.exits[k] += 1;
                    self.first_exit[k].get_or_insert(window);
                }
                (State::Outside, State::Inside) if self.first_exit[k].is_some() => {
                    self.returns[k] += 1;
                    self.first_return[k].get_or_insert(window);
                }
                _ => {}
            }
            self.ever_outside[k] |= state == State::Outside;
            self.ever_unsupported[k] |= matches!(state, State::Censored | State::Unknown);
            self.previous[k] = state;
        }
        self.samples += 1;
        self.time = time;
    }

    pub fn summary(&self) -> Value {
        let count = |state| self.previous.iter().filter(|&&s| s == state).count();
        let sum = |xs: &[f64]| xs.iter().sum::<f64>();
        json!({
            "samples": self.samples, "time": self.time, "start": self.start,
            "inside_supported": count(State::Inside), "outside_supported": count(State::Outside),
            "censored_terminal": count(State::Censored), "unknown_unseen": count(State::Unknown),
            "ever_supported_outside": self.ever_outside.iter().filter(|&&x| x).count(),
            "ever_unsupported": self.ever_unsupported.iter().filter(|&&x| x).count(),
            "first_detected_exit": self.first_exit.iter().filter(|x| x.is_some()).count(),
            "first_detected_return": self.first_return.iter().filter(|x| x.is_some()).count(),
            "detected_exit_crossings": self.exits.iter().sum::<usize>(),
            "detected_return_crossings": self.returns.iter().sum::<usize>(),
            "sampled_inside_exposure_parcel_s": sum(&self.inside_left),
            "sampled_outside_exposure_parcel_s": sum(&self.outside_left),
            "unsupported_exposure_parcel_s": sum(&self.unsupported_left),
            "exposure_method": "Left-endpoint sampled occupation, not exact continuous residence; missed sub-cadence excursions are possible."
        })
    }

    pub fn final_tags(&self) -> Value {
        json!({"start": self.start, "end": self.time, "samples": self.samples,
            "columns": ["tag", "first_detected_exit_window", "first_detected_return_window", "detected_exits", "detected_returns", "ever_outside_supported", "ever_unsupported", "sampled_inside_s", "sampled_outside_s", "unsupported_s"],
            "rows": (0..self.previous.len()).map(|k| json!([
                k+1, self.first_exit[k], self.first_return[k], self.exits[k], self.returns[k],
                self.ever_outside[k], self.ever_unsupported[k], self.inside_left[k],
                self.outside_left[k], self.unsupported_left[k]
            ])).collect::<Vec<_>>()})
    }
}

#[cfg(test)]
mod tests {
    use super::{State::*, Support};

    #[test]
    fn censored_or_unknown_states_never_generate_gate_events() {
        let mut s = Support::new(2, 0.0);
        s.observe(300.0, &[Censored, Unknown]);
        s.observe(600.0, &[Outside, Inside]);
        let r = s.summary();
        assert_eq!(r["first_detected_exit"], 0);
        assert_eq!(r["first_detected_return"], 0);
        assert_eq!(r["ever_supported_outside"], 1);
        assert_eq!(r["ever_unsupported"], 2);
        assert_eq!(r["sampled_inside_exposure_parcel_s"], 600.0);
        assert_eq!(r["unsupported_exposure_parcel_s"], 600.0);
    }

    #[test]
    fn repeated_crossings_keep_unique_events_and_first_detected_windows() {
        let mut s = Support::new(1, 100.0);
        for (t, state) in [(400.0, Outside), (700.0, Inside), (1000.0, Outside), (1300.0, Inside)] {
            s.observe(t, &[state]);
        }
        let r = s.summary();
        assert_eq!(r["first_detected_exit"], 1);
        assert_eq!(r["first_detected_return"], 1);
        assert_eq!(r["detected_exit_crossings"], 2);
        assert_eq!(r["detected_return_crossings"], 2);
        assert_eq!(s.final_tags()["rows"][0][1], serde_json::json!([100.0, 400.0]));
        assert_eq!(r["sampled_inside_exposure_parcel_s"], 600.0);
        assert_eq!(r["sampled_outside_exposure_parcel_s"], 600.0);
    }

    #[test]
    fn unsupported_gap_breaks_transition_but_not_historical_first_exit() {
        let mut s = Support::new(1, 0.0);
        for (i, state) in [Outside, Unknown, Inside, Outside, Inside].iter().enumerate() {
            s.observe((i+1) as f64 * 300.0, &[*state]);
        }
        let r = s.summary();
        assert_eq!(r["detected_exit_crossings"], 2);
        assert_eq!(r["detected_return_crossings"], 1);
        assert_eq!(s.final_tags()["rows"][0][2], serde_json::json!([1200.0, 1500.0]));
        let total = r["sampled_inside_exposure_parcel_s"].as_f64().unwrap()
            + r["sampled_outside_exposure_parcel_s"].as_f64().unwrap()
            + r["unsupported_exposure_parcel_s"].as_f64().unwrap();
        assert_eq!(total, 1500.0);
    }
}
