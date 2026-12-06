//! Research-only batched reads through the actual particle point sampler.
use fdmr_compute::mesh::{MeshTopology, MeshTracer, View};
use serde_json::{json, Value};
use std::{
    collections::HashMap,
    fs,
    io::{BufWriter, Write},
};

fn array(v: &Value) -> &[Value] {
    v.as_array().expect("array")
}
fn number(v: &Value) -> f64 {
    v.as_f64().expect("finite number")
}
fn index(v: &Value) -> usize {
    v.as_u64().expect("unsigned index") as usize
}
fn text(v: &Value) -> &str {
    v.as_str().expect("string")
}
fn floats(v: &Value) -> Vec<f64> {
    array(v).iter().map(number).collect()
}

fn main() {
    let args: Vec<_> = std::env::args().collect();
    if args.get(1).map(String::as_str) == Some("--identity") {
        println!(
            "{}",
            json!({"internal_max_dt_s":fdmr_compute::MAX_DT,
            "source_manifest_sha256":option_env!("FDMR_RESEARCH_SOURCE_SHA256").unwrap_or("unrecorded"),
            "research_cubic_sampler":true,"query_schema":1})
        );
        return;
    }
    let spec: Value = serde_json::from_slice(&fs::read(&args[1]).unwrap()).unwrap();
    let g = &spec["geometry"];
    let topology = MeshTopology {
        x: floats(&g["x"]),
        y: floats(&g["y"]),
        depth: floats(&g["depth_m"]),
        tri: array(&g["triangles"])
            .iter()
            .map(|r| [index(&r[0]), index(&r[1]), index(&r[2])])
            .collect(),
        open: vec![],
        handoff: vec![],
    };
    let mut engine = MeshTracer::new(topology, number(&spec["start"]), 127, 0.);
    for p in array(&spec["days"]) {
        engine.load_day(&fs::read(text(p)).unwrap()).unwrap();
    }
    for p in array(&spec["views"]) {
        engine.load_views(&fs::read(text(p)).unwrap()).unwrap();
    }
    for p in array(&spec["cubic"]) {
        engine
            .load_cubic_transport(&fs::read(text(p)).unwrap())
            .unwrap();
    }
    let mut groups = HashMap::new();
    for group in array(&spec["groups"]) {
        let triangles = array(&group["triangles"]);
        let weights = array(&group["weights"]);
        assert_eq!(triangles.len(), weights.len());
        let points: Vec<_> = triangles
            .iter()
            .zip(weights)
            .map(|(t, w)| (index(t), [number(&w[0]), number(&w[1]), number(&w[2])]))
            .collect();
        assert!(groups.insert(text(&group["id"]), points).is_none());
    }
    let mut output = BufWriter::new(fs::File::create(&args[2]).unwrap());
    let mut count = 0u64;
    for batch in array(&spec["batches"]) {
        let view = match text(&batch["view"]) {
            "mean" => View::Mean,
            "surface" => View::Surface,
            "bed" => View::Bed,
            _ => panic!("unknown view"),
        };
        let points = &groups[text(&batch["group"])];
        let values = engine.research_sample_batch(number(&batch["time"]), view, points);
        for value in values {
            for component in value.expect("unsupported native query") {
                assert!(component.is_finite());
                output.write_all(&component.to_le_bytes()).unwrap();
            }
            count += 1;
        }
    }
    output.flush().unwrap();
    println!(
        "{}",
        json!({"points":count,"output_bytes":count*24,"layout":"little-endian float64 east,north,depth in declared batch/point order","query_schema":1})
    );
}
