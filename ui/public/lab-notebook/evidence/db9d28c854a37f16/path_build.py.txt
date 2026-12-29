"""Make the two momentum paths agree. Leave the original crate unchanged."""

from pathlib import Path
import shutil


def prepare():
    dst = Path("build/inertia")
    dst.mkdir(exist_ok=False)
    for name in ("Cargo.toml", "Cargo.lock"):
        shutil.copyfile(Path("build/valve") / name, dst / name)
    shutil.copytree("build/valve/crates", dst / "crates")
    rs = dst / "crates/fdmr-math/src/saint_venant/mod.rs"
    original = rs.read_text()
    old = "let f2 = (qa + qb - qo[j] - qo[j + 1]) / (2.0 * dt)"
    derivative = ", 1.0 / (2.0 * dt) + theta * dm_dq"
    assert original.count(old) == 2 and original.count(derivative) == 4
    extra = """
// In a fresh process for every geometry. The index is local to one network.
// Ratio of the hydraulic acceleration path to the length used in continuity.
fn acceleration_path(channel: usize) -> f64 {
    static FACTORS: std::sync::OnceLock<Vec<f64>> = std::sync::OnceLock::new();
    let values = FACTORS.get_or_init(|| {
        std::env::var("RESEARCH_LENGTH_RATIOS").unwrap().split(',')
            .map(|s| s.parse::<f64>().unwrap())
            .inspect(|r| assert!(r.is_finite() && *r > 0.)).collect()
    });
    values[channel]
}
"""
    change = "let path = acceleration_path(ci);\n            " + old.replace(
        "= (", "= path * ("
    )
    source = original.replace(old, change)
    source = source.replace(derivative, derivative.replace("1.0 /", "path /"))
    rs.write_text(source + extra)


if __name__ == "__main__":
    prepare()
