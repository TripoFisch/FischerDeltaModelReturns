//! Prescribed-discharge U-bend, using only the isolated grid kernel.
#![allow(dead_code)]
mod shallow2d;
use shallow2d::{Breach,Grid,Inflow,Scheme,Side};
use std::env;
use std::fs;

pub const G:f64=9.81;

fn main() {
    let args:Vec<String>=env::args().collect();
    let raw=fs::read_to_string(&args[1]).unwrap();
    let mut values=raw.split_whitespace().map(|v|v.parse::<f64>().unwrap());
    let nx=values.next().unwrap() as usize;
    let ny=values.next().unwrap() as usize;
    let dx=values.next().unwrap();
    let duration=values.next().unwrap() as usize;
    let hz=values.next().unwrap() as usize;
    let n=values.next().unwrap();
    let q=values.next().unwrap();
    let h=values.next().unwrap();
    let m=values.next().unwrap() as usize;
    let scheme=match args[2].as_str() {
        "explicit"=>Scheme::Explicit, "semi"=>Scheme::SemiImplicit,_=>panic!(),
    };
    let bed:Vec<_>=values.by_ref().take(nx*ny).map(|v|v.is_finite().then_some(v)).collect();
    let mut samples=vec![];
    for _ in 0..m {
        let count=values.next().unwrap() as usize;
        let mut a=vec![];
        for _ in 0..count {
            let cell=values.next().unwrap() as usize;
            let weight=values.next().unwrap();
            assert!(weight>0. && bed[cell].is_some());
            a.push((cell,weight));
        }
        samples.push(a);
    }
    assert!(values.next().is_none());
    let inlet=Breach::open(0,(nx/2..nx).filter(|i|bed[*i].is_some()).map(|i|(i,Side::South)).collect());
    let outlet=Breach::open(1,(0..nx/2).filter(|i|bed[*i].is_some()).map(|i|(i,Side::South)).collect());
    let ports=vec![inlet,outlet];
    let g=Grid{nx,ny,dx,bed,manning:vec![n;nx*ny],kind:vec![None;nx*ny],
             cover:vec![0.;nx*ny],vegetation:vec![],scheme};
    let cells:Vec<usize>=g.bed.iter().enumerate().filter_map(|(k,b)|b.map(|_|k)).collect();
    let mut w=g.at_rest(h);
    let initial=g.volume(&w);
    let dt=1./hz as f64;
    let mut parts=0;
    let mut highest=0;
    let mut mass:f64=0.;
    let mut traffic:f64=0.;
    let mut closure:f64=0.;
    let mut floor:f64=h;
    let mut max_head:f64=h;
    let mut peak:f64=0.;
    let mut error=0;
    let wet=|h:f64| h.is_finite() && h>0. && h<1.;
    for sec in 1..=duration {
        let mut entered=0.;
        let mut leaving=0.;
        let mut returned=0.;
        let mut marks=vec![[0.,1.,0.,0.,0.];m];
        for k in 1..=hz {
            let it=(sec-1)*hz+k;
            let ramp=((it as f64-0.5)*dt/30.).min(1.);
            let state=g.advance(&mut w,dt,&ports,&[Inflow::Flux(q*ramp),Inflow::Level(h,h)],(0.,0.));
            parts+=state.substeps;
            highest=highest.max(state.substeps);
            mass+=dt*(state.mean[0]+state.mean[1]);
            traffic+=dt*(state.mean[0].abs()+state.mean[1].abs());
            entered+=dt*state.mean[0];
            leaving-=dt*state.mean[1];
            returned+=dt*state.mean[1].max(0.);
            closure=closure.max((g.volume(&w)-initial-mass).abs());
            for &c in &cells {
                let eta=w.eta[c];
                floor=floor.min(eta);
                max_head=max_head.max(eta);
                if !wet(eta) {error=1;break;}
            }
            if error!=0 {break;}
            for v in w.u.iter().chain(&w.v){
                if !v.is_finite()||v.abs()>10. {error=2;break;}
                peak=peak.max(v.abs());
            }
            if error!=0 {break;}
            for (r,row) in samples.iter().zip(marks.iter_mut()){
                let mut z:f64=0.;
                let mut u:f64=0.;
                let mut v:f64=0.;
                for &(c,f) in r {
                    let face=c+c/nx;
                    z+=f*w.eta[c];
                    u+=0.5*f*(w.u[face]+w.u[face+1]);
                    v+=0.5*f*(w.v[c]+w.v[c+nx]);
                }
                row[0]+=z*dt;
                if z<row[1]{row[1]=z;}
                if z>row[2]{row[2]=z;}
                row[3]+=u*dt;
                row[4]+=v*dt;
            }
        }
        println!("{} {} {} {} {} {} {} {} {} {} {} {} {} {}",sec,parts,highest,entered,leaving,
              returned,closure,mass,traffic,floor,max_head,peak,initial,error);
        if error!=0 {break;}
        for line in marks {println!("{} {} {} {} {}",line[0],line[1],line[2],line[3],line[4]);}
    }
}
