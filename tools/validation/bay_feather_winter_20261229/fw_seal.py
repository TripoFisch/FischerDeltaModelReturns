"""Audit the held windows and check every dependency before replay."""

from gl_source import read as legacy

from fw_source import (
    CACHE,
    GL,
    HERE,
    PLAN,
    RAW,
    STARTS,
    check,
    deps,
    digest,
    put,
    queries,
    read,
    station_dates,
)


def finish():
    check()
    records = {}
    for query in queries():
        for ext in (".bin", ".receipt"):
            k = query + ext
            records["SCR/" + k] = digest(RAW / k)
    for name in station_dates():
        records["OFRAW/" + name + ".bin"] = digest(CACHE["OFRAW"] / (name + ".bin"))
    files = {
        p.name: digest(p)
        for p in sorted(HERE.iterdir())
        if p.is_file()
        and p.suffix in (".py", ".json")
        and p.name not in ("receipts.json", "evaluated.json", "verify_final.py")
    }
    for panel in STARTS:
        for summary in read(panel).values():
            for age in ("1", "2"):
                s = summary[age]["roll"]["six"]
                score = s["original"]["scores"]
                assert (
                    score["previous"]["n"]
                    == score["smooth"]["n"]
                    == s["support"]["covered"]
                )
                assert (
                    sum(v["scores"]["smooth"]["n"] for v in s["triggers"].values())
                    == s["support"]["minimal"]["covered"]
                )
    for key, h in legacy("evaluated", GL)["inputs"].items():
        folder, name = key.split("/")
        if folder in ("OFRAW", "RAWST", "GRCACHE") and "cnrfc" not in name:
            records[key] = h
    plans = PLAN | {
        "guards-plan.md": "58112f499822e63957f5e8dd807c654d2706b3f0a8f3763d7034c337074dd3cb",
        "inventory-plan.md": "c89752f8a1eee8119b1d1439a7c59b9e44405f8ecaad944e8cb3805aef4e6da9",
        "long-plan.md": "6b4bb812231777a5e321747cca27a511ef1e3c536ffa88811597abbeee232be8",
        "motion-plan.md": "d76dacb216375cf993df619a58801df8584c120fbc51bdb2a6d11a251b99085d",
        "quiet-plan.md": "10e11998da55a85db6bae88240a9855d58504dfc60497d92a93559f53aa0e05c",
        "short-plan.md": "801d1e73281803b64a683ff548b5582743c39d627ce1d2701c1db9406750cb27",
        "signals-plan.md": "e68b79c319de50ee345ce40148732cc627f0db95dcd0e1de689979e54d1132c4",
        "waves-plan.md": "3c27e2e8ecd3cd466d86fbc8079479109f56e14671a05ff49213b28071b28313",
        "zero-plan.md": "79ea8c5219413603e17fd8b00aeab63da8120ea5decf6d75bffb54d7aaed0b5a",
    }
    put(
        "evaluated",
        {
            "files": files,
            "dependencies": deps(),
            "host_plans": plans,
            "inputs": records,
        },
    )


if __name__ == "__main__":
    finish()
