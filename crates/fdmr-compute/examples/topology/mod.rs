//! The plain text layout of a network reach that the network examples read
//! (`delta_release`, `delta_pulse`), written from its geometry by
//! `tools/network_topology.py` to keep the engine free of a JSON reader:
//!
//! ```text
//! channels <n>            then n lines: up down length_m
//! nodes <n>
//! sea <i> ...
//! pools <n>
//! links <n>               then n lines: pool node
//! ```

use fdmr_compute::network::Topology;

fn numbers<T: std::str::FromStr>(line: &str, skip: usize) -> Vec<T>
where
    T::Err: std::fmt::Debug,
{
    line.split_whitespace()
        .skip(skip)
        .map(|x| x.parse().unwrap())
        .collect()
}

/// The count on a `<key> <n>` line.
fn count(lines: &mut std::str::Lines, key: &str) -> usize {
    let l = lines.next().unwrap();
    assert!(l.starts_with(key), "expected {key}, got {l}");
    numbers(l, 1)[0]
}

pub fn parse(text: &str) -> Topology {
    let mut lines = text.lines();
    let n = count(&mut lines, "channels");
    let (mut up, mut down, mut length) = (Vec::new(), Vec::new(), Vec::new());
    for _ in 0..n {
        let w: Vec<&str> = lines.next().unwrap().split_whitespace().collect();
        up.push(w[0].parse().unwrap());
        down.push(w[1].parse().unwrap());
        length.push(w[2].parse().unwrap());
    }
    let nodes = count(&mut lines, "nodes");
    let sea = numbers(lines.next().unwrap(), 1);
    let pools = count(&mut lines, "pools");
    let nl = count(&mut lines, "links");
    let links: Vec<Vec<usize>> = (0..nl).map(|_| numbers(lines.next().unwrap(), 0)).collect();
    Topology {
        up,
        down,
        length,
        nodes,
        sea,
        pools,
        link_pool: links.iter().map(|v| v[0]).collect(),
        link_node: links.iter().map(|v| v[1]).collect(),
    }
}
