//! Research observer only: records actual booking values, not another solver.
#![cfg(test)]

#[derive(Debug, Clone, Default, PartialEq)]
pub(super) struct TransportTrace {
    pub h: f64,
    pub requested_volume: Vec<Vec<f64>>,
    pub faces: Vec<FaceTrace>,
    pub cells: Vec<CellTrace>,
}

#[derive(Debug, Clone, PartialEq)]
pub(super) struct FaceTrace {
    pub face: usize,
    pub layer: usize,
    pub requested_volume: f64,
    pub volume: f64,
    pub salt: f64,
    pub tracer: f64,
}

#[derive(Debug, Clone, PartialEq)]
pub(super) struct CellTrace {
    pub cell: usize,
    pub layer: usize,
    pub initial: [f64; 3],
    pub retained: [f64; 2],
    pub incoming: [f64; 2],
    pub horizontal: [f64; 3],
    pub final_inventory: [f64; 3],
    pub salt_reconstructed: bool,
    pub tracer_reconstructed: bool,
}
