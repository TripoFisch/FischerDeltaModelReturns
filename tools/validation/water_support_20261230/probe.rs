// This file is assembled with the unmodified PoolWater implementation from
// pools.rs and the new PoolBanks module by run_probe.py. No field model input.
use std::{
    collections::HashMap,
    io::{Read, Write},
};
mod banks;

struct Rng(u64);
impl Rng {
    fn uniform(&mut self) -> f64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        ((x >> 11) as f64 + 0.5) / 9_007_199_254_740_992.
    }
    fn normal(&mut self) -> (f64, f64) {
        let m = (-2. * self.uniform().ln()).sqrt();
        let (s, c) = (self.uniform() * std::f64::consts::TAU).sin_cos();
        (c * m, s * m)
    }
}

fn main() {
    let mut bytes = Vec::new();
    std::io::stdin().read_to_end(&mut bytes).unwrap();
    let mut numbers = bytes
        .as_chunks::<8>()
        .0
        .iter()
        .map(|n| f64::from_le_bytes(*n));
    let count = numbers.next().unwrap() as usize;
    let edges: Vec<[f64; 4]> = (0..count)
        .map(|_| std::array::from_fn(|_| numbers.next().unwrap()))
        .collect();
    let banks = banks::PoolBanks::new(&edges).unwrap();
    let mut output = std::io::BufWriter::new(std::io::stdout());
    let mut rng = Rng(773316326456799);
    while let Some(len) = numbers.next() {
        let points: Vec<_> = (0..len as usize)
            .map(|_| (numbers.next().unwrap(), numbers.next().unwrap()))
            .collect();
        let Some(pool) = PoolWater::new(&points, 1.1) else {
            continue;
        };
        let scale = (2. * pool.mixing * 60.).sqrt();
        for &xy in &pool.pts {
            let mut pos = [xy; 2];
            for _ in 0..60 {
                let (dx, dy) = rng.normal();
                let mut status = 0u8;
                for (k, p) in pos.iter_mut().enumerate() {
                    let (x, y) = (p.0 + dx * scale, p.1 + dy * scale);
                    if pool.on_water(x, y) {
                        let clear = banks.clear(pool.lonlat(p.0, p.1), pool.lonlat(x, y));
                        if !clear {
                            status |= 1 << (k + 2);
                        }
                        if k == 0 || clear {
                            *p = (x, y);
                            status |= 1 << k;
                        }
                    }
                    let (u, v) = pool.lonlat(p.0, p.1);
                    output.write_all(&u.to_le_bytes()).unwrap();
                    output.write_all(&v.to_le_bytes()).unwrap();
                }
                output.write_all(&[status]).unwrap();
            }
        }
    }
}
