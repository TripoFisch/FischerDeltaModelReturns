"""Same sharp perturbation bounds with the registered mixed-air estimate."""

from changebound import Study
from changesupply import readings, run


class Interval:
    name = "changeinterval"
    omissions = False

    def site(self, sets, baseline, idx, y, lead):
        from types import SimpleNamespace

        fields, _ = readings(sets, "all")
        # Change the two tested curves, never the readings or the timestamps.
        z = SimpleNamespace(original=SimpleNamespace(state=sets[0]))
        return Study().compute(
            z, {"physical": fields[1], "pair": fields[2]}, idx, y, lead
        )


if __name__ == "__main__":
    run([Interval()])
