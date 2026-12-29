//! Isolated 2D Bay blocks driven by earlier solver stages at fixed time increments.
#![allow(dead_code)]
mod shallow2d;
use shallow2d::{Breach,Grid,Inflow,Scheme,Side};
use std::env;
use std::fs;
use std::io::{self,Write};

pub const G:f64=9.81;

fn main(){
    let args:Vec<String>=env::args().collect();
    let raw=fs::read_to_string(&args[1]).unwrap();
    let mut items=raw.split_whitespace().map(|v| v.parse::<f64>().unwrap());
    let nx=items.next().unwrap() as usize;
    let ny=items.next().unwrap() as usize;
    let dx=items.next().unwrap();
    let count=items.next().unwrap() as usize;
    let nt=items.next().unwrap() as usize;
    let mesh=items.by_ref().take(nx*ny).map(|v|v.is_finite().then_some(v)).collect::<Vec<_>>();
    let rough=items.by_ref().take(nx*ny).collect::<Vec<_>>();
    let scheme=match args[2].as_str(){
        "explicit"=>Scheme::Explicit,"semi"=>Scheme::SemiImplicit,_=>panic!()
    };
    let g=Grid{nx,ny,dx,bed:mesh,manning:rough,kind:vec![None;nx*ny],
        cover:vec![0.;nx*ny],vegetation:vec![],scheme};
    let mut ports=vec![];
    for j in 0..count {
        let mut b=Breach::open(j,vec![]);
        let n=items.next().unwrap() as usize;
        for _ in 0..n {
            let cell=items.next().unwrap() as usize;
            let side=match items.next().unwrap() as usize{
                0=>Side::West,1=>Side::East,2=>Side::South,3=>Side::North,_=>panic!(),
            };
            let crest=items.next().unwrap();
            b.faces.push((cell,side));
            if crest.is_finite(){b.crest.push(crest);}
        }
        assert!(b.crest.is_empty()||b.crest.len()==n);
        ports.push(b);
    }
    let z=items.collect::<Vec<_>>();
    assert_eq!(z.len(),count*(nt+1));
    let cells=g.bed.iter().enumerate().filter_map(|(i,b)|b.map(|v|(i,v))).collect::<Vec<_>>();
    let level=z[..count].iter().copied().fold(f64::INFINITY,f64::min);
    let mut w=g.at_rest_through(level,&ports);
    let v0=g.volume(&w);
    let ratio=args[3].parse::<usize>().unwrap();
    let dt=300./ratio as f64;
    let mut mass:f64=0.;
    let mut total:f64=0.;
    let mut error:f64=0.;
    let mut speed:f64=0.;
    let mut floor:f64=0.;
    let mut peak:f64=0.;
    let mut parts=0;
    let mut writer=io::BufWriter::new(io::stdout().lock());
    for i in 0..nt {
        let mut q=vec![0.;count];
        let at=|j:usize,k:usize|{
            let a=z[i*count+j];
            let b=z[(i+1)*count+j];
            if k==0{a}else if k==ratio{b}else{a+(b-a)*k as f64/ratio as f64}
        };
        for k in 0..ratio {
            let levels=(0..count).map(|j|Inflow::Level(at(j,k),at(j,k+1))).collect::<Vec<_>>();
            let result=g.advance(&mut w,dt,&ports,&levels,(0.,0.));
            parts+=result.substeps;
            for (v,flux) in q.iter_mut().zip(result.mean) {
                *v+=flux/ratio as f64;
                mass+=dt*flux;
                total+=dt*flux.abs();
            }
            for v in w.u.iter().chain(&w.v) {
                assert!(v.is_finite() && v.abs()<30.);
                speed=speed.max(v.abs());
            }
            for &(cell,bed) in &cells {
                let h=w.eta[cell]-bed;
                assert!(h.is_finite() && (-1.0e-8..30.).contains(&h));
                floor=floor.min(h);
                peak=peak.max(h);
            }
            error=error.max((g.volume(&w)-v0-mass).abs());
        }
        let fields=[v0,g.volume(&w),mass,total,error,speed,floor,peak,parts as f64];
        for x in fields.iter().chain(&q){
            writer.write_all(&x.to_le_bytes()).unwrap();
        }
        for &(cell,bed) in &cells {
            writer.write_all(&(w.eta[cell]-bed).to_le_bytes()).unwrap();
        }
    }
}
