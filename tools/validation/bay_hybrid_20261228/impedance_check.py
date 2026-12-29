"""Report circulation, signed volume and QUAL margins in the same direction."""

from impedance import ALL
from common_screen import screen, pair, read, save, HERE
from signed_transport import net_volume


def run():
    names = ["loop" + key for key in ALL]
    d = screen("waterimpedance", names, None, True)
    results = net_volume(["loopzero", *names])
    save("impedance-signed.json", results)
    out = {}
    for name in names:
        better = sum(
            abs(r["310"][name]["error_m3"]) <= abs(r["310"]["loopzero"]["error_m3"])
            for r in results.values()
        )
        flow = d[name]["flow"]["310"]["rmse"]
        logs = [read(HERE / (c + "-" + name + ".json")) for c in pair.CASES]
        work = max(l["head_work"] for l in logs)
        audit = d[name]
        ok = all(audit[k] for k in ("safe", "competitor", "water"))
        out[name] = dict(
            volume=better,
            rmse=flow,
            highest_work=work,
            passed=bool(ok and better >= 4 and flow[1] < flow[0] and work <= 0),
        )
        print(name, better, round(flow[1], 2), round(work, 1), out[name]["passed"])
    save("impedance-results.json", out)


if __name__ == "__main__":
    run()
