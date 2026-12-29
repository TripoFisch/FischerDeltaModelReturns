//! Private laboratory harness. Compile beside an unmodified copy of shallow2d.rs.
#![allow(dead_code)]
mod shallow2d;
use shallow2d::{Breach,Grid,Inflow,Scheme,Side,Water};
use std::collections::VecDeque;
use std::env;
use std::fs;

pub const G: f64 = 9.81;

#[derive(Clone,Copy)]
struct Snapshot {
    inlet: f64,
    main: f64,
    side: f64,
    reverse: f64,
    level: f64,
    peak: f64,
}

fn read(path: &str, method: &str, by_face: bool) -> (Grid,Vec<Breach>,f64,f64,usize) {
    let raw=fs::read_to_string(path).unwrap();
    let mut data=raw.split_whitespace().map(|t|t.parse::<f64>().unwrap());
    let nx=data.next().unwrap() as usize;
    let ny=data.next().unwrap() as usize;
    let dx=data.next().unwrap();
    let q=data.next().unwrap();
    let tail=data.next().unwrap();
    let n=data.next().unwrap();
    let cut=(1.0/dx).round() as usize;
    let bed: Vec<_>=data.map(|z| z.is_finite().then_some(z)).collect();
    assert_eq!(bed.len(),nx*ny);
    let inlet=Breach::open(0,(0..ny).filter(|j| bed[j*nx].is_some())
                                  .map(|j|(j*nx,Side::West)).collect());
    let mut ends=vec![inlet];
    if by_face {
        for j in 0..ny {
            ends.push(Breach::open(j+1,vec![((j+1)*nx-1,Side::East)]));
        }
    } else {
        for rows in [cut..ny,0..cut] {
            ends.push(Breach::open(ends.len(),rows.map(|j|((j+1)*nx-1,Side::East)).collect()));
        }
    }
    let scheme=match method {
        "semi" => Scheme::SemiImplicit, "explicit" => Scheme::Explicit, _=>panic!(),
    };
    (Grid{nx,ny,dx,bed,manning:vec![n;nx*ny],kind:vec![None;nx*ny],
          cover:vec![0.;nx*ny],vegetation:vec![],scheme}, ends,q,tail,cut)
}

fn report(rows:&VecDeque<Snapshot>, sec:usize, steps:usize, closure:f64,
          depth:f64, drift:f64, throughput:f64) {
    let avg=|f:fn(Snapshot)->f64|rows.iter().copied().map(f).sum::<f64>()/rows.len() as f64;
    let high=|f:fn(Snapshot)->f64|rows.iter().copied().map(f).fold(f64::NEG_INFINITY,f64::max);
    let low=|f:fn(Snapshot)->f64|rows.iter().copied().map(f).fold(f64::INFINITY,f64::min);
    let fraction=|z:Snapshot|if z.main+z.side>0. {z.side/(z.main+z.side)}else{0.};
    println!("{} {} {} {} {} {} {} {} {} {} {} {} {} {} {}",sec,steps,avg(|z|z.inlet),
        avg(|z|z.main),avg(|z|z.side),avg(|z|z.reverse),avg(|z|z.level),
        high(|z|z.level)-low(|z|z.level),high(fraction)-low(fraction),high(|z|z.peak),
        closure,depth,drift,throughput, low(|z|z.main+z.side));
}

fn main(){
    let args:Vec<_>=env::args().collect();
    let mode=args[3].as_str();
    let by_face=mode.ends_with("face");
    let (g,ports,q,h,cut)=read(&args[1],&args[2],by_face);
    let ts=args[4].parse::<usize>().unwrap();
    let dt=1./ts as f64;
    let duration=args[5].parse::<usize>().unwrap();
    let theta=if mode.starts_with("weighted"){0.7}else{1.};
    let mut w=g.at_rest(h);
    let initial=w.clone();
    let v0=g.volume(&w);
    let cross:Vec<usize>=(0..g.bed.len()).filter(|i|g.bed[*i].is_some()&&
                      (20..40).contains(&(i%g.nx))).collect();
    let mut head=vec![Inflow::Level(h,h);ports.len()];
    let mut old=vec![0.;ports.len()];
    let mut closure:f64=0.;
    let mut drift:f64=0.;
    let mut depth:f64=h;
    let mut passed:f64=0.;
    let mut traffic:f64=0.;
    let mut history=VecDeque::new();
    let mut steps=0;
    for sec in 1..=duration {
        let mut a=Snapshot{inlet:0.,main:0.,side:0.,reverse:0.,peak:0.,level:0.};
        for k in 1..=ts {
            let time=(sec-1) as f64+k as f64*dt;
            let flux=q*(time/30.).min(1.);
            head[0]=Inflow::Flux(flux);
            let result=if mode.starts_with("direct"){
                g.advance(&mut w,dt,&ports,&head,(0.,0.))
            }else{
                let mut guess=w.clone();
                let seed=g.advance(&mut guess,dt,&ports,&head,(0.,0.));
                let mut fixed=vec![Inflow::Flux(flux);ports.len()];
                for j in 1..ports.len() {
                    fixed[j]=Inflow::FluxAt(theta*seed.mean[j]+(1.-theta)*old[j],h);
                    old[j]=seed.mean[j];
                }
                g.advance(&mut w,dt,&ports,&fixed,(0.,0.))
            };
            steps+=result.substeps;
            passed+=dt*result.mean.iter().sum::<f64>();
            traffic+=dt*result.mean.iter().map(|z|z.abs()).sum::<f64>();
            a.inlet+=dt*result.mean[0];
            for j in 0..g.ny {
                let x=result.faces[j*(g.nx+1)+g.nx];
                if j<cut{ a.side+=x; } else { a.main+=x; }
                a.reverse+=(-x).max(0.);
            }
            closure=closure.max((g.volume(&w)-v0-passed).abs());
            for (i,b) in g.bed.iter().enumerate(){
                if let Some(z)=*b{
                    assert!(w.eta[i].is_finite());
                    depth=depth.min(w.eta[i]-z);
                    drift=drift.max((w.eta[i]-initial.eta[i]).abs());
                }
            }
            for &v in w.u.iter().chain(&w.v){
                assert!(v.is_finite()&&v.abs()<10.);
                a.peak=a.peak.max(v.abs());
            }
        }
        a.level=cross.iter().map(|&i|w.eta[i]).sum::<f64>()/cross.len() as f64;
        history.push_back(a);
        if history.len()>20{history.pop_front();}
        if [120,240,480,720,960].contains(&sec)||sec==duration{
            report(&history,sec,steps,closure,depth,drift,traffic);
        }
    }
}
