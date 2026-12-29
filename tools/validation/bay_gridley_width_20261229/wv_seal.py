"""Retain scene links, selected pixels, upstream archive hashes and chronology."""

from gl_source import read as old

from wv_common import (
    CAP,
    GL,
    HERE,
    PLAN,
    REFERENCE,
    SCR,
    check,
    digest,
    prior,
    put,
    read,
)
from wv_tiles import selected, used


def inputs():
    d = {}
    for item in selected():
        for ext in (".npz", ".receipt"):
            path = SCR / (item["id"] + ext)
            d["SCR/" + path.name] = digest(path)
    for y in (2024, 2026):
        for ext in (".json", ".receipt"):
            path = SCR / (f"catalog-{y}" + ext)
            d["SCR/" + path.name] = digest(path)
    d["SCR/ranges.jsonl"] = digest(SCR / "ranges.jsonl")
    for k, v in REFERENCE.items():
        d["BIOCACHE/" + k + ".npz"] = v["metadata"]["sha256"]
    for k, h in old("evaluated", GL)["inputs"].items():
        folder, name = k.split("/")
        if (
            folder in ("OFRAW", "GRCACHE", "RAWST")
            and name.startswith(("2024", "2026", "branch-2024", "branch-2026"))
            and "cnrfc" not in name
        ):
            d[k] = h
    return d


def finish():
    check()
    assert used() < CAP
    for name, h in read("calibration")["files"].items():
        assert digest(HERE / name) == h
    files = {
        p.name: digest(p)
        for p in sorted(HERE.iterdir())
        if p.is_file()
        and p.suffix in (".py", ".json")
        and p.name not in ("evaluated.json", "receipts.json", "verify_final.py")
    }
    put(
        "evaluated",
        {
            "files": files,
            "host_plans": PLAN
            | {
                "anomaly-plan.md": "7ca3009a939e09cffa0c2cbcff933a8b9e2c9aad38040b25bcc69171a0b06a63",
                "banks-plan.md": "383878c7426184389ad53f4839f285680ae1aba991099bd218b2779759203880",
                "cloud-plan.md": "933f53b64f2535816baf6fc7cf0583152d2fc72659164d30bef37af4636095fb",
                "control-plan.md": "5fab8843538c37c93bdf2467fca853f2072de40c4f42bc71276a91bca21057c4",
                "fraction-plan.md": "5cb0dd85fa3cac651c652319f4b8581442e47e0ed84e6cf6f51799781b5eb21d",
                "pairing-plan.md": "fa638c2d230e1f409b1eb4157ee08a6002a867f15011530685093cceba0b860c",
                "scope-plan.md": "d1ad611fbf0beecea368f810c05933595f74f076f70dbfaa843a654a13d34ce8",
                "sensitivity-plan.md": "5baae6d9f33748a8db5deae9d3b3efc5d3e46dcb1b74c526acc9c1b0c27c4869",
                "shape-plan.md": "0a3c85747837cc1eaf74f6800927f4673bfe299040aad086f737370206826eee",
                "timing-plan.md": "8068f9edd232f68ac76978544d498c19e2436b1977b2d935ddb273864dd1b131",
            },
            "inputs": inputs(),
            "dependencies": prior(),
        },
    )


if __name__ == "__main__":
    finish()
