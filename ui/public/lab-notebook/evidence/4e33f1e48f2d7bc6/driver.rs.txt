// Appended only in a private copy of the network module for testing.
pub fn compare() {
    for seed in [7, 23, 43] {
        for pools in [1, 3, 10] {
            for v in [5., 30., 60., 300.] {
                for parts in [1, 4, 12] {
                    trial("steady", pools, seed, v, v, parts, 0.);
                }
            }
        }
        for parts in [1, 4, 12] {
            for (tag, v0, v1) in [
                ("draining", 61., 1.),
                ("drained", 60., 0.),
                ("falling", 90., 30.),
                ("rising", 30., 90.),
                ("half", 90., 30.),
                ("return", 60., 60.),
                ("closed", 60., 60.),
                ("back", 60., 60.),
                ("split", 60., 60.),
            ] {
                trial(
                    tag,
                    1,
                    seed,
                    v0,
                    v1,
                    parts,
                    if tag == "half" { 30. } else { 0. },
                );
            }
        }
    }
}

fn trial(tag: &str, n: usize, seed: u64, start: f64, finish: f64, parts: u32, born: f64) {
    let mut topo = Topology {
        up: vec![],
        down: vec![],
        length: vec![],
        nodes: n,
        sea: vec![],
        pools: n,
        link_pool: vec![],
        link_node: vec![],
    };
    let mut links = Vec::new();
    for i in 0..n - 1 {
        topo.link_pool.extend([i, i + 1]);
        topo.link_node.extend([i, i]);
        links.extend([1., -1.]);
    }
    if tag == "return" {
        topo.link_pool.extend([0, 0]);
        topo.link_node.extend([0, 0]);
        links.extend([1., -1.]);
    }
    let mut tracer = NetworkTracer::new(topo, 0., seed, 0.);
    let mut state = Now {
        u_up: vec![],
        u_down: vec![],
        q_up: vec![],
        q_down: vec![],
        volume: vec![],
        export: vec![0.; 2 * n],
        withdrawal: vec![0.; 2 * n],
        pool_volume: vec![start; n],
        link_flow: links,
        inflow: vec![0.; 2 * n],
        back: tag == "back",
        // INSERT_MOTION
    };
    if tag == "back" {
        state.inflow[n] = 1.;
    } else if tag == "split" {
        state.export[n] = 0.25;
        state.withdrawal[n] = 0.75;
    } else if tag != "closed" {
        state.export[2 * n - 1] = 1.;
    }
    if !state.back && tag != "closed" {
        state.inflow[n] = 1. + (finish - start) / 60.;
    }
    let dt = 60. / f64::from(parts);
    let mut parcels = vec![Place::Pool(0); 20000];
    let rate = (finish - start) / 60.;
    for step in 1..=parts {
        let end = f64::from(step) * dt;
        let left = dt.min(end - born);
        if left <= 0. {
            continue;
        }
        state.pool_volume.fill(start + rate * (end - dt / 2.));
        // SET_MOTION
        for p in &mut parcels {
            *p = tracer.advance(*p, left, &state, 0.);
        }
    }
    let mut count = vec![0; n + 2];
    for place in parcels {
        let j = match place {
            Place::Pool(i) => i,
            Place::Gone(Fate::Diverted) => n + 1,
            Place::Gone(Fate::Exported | Fate::Inflow(_)) => n,
            _ => panic!("unaccounted parcel"),
        };
        count[j] += 1;
    }
    print!("{tag} {n} {seed} {start} {finish} {parts}");
    for k in count {
        print!(" {k}");
    }
    println!();
}
