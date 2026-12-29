// Run a second native channel tracer on exactly the same receiving clock.
// It exposes the solver's returned event timestamp independently of the next
// regional observation of the mesh.
let mut hand = -1.0;
if entered > 0.0 {
    let mut monitor = self.branch(b, through);
    monitor.set_time(self.time(entered));
    if self.back {
        monitor.step_back_to(self.time(entered));
    }
    if self.mode == "junction" {
        monitor.take_parcel(self.start + 1, 1., Weathering::default());
    } else {
        monitor.take_parcel_at_cut(self.start, 1., Weathering::default());
    }
    let mut when = entered;
    while when < limit {
        when = (when + self.dt.abs()).min(limit);
        if self.back {
            monitor.step_back_to(self.time(when));
        } else {
            monitor.step_to(self.time(when));
        }
        let out = monitor.take_handed();
        if !out.is_empty() {
            assert_eq!(out.len(), 1);
            hand = self.time(out[0].t);
            break;
        }
    }
}
print!("{} {} {} ", hand, returned.0, returned.1);
