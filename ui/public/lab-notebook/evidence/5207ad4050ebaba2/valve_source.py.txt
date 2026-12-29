"""Isolated experiment. Only change the ungated one-direction residual."""

from pathlib import Path
from clock_source import build


def configure():
    dst = Path("build/valve")
    build(Path("src"), dst)
    path = dst / "crates/fdmr-math/src/saint_venant/mod.rs"
    text = path.read_text()
    mark = "            let into = if q == 0.0 { dh > 0.0 } else { q > 0.0 };"
    assert text.count(mark) == 1
    use = """            if (o.coef_in > 0.) != (o.coef_out > 0.) {
                if let Ok(method)=std::env::var("DELTA_RESEARCH_VALVE") {
                    let s=if o.coef_in>0. {1.0} else {-1.0};
                    let c=o.coef_in.max(o.coef_out);
                    let (res, dq, dz)=valve_row(q,dh,s,c,&method);
                    out.residual.push(res);
                    out.d_own.push((e,e,dq));
                    out.d_own.push((e,0,dz));
                    out.d_node.push((e,o.node,-dz));
                    continue;
                }
            }
"""
    path.write_text(
        text.replace(mark, use + mark)
        + "\n"
        + Path(__file__).with_name("valve_row.rs").read_text()
    )


if __name__ == "__main__":
    configure()
