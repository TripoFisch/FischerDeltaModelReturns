//! Day-file gaps must not become artificial exchange or hide a later observation.

use super::tests::{file, with_pool};
use super::{NetworkTracer, Series, Weathering};

fn nodes(start: i64, pool_rate: f32, link_rate: f32, quality: &str) -> Vec<u8> {
    let mut fields = vec![
        ("export", [0.0, link_rate, pool_rate].repeat(2)),
        ("inflow", [0.0, 0.0, pool_rate + link_rate].repeat(2)),
        ("withdrawal", vec![0.0; 6]),
        ("volume", [f32::NAN, f32::NAN, 60.0].repeat(2)),
    ];
    fields.push((
        quality,
        vec![f32::NAN, f32::NAN, 8.0, f32::NAN, f32::NAN, 12.0],
    ));
    file(start, 2, 3, fields)
}

// A perfectly mixed 60 m³ pool at 1 m³/s, either directly exported or
// leaving over a link to a junction with an export of the same size.
fn trial(next_nodes: i64, next_links: i64, link: bool) -> NetworkTracer {
    let mut t = with_pool(100_000.0, 0.0);
    t.nodes = Series::default();
    t.links = Series::default();
    let (direct, linked) = if link { (0.0, 1.0) } else { (1.0, 0.0) };
    for time in [0, next_nodes] {
        t.load_nodes(&nodes(
            time,
            direct,
            linked,
            if time == 0 { "ec" } else { "temperature" },
        ))
        .unwrap();
    }
    for time in [0, next_links] {
        t.load_links(&file(time, 2, 1, vec![("flow", vec![linked; 2])]))
            .unwrap();
    }
    t
}

fn remaining(mut t: NetworkTracer, start: f64, end: f64) -> f64 {
    t.set_time(start);
    for _ in 0..4096 {
        t.take_parcel_at(2, 1.0 / 4096.0, Weathering::default());
    }
    if end < start {
        t.step_back_to(end);
    } else {
        t.step_to(end);
    }
    t.mass_in_water()
}

#[test]
fn covered_join_retains_the_mixed_pool_law() {
    for link in [false, true] {
        let kept = remaining(trial(1800, 1800, link), 900.0, 960.0);
        eprintln!("continuous link={link} retained={kept}");
        assert!((kept - (-1.0_f64).exp()).abs() < 0.025);
    }
}

#[test]
fn gap_in_nodes_cannot_export_water() {
    let kept = remaining(trial(2700, 1800, false), 900.0, 960.0);
    eprintln!("node gap retained={kept}");
    assert_eq!(kept, 1.0);
}

#[test]
fn backward_gap_cannot_assign_an_external_source() {
    let kept = remaining(trial(2700, 1800, false), 2700.0, 2640.0);
    eprintln!("reverse gap retained={kept}");
    assert_eq!(kept, 1.0);
}

#[test]
fn gap_in_link_does_not_let_a_parcel_cross() {
    let kept = remaining(trial(1800, 2700, true), 900.0, 960.0);
    eprintln!("link gap retained={kept}");
    assert_eq!(kept, 1.0);
}

#[test]
fn unsupported_pool_time_does_not_gain_a_previous_export() {
    let mut t = trial(2700, 1800, false);
    t.set_time(2250.0);
    assert_eq!(t.pool_field("volume").len(), 0);
    let now = t.conditions(t.time).unwrap();
    eprintln!("stale pool export={}", now.export[2]);
    assert_eq!(now.export[2], 0.0);
    assert_eq!(now.pool_volume[0], 0.0);
    assert_eq!(now.link_flow[0], 0.0);
}

#[test]
fn partial_move_into_gap_keeps_only_the_covered_seconds() {
    // A 60 s move contains 40 s of real support and 20 s without it.
    let stopped = remaining(trial(2700, 1800, false), 860.0, 900.0);
    let crossing = remaining(trial(2700, 1800, false), 860.0, 920.0);
    eprintln!("partial stopped={stopped} crossing={crossing}");
    assert_eq!(crossing, stopped);
}

#[test]
fn partial_move_out_of_gap_resumes_immediately() {
    let resumed = remaining(trial(2700, 1800, false), 2700.0, 2740.0);
    let crossing = remaining(trial(2700, 1800, false), 2680.0, 2740.0);
    eprintln!("resumed={resumed} crossing={crossing}");
    assert_eq!(crossing, resumed);
}

#[test]
fn supported_channel_fields_follow_the_current_day() {
    let mut t = trial(1800, 1800, false);
    t.load_quality(&file(0, 2, 1, vec![("temperature", vec![20.0; 2])]))
        .unwrap();
    t.load_quality(&file(1800, 2, 1, vec![("ssc", vec![16.0, 20.0])]))
        .unwrap();
    t.set_pool_areas(&[]);
    t.set_time(1800.0);
    t.seed_flow_particles(20);
    assert_eq!(t.particles().0, vec![0; 20]);
    let before = t.particle_values("ssc");
    t.set_time(2250.0);
    let middle = t.particle_values("ssc");
    t.forget_before(1800.0, true);
    t.set_time(1800.0);
    let after = t.particle_values("ssc");
    eprintln!(
        "channel snapshot before={} middle={} after={}",
        before[0], middle[0], after[0]
    );
    assert_eq!(before, vec![16.0; 20]);
    assert_eq!(middle, vec![18.0; 20]);
    assert_eq!(before, after);
}

#[test]
fn supported_pool_field_survives_a_change_in_day_layout() {
    let mut t = trial(1800, 1800, false);
    t.set_time(2250.0);
    t.seed_flow_particles(128);
    let (elements, _) = t.particles();
    let pick = elements.iter().position(|&i| i == 1).unwrap();
    let first = t.particle_values("temperature")[pick];
    assert_eq!(t.pool_field("temperature"), vec![10.0]);
    t.forget_before(1800.0, true);
    let second = t.particle_values("temperature")[pick];
    eprintln!("pool snapshot before={first} after={second}");
    assert_eq!(first, 10.0);
    assert_eq!(first, second);
}

#[test]
fn missing_reading_must_not_fall_back_to_hydraulics() {
    let mut t = trial(1800, 1800, false);
    t.load_quality(&file(0, 2, 1, vec![("area", vec![7.0, f32::NAN])]))
        .unwrap();
    t.set_pool_areas(&[]);
    t.seed_flow_particles(8);
    assert_eq!(t.particle_values("area"), vec![7.0; 8]);
    t.set_time(450.0);
    assert!(t.particle_values("area").iter().all(|v| v.is_nan()));
    t.set_time(900.0);
    assert!(t.particle_values("area").iter().all(|v| v.is_nan()));
}
#[test]
fn boundary_times_are_support_limits_in_both_directions() {
    let t = trial(2700, 1800, false);
    for (from, to, end) in [
        (0.0, 3000.0, 900.0),
        (3000.0, 0.0, 2700.0),
        (900.0, 2700.0, 2700.0),
        (2700.0, 900.0, 900.0),
        (900.0, 1200.0, 1200.0),
        (900.0, 0.0, 0.0),
        (3500.0, 4000.0, 3600.0),
        (4000.0, 3500.0, 3600.0),
        (-30.0, 30.0, 0.0),
        (30.0, -30.0, 0.0),
        (4500.0, 4400.0, 4400.0),
    ] {
        assert_eq!(t.nodes.stop_at_gap(from, to), end);
    }
    assert_eq!(t.links.stop_at_gap(0.0, 2700.0), 2700.0);
    assert_eq!(t.links.stop_at_gap(2700.0, 0.0), 0.0);
}

#[test]
fn a_backward_overlap_uses_only_the_supported_seconds() {
    let kept = remaining(trial(2700, 1800, false), 2740.0, 2700.0);
    assert_eq!(remaining(trial(2700, 1800, false), 2740.0, 2680.0), kept);
    assert_eq!(remaining(trial(2700, 1800, false), 920.0, 860.0), kept);
}

#[test]
fn fully_covered_steps_do_not_change_due_to_epoch_roundoff() {
    let mut t = trial(1800, 1800, true);
    t.set_time(1799.97);
    for delta in [-0.02, 0.05, 59.435] {
        assert_eq!(t.pool_step(delta).to_bits(), delta.to_bits());
    }
}

#[test]
fn a_missing_link_does_not_block_a_recorded_direct_withdrawal() {
    let direct = remaining(trial(1800, 1800, false), 900.0, 960.0);
    let unlinked = remaining(trial(1800, 2700, false), 900.0, 960.0);
    assert_eq!(direct, unlinked);
}

#[test]
fn day_specific_channel_fallback_keeps_valid_hydraulic_rows() {
    let mut t = trial(1800, 1800, false);
    t.load_quality(&file(0, 2, 1, vec![("area", vec![8.0, 12.0])]))
        .unwrap();
    t.load_quality(&file(1800, 2, 1, vec![("ssc", vec![16.0, 20.0])]))
        .unwrap();
    t.set_time(1800.0);
    t.set_pool_areas(&[]);
    t.seed_flow_particles(8);
    assert_eq!(t.particle_values("area"), vec![10.0; 8]);
}

#[test]
fn quality_gap_cannot_display_a_stale_sediment_value() {
    let mut t = trial(1800, 1800, false);
    t.load_quality(&file(0, 2, 1, vec![("ssc", vec![5.0; 2])]))
        .unwrap();
    t.load_quality(&file(2700, 2, 1, vec![("ssc", vec![25.0; 2])]))
        .unwrap();
    t.set_pool_areas(&[]);
    t.seed_flow_particles(8);
    for clock in [1350.0, 2250.0] {
        t.set_time(clock);
        let v = t.particle_values("ssc");
        eprintln!("unsupported sediment t={clock} value={}", v[0]);
        assert!(v.iter().all(|x| x.is_nan()));
    }
    t.set_time(2700.0);
    assert_eq!(t.particle_values("ssc"), vec![25.0; 8]);
}

#[test]
fn fields_are_available_on_each_side_of_a_pool_gap() {
    let mut t = trial(2700, 1800, false);
    t.set_time(900.0);
    assert_eq!(t.pool_field("ec"), vec![12.0]);
    t.set_time(1350.0);
    assert_eq!(t.pool_field("ec"), [] as [f64; 0]);
    t.set_time(2700.0);
    assert_eq!(t.pool_field("temperature"), vec![8.0]);
}

#[test]
fn a_missing_pool_interval_does_not_freeze_independent_channel_motion() {
    let mut t = trial(2700, 1800, false);
    t.channels = Series::default();
    t.load_channels(&file(
        0,
        4,
        1,
        vec![
            ("flow_up", vec![10.0; 4]),
            ("flow_down", vec![10.0; 4]),
            ("area", vec![10.0; 4]),
        ],
    ))
    .unwrap();
    t.set_time(900.0);
    t.add_release(super::NetRelease {
        at: super::Place::Channel(0, 50.0),
        start: 900.0,
        duration: 0.0,
        mass: 1.0,
        weathering: Weathering::default(),
        parcels: 1,
    });
    t.step_to(960.0);
    assert_eq!(t.parcels[0].place, super::Place::Channel(0, 110.0));
}
