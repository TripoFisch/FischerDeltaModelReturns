//! Additional evidence for the frozen opt-in comparison; no scalar equations.
#![cfg(test)]

use super::{Block, End, Report, ScalarTransportAudit};
use std::fs::File;
use std::io::{self, BufWriter, Write};
use std::path::Path;

pub(super) const PLAN: &str = "f5a2c803f931c25b2a82e182776e67fbaae7d5d046b3417702d754bc870b609c";
const NAMES: [&str; 10] = [
    "reconstructed",
    "zero_slope",
    "no_outflow",
    "dispersion_fallback",
    "port_fallback",
    "topology_fallback",
    "junction_buffer_fallback",
    "dry_fallback",
    "donor_budget_fallback",
    "invalid_partition_fallback",
];

fn counts(a: &ScalarTransportAudit) -> [usize; 10] {
    [
        a.reconstructed,
        a.zero_slope,
        a.no_outflow,
        a.dispersion_fallback,
        a.port_fallback,
        a.topology_fallback,
        a.junction_buffer_fallback,
        a.dry_fallback,
        a.donor_budget_fallback,
        a.invalid_partition_fallback,
    ]
}

pub(super) fn assert_state_bits(a: &Block, b: &Block) {
    for (aa, bb) in [
        (&a.area, &b.area),
        (&a.salt, &b.salt),
        (&a.tracer, &b.tracer),
        (&a.u, &b.u),
        (&a.q, &b.q),
        (&a.guess, &b.guess),
    ] {
        assert_eq!(aa.len(), bb.len());
        for (left, right) in aa.iter().zip(bb) {
            assert_eq!(left.len(), right.len());
            for (x, y) in left.iter().zip(right) {
                assert_eq!(x.to_bits(), y.to_bits());
            }
        }
    }
}

pub(super) struct AuditWriter {
    steps: BufWriter<File>,
    faces: BufWriter<File>,
    cells: BufWriter<File>,
}

impl AuditWriter {
    pub(super) fn new(path: &Path) -> io::Result<Self> {
        let create = |name: &str| {
            File::options()
                .write(true)
                .create_new(true)
                .open(path.join(name))
                .map(BufWriter::new)
        };
        let mut steps = create("scalar_audit.csv")?;
        write!(steps, "step,t0_s,dt_s,profile,cell_layers")?;
        for scalar in ["salt", "dye"] {
            for name in NAMES {
                write!(steps, ",{scalar}_{name}")?;
            }
        }
        writeln!(steps, ",volume0_m3,volume1_m3,salt0_psum3,salt1_psum3,dye0_kg,dye1_kg,min_salt_psu,max_salt_psu,min_dye_kgm3,max_dye_kgm3,observer_parity_checked")?;
        let mut faces = create("witness_faces.csv")?;
        writeln!(faces, "step,t0_s,dt_s,profile,face,layer,from_cell,to_cell,requested_water_m3,accepted_water_m3,salt_psum3,dye_kg")?;
        let mut cells = create("witness_cells.csv")?;
        writeln!(cells, "step,t0_s,dt_s,profile,cell,layer,initial_volume_m3,initial_salt_psum3,initial_dye_kg,retained_salt_psum3,retained_dye_kg,incoming_salt_psum3,incoming_dye_kg,horizontal_volume_m3,horizontal_salt_psum3,horizontal_dye_kg,final_volume_m3,final_salt_psum3,final_dye_kg,salt_reconstructed,dye_reconstructed")?;
        Ok(Self {
            steps,
            faces,
            cells,
        })
    }

    #[allow(clippy::too_many_arguments)]
    pub(super) fn record(
        &mut self,
        step: usize,
        t0: f64,
        h: f64,
        profile: &str,
        block: &Block,
        report: &Report,
        parity_checked: bool,
    ) -> io::Result<()> {
        assert_eq!(block.params.layers, 2);
        write!(
            self.steps,
            "{step},{t0:.17e},{h:.17e},{profile},{}",
            2 * block.cells.len()
        )?;
        for audit in [&report.transport.salt, &report.transport.tracer] {
            for count in counts(audit) {
                write!(self.steps, ",{count}")?;
            }
        }
        let mut volume = [0.0; 2];
        let mut salt = [0.0; 2];
        let mut dye = [0.0; 2];
        let mut lo = [f64::INFINITY; 2];
        let mut hi = [f64::NEG_INFINITY; 2];
        for (c, cell) in block.cells.iter().enumerate() {
            for k in 0..2 {
                let v = block.area[c][k] * cell.length;
                volume[k] += v;
                salt[k] += block.salt[c][k];
                dye[k] += block.tracer[c][k];
                for (j, concentration) in [block.salt[c][k] / v, block.tracer[c][k] / v]
                    .into_iter()
                    .enumerate()
                {
                    assert!(concentration.is_finite() && concentration >= 0.0);
                    lo[j] = lo[j].min(concentration);
                    hi[j] = hi[j].max(concentration);
                }
            }
        }
        for value in [
            volume[0], volume[1], salt[0], salt[1], dye[0], dye[1], lo[0], hi[0], lo[1], hi[1],
        ] {
            write!(self.steps, ",{value:.17e}")?;
        }
        writeln!(self.steps, ",{}", usize::from(parity_checked))?;
        assert_eq!(report.transport_traces.len(), usize::from(parity_checked));
        for trace in &report.transport_traces {
            assert_eq!(trace.h.to_bits(), h.to_bits());
            for f in &trace.faces {
                let face = &block.faces[f.face];
                let (End::Cell(from), End::Cell(to)) = (face.from, face.to) else {
                    unreachable!("periodic control")
                };
                writeln!(self.faces, "{step},{t0:.17e},{h:.17e},{profile},{},{},{from},{to},{:.17e},{:.17e},{:.17e},{:.17e}",
                    f.face, f.layer, f.requested_volume, f.volume, f.salt, f.tracer)?;
            }
            for c in &trace.cells {
                write!(
                    self.cells,
                    "{step},{t0:.17e},{h:.17e},{profile},{},{}",
                    c.cell, c.layer
                )?;
                for value in c
                    .initial
                    .iter()
                    .chain(&c.retained)
                    .chain(&c.incoming)
                    .chain(&c.horizontal)
                    .chain(&c.final_inventory)
                {
                    write!(self.cells, ",{value:.17e}")?;
                }
                writeln!(
                    self.cells,
                    ",{},{}",
                    usize::from(c.salt_reconstructed),
                    usize::from(c.tracer_reconstructed)
                )?;
            }
        }
        Ok(())
    }

    pub(super) fn flush(&mut self) -> io::Result<()> {
        self.steps.flush()?;
        self.faces.flush()?;
        self.cells.flush()
    }
}
