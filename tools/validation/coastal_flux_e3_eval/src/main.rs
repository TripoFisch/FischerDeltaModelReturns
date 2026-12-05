//! Read-only queries of the same sampler used by native particles.
use fdmr_compute::mesh::{MeshTopology, MeshTracer, View};
use serde_json::{json, Value};
use std::{fs, io::{BufWriter, Write}};

fn array(v: &Value) -> &[Value] { v.as_array().expect("array") }
fn floats(v: &Value) -> Vec<f64> {
    array(v).iter().map(|x| x.as_f64().expect("finite number")).collect()
}
fn index(v: &Value) -> usize { v.as_u64().expect("nonnegative index") as usize }
fn main() {
    let args: Vec<_> = std::env::args().collect();
    let spec: Value = serde_json::from_slice(&fs::read(&args[1]).unwrap()).unwrap();
    let g = &spec["geometry"];
    let topo = MeshTopology {
        x: floats(&g["x"]), y: floats(&g["y"]), depth: floats(&g["depth_m"]),
        tri: array(&g["triangles"]).iter().map(|r| [index(&r[0]),index(&r[1]),index(&r[2])]).collect(),
        open: vec![], handoff: vec![],
    };
    let mut engine = MeshTracer::new(topo, spec["times"][0].as_f64().unwrap(), 2027, 0.0);
    for path in array(&spec["days"]) {
        engine.load_day(&fs::read(path.as_str().unwrap()).unwrap()).unwrap();
    }
    if let Some(paths) = spec["views"].as_array() {
        for path in paths { engine.load_views(&fs::read(path.as_str().unwrap()).unwrap()).unwrap(); }
    }
    let view = match spec["view"].as_str().unwrap_or("mean") {
        "mean" => View::Mean, "surface" => View::Surface, "bed" => View::Bed,
        _ => panic!("unsupported view"),
    };
    let points: Vec<_> = array(&spec["points"]).iter().map(|p| {
        let w = floats(&p["weights"]); assert_eq!(w.len(),3);
        (index(&p["triangle"]),[w[0],w[1],w[2]])
    }).collect();
    let mut out = BufWriter::new(fs::File::create(&args[2]).unwrap());
    for time in floats(&spec["times"]) {
        let values: Vec<_> = points.iter().map(|&(tri,w)|
            engine.velocity_in_triangle(tri,w,time,view).expect("native sampler support missing")
        ).collect();
        writeln!(out,"{}",json!({"time":time,"values":values})).unwrap();
        out.flush().unwrap();
    }
}
