#[test]
fn history_probe() {
    use crate::network::{NetworkTracer, Topology, Via};
    use crate::region::{Entry, Region};
    use std::cell::RefCell;
    use std::rc::Rc;
    fn tagged(tag: u32) -> Weathering {
        let mut w = Weathering::default();
        w.visits.tag = tag;
        w
    }
    fn pair(name: &str, a: f32, b: f32, n: usize) -> Field {
        let mut values = vec![a; n];
        values.extend(vec![b; n]);
        Field {
            name: name.into(),
            unit: "".into(),
            encoding: Encoding::F32,
            values,
        }
    }
    fn file(dim: u8, n: usize, step: u32, fields: Vec<Field>) -> Vec<u8> {
        let mut bytes = vec![];
        FieldFile {
            reach: "history".into(),
            dims: dim,
            elements: n as u32,
            layers: 1,
            steps: 2,
            t0: 0,
            step_s: step,
            fields,
        }
        .write_to(&mut bytes)
        .unwrap();
        bytes
    }
    fn emit(mode: &str, t: &MeshTracer, time: f64) {
        let xy = t.parcel_states();
        let tags = t.parcel_visits();
        assert_eq!(tags.len(), xy.len());
        for (j, (x, y, phase, _)) in xy.iter().enumerate() {
            println!(
                "TRACE {mode} {time} {j} {} {x} {y} {phase} {}",
                tags[j].tag,
                t.mass_in_water()
            );
        }
    }

    // The current decelerates, reverses at t=450 and accelerates again.
    for (mode, step) in [("coarse", 300.), ("short", 15.)] {
        let topo = channel(5.);
        let n = topo.x.len();
        let mut t = MeshTracer::new(topo, 900., 1, 0.);
        t.load_day(&file(
            2,
            n,
            900,
            vec![
                pair("u", -0.125, 0.125, n),
                pair("v", 0., 0., n),
                pair("level", 0., 0., n),
            ],
        ))
        .unwrap();
        let schedule: &[&[f64]] = &[
            &[900., 842.5, 780., 693.25, 600.],
            &[600., 523.125, 300.],
            &[300., 217.75, 0.],
        ];
        let mut tag = 0;
        for (i, dates) in schedule.iter().enumerate() {
            for date in *dates {
                tag += 1;
                assert!(t.take_back_from_network(500., 92., 1., *date, tagged(tag)));
            }
            let start = 900. - i as f64 * 300.;
            for k in 0..=(300. / step) as usize {
                let date = start - k as f64 * step;
                t.step_back_to(date);
                emit(mode, &t, date);
                t.step_back_to(date);
                emit(&format!("again-{mode}"), &t, date);
            }
        }
    }

    // Replay stochastic transport with the identical active event schedule.
    let still = |time| {
        let mut t = tracer(0., 0., 2.);
        t.set_time(time);
        t
    };
    for (mode, dates) in [("same", [600., 600., 600.]), ("offset", [720., 660., 600.])] {
        let mut t = still(900.);
        let mut actual = still(dates[0]);
        for (j, d) in dates.iter().enumerate() {
            assert!(t.take_back_from_network(500., 92., 1., *d, tagged(j as u32 + 1)));
            actual.step_back_to(*d);
            assert!(actual.take_parcel(500., 92., 1., *d, tagged(j as u32 + 1)));
        }
        for date in [600., 540., 300.] {
            t.step_back_to(date);
            actual.step_back_to(date);
            emit(mode, &t, date);
            emit(&format!("actual-{mode}"), &actual, date);
            t.step_back_to(date);
            emit(&format!("again-{mode}"), &t, date);
        }
    }

    // A loop with two exchange clocks. The reference schedules each actual return first.
    fn make_net() -> NetworkTracer {
        let topology = Topology {
            up: vec![0, 1, 2],
            down: vec![1, 2, 3],
            length: vec![1., 60., 1.],
            nodes: 4,
            sea: vec![],
            pools: 0,
            link_pool: vec![],
            link_node: vec![],
        };
        let mut net = NetworkTracer::new(topology, 3600., 19, 0.);
        let data = file(
            1,
            3,
            3600,
            vec![
                pair("flow_up", 5., 5., 3),
                pair("flow_down", 5., 5., 3),
                pair("area", 10., 10., 3),
            ],
        );
        net.load_channels(&data).unwrap();
        net.set_handoff(&[0, 2]);
        net
    }
    fn start() -> MeshTracer {
        let mut m = tracer(0.5, 0., 0.);
        m.set_time(3600.);
        assert!(m.take_parcel(15., 92., 1., 3600., tagged(41)));
        m
    }
    fn snapshot(mode: &str, time: f64, m: &MeshTracer, n: &NetworkTracer) {
        let xy = m.parcel_states();
        let net = n.parcels();
        let (tag, x, y, phase) = if let Some(p) = xy.first() {
            (m.parcel_visits()[0].tag, p.0, p.1, p.2)
        } else if let Some(c) = net.0.first() {
            let tag = n.visits().find(|v| v.1).map_or(0, |v| v.0.tag);
            (tag, net.1[0] as f64 * 60., 0., *c as i64)
        } else {
            (0, 0., 0., -99)
        };
        let size = xy.len() + net.0.len();
        let mass = m.mass_in_water() + n.mass_in_water();
        let received = m.balance().released;
        let sent = n.balance().released;
        println!("TRACE {mode} {time} {size} {tag} {x} {y} {phase} {mass} {received} {sent}");
    }
    let (mut m, mut n) = (start(), make_net());
    let mesh = Rc::new(RefCell::new(start()));
    let net = Rc::new(RefCell::new(make_net()));
    let mut r = Region::new();
    let mid = r.add_mesh(mesh.clone());
    let nid = r.add_network(net.clone(), false);
    r.set_edge(mid, 7, nid);
    r.add_crossing_back(mid, nid, Entry::Junction(2), 0., 92.);
    r.set_junction_out(nid, 1, mid, 200., 92.);
    for i in 0..=12 {
        let time = 3600. - i as f64 * 300.;
        n.step_back_to(time);
        for h in n.take_handed() {
            assert!(matches!(h.via, Via::Junction(1)));
            m.step_back_to(h.t);
            assert!(m.take_parcel(200., 92., h.mass, h.t, h.weathering));
        }
        m.step_back_to(time);
        for (fate, mass, w) in m.take_handed() {
            assert!(matches!(fate, MeshFate::Handoff { id: 7, .. }));
            n.take_parcel(2, mass, w);
        }
        m.forget_gone();
        n.forget_gone();
        snapshot("actual-loop", time, &m, &n);
        r.step_back_to(time);
        snapshot("loop", time, &mesh.borrow(), &net.borrow());
        r.step_back_to(time);
        snapshot("again-loop", time, &mesh.borrow(), &net.borrow());
    }
}
