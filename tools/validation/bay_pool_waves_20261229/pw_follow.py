"""Seal and run the sensor and development follow-ups separately."""

import sys

from of_fetch import now

from pw_guard import check
from pw_lock import hashes, transfer
from pw_shift import explore, test
from pw_source import HERE, SETS, read, save

PLANS = {
    "oxygen-gap-plan.md": "9ce3368149b45f6e38975eabd19547647aaea27ebb572e768595e6104f98d427",
    "temperature-gap-plan.md": "6203d9faf30b88fc1fdb9e178bed08b68afe91f630ee5fdcf9b4aad58121fcb4",
    "zero-plan.md": "4b4aa8d54facd9b6f6d72fb949860e7759450c2609c9d32dea8cc4a6517be58a",
    "pulse-check-plan.md": "a5760e41b84271df0a068f31ca99b5e06e712ed8f71dbcaf374ff03530229a15",
    "capacity-plan.md": "9c274cf69deb018fe197ea12f30e445abd8d806e41c9fd7cae33edb4183feb98",
}
NAMES = [
    "pw_follow.py",
    "pw_guard.py",
    "pw_shift.py",
    "pw_unpaired.py",
    "evaluated.json",
]


def seal():
    transfer()
    assert not (HERE / "supplement.json").exists()
    for p in HERE.glob("gap-*.json"):
        raise RuntimeError(p.name)
    save(
        "supplement",
        {
            "utc": now(),
            "files": hashes(NAMES),
            "separate_host_plans": PLANS,
            "status": "capacity already included in the primary results. All other follow-ups used known windows.",
        },
    )


def verify():
    transfer()
    frozen = read("supplement")
    from verify_final import verify_followups

    verify_followups()
    assert frozen["separate_host_plans"] == PLANS


def follow(tag):
    verify()
    assert tag in SETS
    test()
    results = {"oxygen": {}, "temperature": {}}
    for key in ("base", "embargo", "civil", "noon"):
        results["oxygen"][key] = check(tag, key)
        if key != "noon":
            results["temperature"][key] = explore(tag, key)
    save("gap-" + tag, results)
    print(tag, results["oxygen"]["base"]["paired"], results["oxygen"]["base"]["oxygen"])


if __name__ == "__main__":
    key = sys.argv[1]
    if key == "seal":
        seal()
    elif key == "verify":
        verify()
    else:
        follow(key)
