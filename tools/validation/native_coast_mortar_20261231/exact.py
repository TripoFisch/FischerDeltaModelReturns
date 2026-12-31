"""A conditional exact-speed check on the isolated failed extension hour."""

from cones import solution
from lifting import Lifting, lift
from operators import face_data
from project import Rejected
from receipts import parser, sources
from turn import diagnostics, target

from audit import save, utc


def recheck(g, grids, i):
    f = face_data(g, i)
    try:
        F, delta, info = solution(g, f, i, grids, exact=True)
        q = target(g, f, i, F, 1.0, True)
        result = (
            lift(g, f, i, F, delta, grids, target_override=q) | info | diagnostics(g, f, F, delta)
        )
        result["screen"] &= bool(result["water"] and not result["forbidden"])
    except Rejected as err:
        result = {"error": str(err)}
    return result | {"at": i, "time": utc(g.clock[i])}


if __name__ == "__main__":
    a = parser().parse_args()
    a.cycle = "first"
    save(
        a.output,
        {name: recheck(g, (Lifting(g, False), Lifting(g, True)), 74) for name, g in sources(a)},
    )
