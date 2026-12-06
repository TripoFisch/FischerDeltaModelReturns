//! Research-only trace and scheduling control; absent without its feature.

use super::Block;

#[derive(Debug, Clone, Default)]
pub(super) struct Diagnostic {
    pub enabled: bool,
    pub equal_partition: bool,
    pub elapsed: f64,
    pub trace: Vec<Vec<f64>>,
}

impl Diagnostic {
    pub fn reset(&mut self) {
        self.trace.clear();
        self.elapsed = 0.0;
    }
}

impl Block {
    /// Research-only: retain actual native algebra and optionally evenly
    /// partition the remaining interval below the original CFL bound.
    pub fn set_hydraulic_diagnostic(&mut self, enabled: bool, equal_partition: bool) {
        self.diagnostic.enabled = enabled;
        self.diagnostic.equal_partition = equal_partition;
        self.diagnostic.reset();
    }

    /// Rows from the most recent advance; reset before every trial.
    #[must_use]
    pub fn hydraulic_trace(&self) -> &[Vec<f64>] {
        &self.diagnostic.trace
    }
}

#[cfg(test)]
mod tests {
    use super::super::*;
    use std::fs::File;
    use std::io::{BufWriter, Write};

    fn ring() -> Block {
        let nc = 32;
        let cells = (0..nc)
            .map(|_| Cell {
                section: Section::rectangular(-40., 500., 50.),
                length: 125.,
            })
            .collect();
        let faces = (0..nc)
            .map(|c| Face {
                from: End::Cell(c),
                to: End::Cell((c + 1) % nc),
                dx: 125.,
                azimuth: 90.,
                prev: Some((c + nc - 1) % nc),
                next: Some((c + 1) % nc),
            })
            .collect();
        let mut block = Block::new(
            Params {
                layers: 2,
                manning: 0.,
                interfacial: 0.,
                ..Params::default()
            },
            cells,
            faces,
            0,
        )
        .unwrap();
        for c in 0..nc {
            let perturb =
                0.001 * (2. * std::f64::consts::PI * 8. * (c as f64 + 0.5) / nc as f64).cos();
            block
                .set_cell(
                    c,
                    &[500. * (20. + perturb), 500. * (20. - perturb)],
                    &[30., 30.],
                )
                .unwrap();
        }
        block.u.fill(vec![0.12, 0.12]);
        block
    }

    #[test]
    fn diagnostic_observer_is_bitwise_passive() {
        let mut plain = ring();
        let mut traced = plain.clone();
        traced.set_hydraulic_diagnostic(true, false);
        for _ in 0..20 {
            let a = plain
                .advance_transport(30., &[], &[], (0., 0.), (0., 0.), &[], &[])
                .unwrap();
            let b = traced
                .advance_transport(30., &[], &[], (0., 0.), (0., 0.), &[], &[])
                .unwrap();
            assert_eq!(a, b);
            for (a, b) in plain
                .area
                .iter()
                .flatten()
                .zip(traced.area.iter().flatten())
            {
                assert_eq!(a.to_bits(), b.to_bits());
            }
            for (a, b) in plain.u.iter().flatten().zip(traced.u.iter().flatten()) {
                assert_eq!(a.to_bits(), b.to_bits());
            }
            for (a, b) in plain
                .salt
                .iter()
                .flatten()
                .zip(traced.salt.iter().flatten())
            {
                assert_eq!(a.to_bits(), b.to_bits());
            }
        }
    }

    #[test]
    #[ignore = "bounded frozen hydraulic diagnosis export"]
    fn export_neutral_interface_control() {
        let path = std::env::var("FDMR_INTERFACE_CONTROL").expect("explicit output file");
        let mut out = BufWriter::new(File::create(path).unwrap());
        writeln!(
            out,
            "step,time_s,cell,area0_m2,area1_m2,u0_ms,u1_ms,q0_m3s,q1_m3s,salt0_psum3,salt1_psum3"
        )
        .unwrap();
        let mut block = ring();
        for step in 0..=2000 {
            for c in 0..32 {
                writeln!(
                    out,
                    "{step},{},{c},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e},{:.17e}",
                    step * 2,
                    block.area[c][0],
                    block.area[c][1],
                    block.u[c][0],
                    block.u[c][1],
                    block.q[c][0],
                    block.q[c][1],
                    block.salt[c][0],
                    block.salt[c][1]
                )
                .unwrap();
            }
            if step < 2000 {
                // Prescribed constant carrier. This is the same wet/wet mean
                // area used in substep, passed through the actual water and
                // scalar acceptance kernel; momentum is explicitly bypassed.
                let cols = (0..32).map(|c| block.cell_column(c)).collect::<Vec<_>>();
                let q = (0..32)
                    .map(|c| {
                        (0..2)
                            .map(|k| {
                                0.12 * f64::midpoint(cols[c].area[k], cols[(c + 1) % 32].area[k])
                            })
                            .collect()
                    })
                    .collect();
                let mut report = Report::default();
                block.transport(2., &[], &[], &cols, &[], q, &mut report);
            }
        }
    }
}
