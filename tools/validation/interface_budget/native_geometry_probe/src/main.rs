//! Read-only exact engine receiver-location probe at the southern mesh join.
use fdmr_compute::mesh::{MeshTopology, MeshTracer};
use fdmr_math::fate::Weathering;
use serde_json::{json, Value};
use std::{env, fs, path::Path};
fn floats(v: &Value) -> Vec<f64> { v.as_array().unwrap().iter().map(|x| x.as_f64().unwrap()).collect() }
fn main() {
    let args: Vec<_> = env::args().collect(); let root = Path::new(&args[1]);
    let b: Value = serde_json::from_slice(&fs::read(root.join("geometry/bay.json")).unwrap()).unwrap();
    let c: Value = serde_json::from_slice(&fs::read(root.join("geometry/coast.json")).unwrap()).unwrap();
    let topo = MeshTopology { x:floats(&c["x"]),y:floats(&c["y"]),depth:floats(&c["depth_m"]),
        tri:c["triangles"].as_array().unwrap().iter().map(|v| [v[0].as_u64().unwrap() as usize,v[1].as_u64().unwrap() as usize,v[2].as_u64().unwrap() as usize]).collect(),open:vec![],handoff:vec![] };
    let mut receiver = MeshTracer::new(topo, 1796389200.0, 7, 0.0);
    receiver.load_day(&fs::read(root.join("coast/2026-12-04.fdf")).unwrap()).unwrap();
    let bx=floats(&b["x"]);let by=floats(&b["y"]);let mut rows=vec![];
    for edge in [[3705usize,7776usize],[7457,7463],[7457,7776]] {
        let [a,d]=edge; let mx=(bx[a]+bx[d])/2.0; let my=(by[a]+by[d])/2.0;
        let dx=bx[d]-bx[a];let dy=by[d]-by[a];let length=dx.hypot(dy);
        for offset in [-150.0,0.0,150.0] {
            let x=mx+offset*(-dy)/length;let y=my+offset*dx/length;
            let direct=receiver.locate(x,y);let near=receiver.locate_near(x,y,5000.0);
            let accepted=near.map(|(_,px,py)|receiver.take_parcel(px,py,1.0,1796389200.0,Weathering::default())).unwrap_or(false);
            rows.push(json!({"bay_edge":edge,"normal_offset_m":offset,"source_xy":[x,y],"direct_triangle":direct,
                "nearest":near.map(|(t,px,py)|json!({"triangle":t,"xy":[px,py],"displacement_m":(px-x).hypot(py-y)})),"take_parcel_accepted":accepted}));
        }
    }
    println!("{}",serde_json::to_string_pretty(&json!({"time_utc":"2026-12-04T13:00:00Z","source":"actual MeshTracer.locate/locate_near/take_parcel; no stepping or guessed tolerance","search_radius_m":5000,"rows":rows,"limitations":"Normaloffsetsign follows listededgeorientation; bothdirections tested. This probes acceptance/relocation, not a simulatedshore bounce or a validated physicalpath."})).unwrap());
}
