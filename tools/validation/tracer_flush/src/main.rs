//! Research replay of published fields through the browser's native Region.
//! SPEC contains explicit topology, file paths, joins and release: no fitting.
use std::{cell::RefCell, collections::HashMap, fs, io::Write, rc::Rc};
use fdmr_compute::{mesh::{MeshTopology, MeshTracer, MeshRelease}, network::{Topology, NetworkTracer, NetRelease, Place}, region::{Region, Entry}};
use fdmr_math::fate::Weathering;
use serde_json::{Value, json};

fn arr(v: &Value) -> &[Value] { v.as_array().map(Vec::as_slice).unwrap_or(&[]) }
fn us(v: &Value) -> usize { v.as_u64().expect("nonnegative index") as usize }
fn fl(v: &Value) -> f64 { v.as_f64().expect("finite number") }
fn floats(v: &Value) -> Vec<f64> { arr(v).iter().map(fl).collect() }
fn indices(v: &Value) -> Vec<usize> { arr(v).iter().map(us).collect() }
fn name(v: &Value) -> &str { v.as_str().expect("string") }
fn bytes(v: &Value) -> Vec<u8> { fs::read(name(v)).expect("field file") }

fn main() {
    let args: Vec<_> = std::env::args().collect();
    let spec: Value = serde_json::from_slice(&fs::read(&args[1]).unwrap()).unwrap();
    let start = fl(&spec["start"]); let end = fl(&spec["end"]);
    let seed = spec["seed"].as_u64().unwrap();
    let mut region = Region::new();
    let mut nets = Vec::new(); let mut meshes = Vec::new();
    let mut net_at = HashMap::new(); let mut mesh_at = HashMap::new();
    for n in arr(&spec["networks"]) {
        let t = &n["topology"];
        let topo = Topology { up: indices(&t["up"]), down: indices(&t["down"]), length: floats(&t["length"]), nodes: us(&t["nodes"]), sea: indices(&t["sea"]), pools: us(&t["pools"]), link_pool: indices(&t["link_pool"]), link_node: indices(&t["link_node"]) };
        let mut engine = NetworkTracer::new(topo, start, seed, fl(&spec["network_dispersion"]));
        for p in arr(&n["channels"]) { engine.load_channels(&bytes(p)).unwrap(); }
        for p in arr(&n["nodes"]) { engine.load_nodes(&bytes(p)).unwrap(); }
        for p in arr(&n["links"]) { engine.load_links(&bytes(p)).unwrap(); }
        engine.set_handoff(&indices(&n["owned"]));
        engine.set_outlets(&arr(&n["outlets"]).iter().map(|o| us(&o["at"])).collect::<Vec<_>>());
        engine.set_cuts(&arr(&n["cuts"]).iter().map(|c| (us(&c["element"]), fl(&c["at"]), c["inside"] == "down")).collect::<Vec<_>>());
        if !arr(&n["widths"]).is_empty() { engine.set_widths(&floats(&n["widths"])); }
        let shared = Rc::new(RefCell::new(engine));
        let i = region.add_network(shared.clone(), n["canal"] == true);
        net_at.insert(name(&n["id"]).to_string(), i); nets.push(shared);
    }
    for m in arr(&spec["meshes"]) {
        let g = &m["geometry"];
        let topo = MeshTopology { x: floats(&g["x"]), y: floats(&g["y"]), depth: floats(&g["depth_m"]), tri: arr(&g["triangles"]).iter().map(|r| [us(&r[0]),us(&r[1]),us(&r[2])]).collect(), open: arr(&m["open"]).iter().map(|e| (us(&e[0]),us(&e[1]))).collect(), handoff: arr(&m["handoff"]).iter().map(|e| (us(&e[0]),us(&e[1]),us(&e[2]) as u32)).collect() };
        let mut engine = MeshTracer::new(topo, start, seed+1, fl(&spec["mesh_diffusivity"]));
        for p in arr(&m["days"]) { engine.load_day(&bytes(p)).unwrap(); }
        if let Some(flags)=g["mouth"]["inside"].as_str() { engine.set_inside(flags.chars().map(|c|c=='1').collect()); }
        if let Some(flags)=g["mouth"]["bays"]["of"].as_str() { engine.set_areas(&flags.chars().map(|c|c.to_digit(10).filter(|k|*k>0 && *k<8).map_or(0,|k|1u8<<k)).collect::<Vec<_>>()); }
        if spec["node_diffusivity"] == true && !arr(&g["diffusivity_m2s"]).is_empty() { engine.set_node_diffusivity(floats(&g["diffusivity_m2s"])); }
        if spec["storage"] == true { engine.set_storage(&arr(&g["storage"]).iter().map(|s| (us(&s["node"]),fl(&s["reach_m"]),floats(&s["levels"]),floats(&s["volumes"]))).collect::<Vec<_>>()); }
        let shared = Rc::new(RefCell::new(engine));
        let i = region.add_mesh(shared.clone()); mesh_at.insert(name(&m["id"]).to_string(),i); meshes.push(shared);
    }
    for n in arr(&spec["networks"]) {
        let ni = net_at[name(&n["id"])];
        for (k,o) in arr(&n["outlets"]).iter().enumerate() { region.set_outlet(ni,k,net_at[name(&o["to"])],us(&o["node"])); }
        for (k,c) in arr(&n["cuts"]).iter().enumerate() {
            let mi = mesh_at[name(&c["to"])]; let x=fl(&c["x"]); let y=fl(&c["y"]);
            region.set_cut_out(ni,k,mi,x,y); region.add_crossing_back(mi,ni,Entry::Cut(k),x,y);
        }
        for j in arr(&n["junctions"]) {
            let mi=mesh_at[name(&j["to"])]; let node=us(&j["node"]); let x=fl(&j["x"]); let y=fl(&j["y"]);
            region.set_junction_out(ni,node,mi,x,y); region.add_crossing_back(mi,ni,Entry::Junction(node),x,y);
        }
    }
    for m in arr(&spec["meshes"]) {
        let mi=mesh_at[name(&m["id"])];
        for (edge,to) in arr(&m["handoff_to"]).iter().enumerate() {
            if let Some(&ni)=net_at.get(name(to)) { region.set_edge(mi,edge as u32,ni); }
            else if let Some(&mo)=mesh_at.get(name(to)) { region.set_mesh_edge(mi,edge as u32,mo); }
            else { panic!("unrepresented mesh handoff {}",name(to)); }
        }
    }
    let release=&spec["release"]; let parcels=us(&spec["parcels"]); let mass=parcels as f64;
    let track=spec["track_gate"]==true;
    let groups=if track {parcels}else{1};
    for tag in 0..groups {
    let mut weathering=Weathering::default();
    if track {weathering.visits.tag=(tag+1) as u32;}
    let count=parcels/groups; let group_mass=mass/groups as f64;
    if release["kind"] == "network" {
        let i=net_at[name(&release["reach"])];
        nets[i].borrow_mut().add_release(NetRelease { at: Place::Channel(us(&release["element"]),fl(&release["x"])),start,duration:0.0,mass:group_mass,weathering,parcels:count });
    } else {
        let i=mesh_at[name(&release["reach"])];
        assert!(meshes[i].borrow_mut().add_release(MeshRelease { x:fl(&release["x"]),y:fl(&release["y"]),start,duration:0.0,mass:group_mass,weathering,parcels:count }),"release outside mesh");
    }
    }
    let mut out=fs::File::create(&args[2]).unwrap();
    let mut previous=vec![false;parcels];
    let mut first_exit=vec![f64::NAN;parcels];
    let mut returns=vec![0u32;parcels];
    let mut exits=vec![0u32;parcels];
    let mut ever_areas=vec![0u8;parcels];
    let mut now_areas=vec![0u8;parcels];
    let mut t=start;
    // Optional deterministic timestep study. Keep the 300 s Gate observation
    // cadence unchanged; only subdivide the physical advance to that time.
    let integration_step=spec["integration_step_s"].as_f64();
    if let Some(dt)=integration_step { assert!(dt.is_finite() && dt>0.0 && dt<=60.0,"invalid integration timestep"); }
    while t < end {
        t=(t+if track {300.0}else{3600.0}).min(end);
        if let Some(dt)=integration_step {
            while region.time()<t {
                let next=(region.time()+dt).min(t); let before=region.time();
                region.step_to(next);
                assert!(region.time()>before,"field coverage stopped refined engine");
            }
        } else { region.step_to(t); }
        assert!((region.time()-t).abs()<0.001,"field coverage stopped engine");
        if track {
            let mut seen=vec![false;parcels]; let mut state=vec![false;parcels];
            now_areas.fill(0);
            for n in &nets { for (v,_) in n.borrow().visits() { let k=v.tag as usize-1; assert!(!seen[k],"duplicate tag");seen[k]=true;state[k]=false;ever_areas[k]|=v.ever; } }
            for (i,m) in meshes.iter().enumerate() { for (v,open) in m.borrow().visits() {let k=v.tag as usize-1; assert!(!seen[k],"duplicate tag");seen[k]=true;state[k]=i!=0 || !open || v.now&1==0;ever_areas[k]|=v.ever;now_areas[k]=v.now;} }
            for k in 0..parcels { if seen[k] {
                if state[k] && !previous[k] {exits[k]+=1;if first_exit[k].is_nan(){first_exit[k]=t;}}
                if !state[k] && previous[k] {returns[k]+=1;}
                previous[k]=state[k];
            } }
            if (t-start)%3600.0!=0.0 && t!=end {continue;}
        }
        let b=region.balance();
        let net: Vec<_>=nets.iter().map(|n| {let b=n.borrow().balance();json!({"in_water":b.in_water,"released":b.released,"handed_on":b.handed_on,"to_sea":b.to_sea,"exported":b.exported,"diverted":b.diverted})}).collect();
        let mesh: Vec<_>=meshes.iter().map(|m| {
            let m=m.borrow(); let b=m.balance();
            let mut xs: Vec<_>=m.parcel_states().iter().filter(|p| p.2==-1).map(|p| p.0).collect();
            xs.sort_by(f64::total_cmp);
            let xq:Vec<_>=if xs.is_empty(){vec![]}else{[0.0,0.1,0.5,0.9,1.0].iter().map(|q|xs[(q*(xs.len()-1) as f64) as usize]).collect()};
            json!({"in_water":b.in_water,"inside_mouth":b.inside,"released":b.released,"handed_on":b.handed_on,"to_sea":b.to_sea,"x_quantiles":xq})
        }).collect();
        let crossings=if track {json!({"sample_s":300,"ever_exited":first_exit.iter().filter(|v|v.is_finite()).count(),"ever_returned":returns.iter().filter(|v|**v>0).count(),"exit_crossings":exits.iter().sum::<u32>(),"return_crossings":returns.iter().sum::<u32>(),"ever_san_pablo":ever_areas.iter().filter(|a|**a&8!=0).count(),"ever_suisun_carquinez":ever_areas.iter().filter(|a|**a&16!=0).count(),"now_san_pablo":now_areas.iter().filter(|a|**a&8!=0).count(),"now_suisun_carquinez":now_areas.iter().filter(|a|**a&16!=0).count()})}else{Value::Null};
        let row=json!({"t":t,"hours":(t-start)/3600.0,"released":b.released,"in_water":b.in_water,"canal_in_water":b.canal_in_water,"canal_exported":b.canal_exported,"network_to_sea":b.to_sea,"mesh_to_sea":b.mesh_to_sea,"exported":b.exported,"diverted":b.diverted,"lost_at_join":b.lost_at_join,"unsupported_at_join":b.unsupported_at_join,"accounted":b.accounted(),"networks":net,"meshes":mesh,"golden_gate":crossings});
        writeln!(out,"{}",row).unwrap(); out.flush().unwrap();
        assert!((b.accounted()-mass).abs()<1e-7*mass,"mass closure failed");
        if spec["allow_incomplete"] != true { assert!(b.lost_at_join==0.0 && b.unsupported_at_join==0.0,"incomplete handoff"); }
    }
}
