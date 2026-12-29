//! Private raster shortest paths. Distances in physical metres.
//! Dry cells, including diagonal bank corners, are forbidden.
use std::cmp::Ordering;
use std::collections::BinaryHeap;
use std::io::{Read, Write};

#[derive(Clone, Copy)]
struct At(f64, usize);
impl Ord for At {
    fn cmp(&self, o: &Self) -> Ordering {
        o.0.total_cmp(&self.0).then_with(|| o.1.cmp(&self.1))
    }
}
impl PartialOrd for At {
    fn partial_cmp(&self, o: &Self) -> Option<Ordering> {
        Some(self.cmp(o))
    }
}
impl PartialEq for At {
    fn eq(&self, o: &Self) -> bool {
        self.cmp(o).is_eq()
    }
}
impl Eq for At {}

fn paths(
    wet: &[f32],
    w: usize,
    dx: f64,
    b: f64,
    points: &[usize],
    assign: bool,
) -> (Vec<f64>, Vec<usize>) {
    let mut src = vec![usize::MAX; wet.len()];
    let mut dist = vec![f64::INFINITY; wet.len()];
    let mut queue = BinaryHeap::new();
    for &v in points {
        assert!(wet[v] > 0.);
        dist[v] = 0.;
        src[v] = v;
        queue.push(At(0., v));
    }
    let width = w as isize;
    let penalty = |i: usize| 1. + b * (12. / (wet[i] as f64 + 4.)).powi(2);
    while let Some(At(d, i)) = queue.pop() {
        if d > dist[i] {
            continue;
        }
        assert!(i > w && i + w + 1 < wet.len() && i % w > 0 && i % w < w - 1);
        let k = i as isize;
        for v in [-width, 0, width] {
            for h in [-1, 0, 1] {
                if (v == 0 && h == 0) || wet[(k + v) as usize] == 0. || wet[(k + h) as usize] == 0.
                {
                    continue;
                }
                let j = (k + v + h) as usize;
                if wet[j] == 0. {
                    continue;
                }
                let length = dx * if v != 0 && h != 0 { 2f64.sqrt() } else { 1. };
                let new = d + 0.5 * length * (penalty(i) + penalty(j));
                if new < dist[j] {
                    src[j] = if assign { src[i] } else { i };
                    dist[j] = new;
                    queue.push(At(new, j));
                }
            }
        }
    }
    (dist, src)
}

fn main() {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let w = args[0].parse::<usize>().unwrap();
    let dx = args[1].parse::<f64>().unwrap();
    let b = args[2].parse::<f64>().unwrap();
    let start = args[3].parse::<usize>().unwrap();
    let end = args[4].parse::<usize>().unwrap();
    let mut data = Vec::new();
    std::io::stdin().read_to_end(&mut data).unwrap();
    let wet: Vec<_> = data
        .chunks_exact(4)
        .map(|s| f32::from_le_bytes(s.try_into().unwrap()))
        .collect();
    assert!(wet.len() % w == 0);
    let (d, prev) = paths(&wet, w, dx, b, &[start], false);
    if !d[end].is_finite() {
        println!("disconnected");
        return;
    }
    let cost = d[end];
    let mut route = vec![end];
    while *route.last().unwrap() != start {
        let i = *route.last().unwrap();
        assert!(d[prev[i]] < d[i]);
        route.push(prev[i]);
    }
    drop(d);
    drop(prev);
    route.reverse();
    let (d, cells) = paths(&wet, w, dx, 0., &route, true);
    let mut count = vec![0usize; wet.len()];
    for (&v, &k) in d.iter().zip(&cells) {
        if v.is_finite() {
            count[k] += 1;
        }
    }
    let mut out = std::io::BufWriter::new(std::io::stdout());
    writeln!(out, "{} {}", cost, route.len()).unwrap();
    for i in route {
        writeln!(out, "{} {}", i, count[i]).unwrap();
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn exclude_corner() {
        let mut wet = vec![0.; 25];
        wet[6] = 1.;
        wet[12] = 1.;
        assert!(paths(&wet, 5, 2., 0., &[6], false).0[12].is_infinite());
        wet[7] = 1.;
        assert_eq!(paths(&wet, 5, 2., 0., &[6], false).0[12], 4.);
        wet[11] = 1.;
        assert_eq!(paths(&wet, 5, 2., 0., &[6], false).0[12], 2. * 2f64.sqrt());
    }
    #[test]
    fn split_fingers() {
        let mut wet = vec![0.; 25];
        for i in [6, 7, 8, 11, 13, 16, 18] {
            wet[i] = 1.;
        }
        let (d, t) = paths(&wet, 5, 1., 0., &[16, 18], true);
        assert_eq!(t[6], 16);
        assert_eq!(t[8], 18);
        assert_eq!(d[7], 3.);
    }
}
