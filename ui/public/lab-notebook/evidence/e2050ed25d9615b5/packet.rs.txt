// Use the production collision check unchanged with the browser's packed segment data.
#[path = "../../../crates/fdmr-compute/src/network/pool_banks.rs"]
mod pool_banks;
use pool_banks::PoolBanks;
use std::{env, fs};

fn main() {
    let args: Vec<_> = env::args().collect();
    let bytes = fs::read(&args[1]).unwrap();
    assert_eq!(bytes.len() % 32, 0);
    let edges: Vec<[f64; 4]> = bytes
        .chunks_exact(32)
        .map(|c| {
            std::array::from_fn(|i| f64::from_le_bytes(c[i * 8..i * 8 + 8].try_into().unwrap()))
        })
        .collect();
    let check = PoolBanks::new(&edges).unwrap();
    let steps = fs::read_to_string(&args[2]).unwrap();
    for line in steps.lines() {
        let s: Vec<f64> = line
            .split_whitespace()
            .map(|x| x.parse().unwrap())
            .collect();
        assert_eq!(s.len(), 4);
        println!("{}", check.clear((s[0], s[1]), (s[2], s[3])));
    }
}
