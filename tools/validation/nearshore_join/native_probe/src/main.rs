//! Exact native receiver-location checks on both sides of every published join.
use fdmr_compute::mesh::{MeshTopology, MeshTracer};
use fdmr_math::fate::Weathering;
use serde_json::{json, Value};
use std::{env, fs, path::Path};

fn floats(v: &Value) -> Vec<f64> {
    v.as_array().unwrap().iter().map(|x| x.as_f64().unwrap()).collect()
}

fn engine(root: &Path, name: &str, g: &Value) -> MeshTracer {
    let topo = MeshTopology {
        x: floats(&g["x"]), y: floats(&g["y"]), depth: floats(&g["depth_m"]),
        tri: g["triangles"].as_array().unwrap().iter().map(|v| [v[0].as_u64().unwrap() as usize,
            v[1].as_u64().unwrap() as usize, v[2].as_u64().unwrap() as usize]).collect(),
        open: vec![], handoff: vec![],
    };
    let mut out = MeshTracer::new(topo, 1796389200.0, 7, 0.0);
    out.load_day(&fs::read(root.join(name).join("2026-12-04.fdf")).unwrap()).unwrap();
    out
}

fn main() {
    let args: Vec<_> = env::args().collect();
    let root = Path::new(&args[1]);
    let b: Value = serde_json::from_slice(&fs::read(root.join("geometry/bay.json")).unwrap()).unwrap();
    let c: Value = serde_json::from_slice(&fs::read(root.join("geometry/coast.json")).unwrap()).unwrap();
    let mut bay = engine(root, "bay", &b);
    let mut coast = engine(root, "coast", &c);
    let x = floats(&b["x"]); let y = floats(&b["y"]);
    let mut rows = vec![];
    for edge in b["edges"]["coast"].as_array().unwrap() {
        let a = edge[0].as_u64().unwrap() as usize; let d = edge[1].as_u64().unwrap() as usize;
        let mx = (x[a] + x[d]) / 2.0; let my = (y[a] + y[d]) / 2.0;
        let dx = x[d] - x[a]; let dy = y[d] - y[a]; let length = dx.hypot(dy);
        let mut nx = dy / length; let mut ny = -dx / length;
        let t = b["triangles"].as_array().unwrap().iter().find(|t| {
            let z: Vec<_> = t.as_array().unwrap().iter().map(|v| v.as_u64().unwrap() as usize).collect();
            z.contains(&a) && z.contains(&d)
        }).expect("join is a Bay boundary");
        let ids: Vec<_> = t.as_array().unwrap().iter().map(|v| v.as_u64().unwrap() as usize).collect();
        let cx = ids.iter().map(|k| x[*k]).sum::<f64>() / 3.0;
        let cy = ids.iter().map(|k| y[*k]).sum::<f64>() / 3.0;
        if (cx - mx) * nx + (cy - my) * ny > 0.0 { nx = -nx; ny = -ny; }
        for offset in [-150.0, -1.0, 0.0, 1.0, 150.0] {
            let px = mx + offset * nx; let py = my + offset * ny;
            for (name, target) in [("bay", &mut bay), ("coast", &mut coast)] {
                let direct = target.locate(px, py); let near = target.locate_near(px, py, 5000.0);
                let accepted = near.map(|(_, xx, yy)| target.take_parcel(xx, yy, 1.0, 1796389200.0, Weathering::default())).unwrap_or(false);
                rows.push(json!({"bay_edge": [a,d], "offset_outward_from_bay_m": offset,
                    "receiver": name, "source_xy": [px,py], "direct_triangle": direct,
                    "near": near.map(|(tri,xx,yy)| json!({"triangle":tri,"xy":[xx,yy],"displacement_m":(xx-px).hypot(yy-py)})),
                    "accepted": accepted}));
            }
        }
    }
    println!("{}", serde_json::to_string_pretty(&json!({"time_utc":"2026-12-04T13:00:00Z",
        "scope":"Exact native locate/locate_near/take_parcel; no stepping. Positive normal points out of Bay. Negative points test Bay ownership; no requirement for coast to contain donor-side water.",
        "search_radius_m":5000,"rows":rows})).unwrap());
}
