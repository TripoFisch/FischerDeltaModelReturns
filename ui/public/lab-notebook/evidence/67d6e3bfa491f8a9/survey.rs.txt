//! Check known entries after a binary day-file round trip.
#[allow(dead_code)]
mod series;
use fdmr_format::{Encoding, Field, FieldFile};
use series::Series;
const N: usize = 48;
const DAY: usize = 96;
const FIELDS: [&str; 3] = ["temperature", "ssc", "ec"];

fn expected(field: usize, step: usize, node: usize) -> Option<f64> {
    if step / DAY == field + 1 {
        return None;
    }
    if (step * 17 + node * 5 + field * 3) % 11 == 0 {
        return Some(f64::NAN);
    }
    Some((field * 10000 + node * 100 + step) as f64 / 16.)
}

fn same(a: Option<f64>, b: Option<f64>) -> bool {
    match (a, b) {
        (Some(x), Some(y)) => x == y || (x.is_nan() && y.is_nan()),
        (None, None) => true,
        _ => false,
    }
}

fn main() {
    let mut s = Series::default();
    for day in 0..4 {
        let mut fields = Vec::new();
        for (f, name) in FIELDS.iter().enumerate() {
            if day == f + 1 {
                continue;
            }
            let mut v = Vec::new();
            for i in 0..DAY {
                for n in 0..N {
                    v.push(expected(f, day * DAY + i, n).unwrap() as f32);
                }
            }
            fields.push(Field {
                name: (*name).into(),
                unit: ["C", "mg/L", "uS/cm"][f].into(),
                encoding: Encoding::F32,
                values: v,
            });
        }
        let file = FieldFile {
            reach: "clock".into(),
            dims: 1,
            elements: N as u32,
            layers: 1,
            steps: DAY as u32,
            t0: day as i64 * 86400,
            step_s: 900,
            fields,
        };
        let mut binary = Vec::new();
        file.write_to(&mut binary).unwrap();
        s.load_day(&binary, &[], N).unwrap();
    }
    println!("field case targets wrong_scalar wrong_array wrong_triangle");
    for (f, name) in FIELDS.iter().enumerate() {
        let mut scores = [[0; 4]; 4];
        for i in 0..4 * DAY {
            for half in 0..2 {
                if half == 1 && i + 1 == 4 * DAY {
                    continue;
                }
                let t = i as f64 * 900. + half as f64 * 450.;
                let a = s.at(t, name);
                for n in (0..N).step_by(3) {
                    let b = s.values_at_nodes(t, [*name], [n, n + 1, n + 2]);
                    for j in 0..3 {
                        let x = expected(f, i, n + j);
                        let (row, y) = if half == 1 {
                            (
                                3,
                                x.zip(expected(f, i + 1, n + j)).map(|(l, r)| 0.5 * (l + r)),
                            )
                        } else {
                            (
                                match x {
                                    None => 2,
                                    Some(v) if v.is_nan() => 1,
                                    Some(_) => 0,
                                },
                                x,
                            )
                        };
                        scores[row][0] += 1;
                        for (k, val) in [
                            s.value(t, name, n + j),
                            a.as_ref().map(|v| v[n + j]),
                            b.map(|v| v[0][j]),
                        ]
                        .into_iter()
                        .enumerate()
                        {
                            scores[row][k + 1] += i32::from(!same(val, y));
                        }
                    }
                }
            }
        }
        for (kind, r) in ["finite", "missing", "absent", "between"]
            .iter()
            .zip(scores)
        {
            println!("{name} {kind} {} {} {} {}", r[0], r[1], r[2], r[3]);
        }
    }
}
