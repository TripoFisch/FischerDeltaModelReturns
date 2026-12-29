"""Patch only an isolated copy of the verified minimum-direction build."""

from pathlib import Path
import shutil


def make():
    original = Path("build/valve")
    d = Path("build/pressure")
    d.mkdir(exist_ok=False)
    for f in ("Cargo.lock", "Cargo.toml"):
        shutil.copyfile(original / f, d / f)
    shutil.copytree(original / "crates", d / "crates")
    rs = d / "crates/fdmr-math/src/saint_venant/mod.rs"
    src = rs.read_text()
    assert src.count("momentum(") == 5
    src = src.replace("momentum(", "momentum(ci, ").replace(
        "fn momentum(ci, ", "fn momentum(ci: usize, "
    )
    mark = "let advection = (qb * qb / b.area - qa * qa / a.area) / dx;"
    assert src.count(mark) == 1
    pre = """
    let mode = pressure_mode(ci);
    let advection = if mode == 0 { advection } else {
        let s = storage(a.area, b.area, m.map(|p| p.area));
        advection + force_change(mode, a.area,b.area,s,qa,qb,za,zb,
                                 a.width,b.width,0.,0.)[0] / dx
    };"""
    src = src.replace(mark, mark + pre)
    mark = "            mat.add(row2, cqa, 1.0 / (2.0 * dt)"
    assert src.count(mark) == 2
    jac = """            let mode = pressure_mode(ci);
            if mode != 0 {
                let grad = force_change(mode,a.area,b.area,s_new,qa,qb,za,zb,
                                        a.width,b.width,ds_dza,ds_dzb);
                for (col, v) in [cqa,cza,cqb,czb].into_iter().zip(&grad[1..]) {
                    mat.add(row2,col,theta * v / dx);
                }
            }
"""
    rs.write_text(
        src.replace(mark, jac + mark)
        + "\n"
        + Path(__file__).with_name("pressure_kernel.rs").read_text()
    )


if __name__ == "__main__":
    make()
