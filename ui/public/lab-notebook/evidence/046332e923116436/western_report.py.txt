"""Describe changes of sign without dropping contested sites."""

from paired_review import HERE, read


def report():
    out = [
        "# Why did a competitor win change?\n\nWe ran seven alternative ways of estimating how much salt the water should contain before starting a simulation. Under the usual inputs, each beat the last measured value in 97 of 231 station-starts. The first four beat DSM2 QUAL in 15 of 21 matched replays over the whole period. The last three won 16 of 21. The original reference won 14.\n\nWe withheld the proposed extra correction at Sherman Island, then separately lowered the starting Mallard Island input by 3%. The first check asks what happens when a proposed source is absent. The second simulates a calibration offset. Neither edits any future reading. The reference water at the matched sites was unchanged in both checks.\n\n## One disputed location\n\nAt Port Chicago on October 3 the reference five-day error was just 0.270 µS/cm smaller than the error in the archived DSM2 QUAL run. Here is the resulting margin for that same comparison. A negative number means Sturgeon lost. All values are µS/cm. Each row uses the same target measurements and time mask.\n\nMethod | Original inputs | Without Sherman increment | Mallard input 3% lower | First Sherman effect above 1 µS/cm\n---|---:|---:|---:|---:"
    ]
    data = read(HERE / "competitor-swings.json")
    names = dict(
        fraction="Fractional dilution",
        fracgain="Weighted dilution",
        logwater="Geometric response",
        loggain="Weighted geometric response",
        resolve="Resolved power",
        fracpower="Fractional power",
        tidalpower="Tidal power",
    )

    def port(q):
        return next(
            r for r in q["five"] if r["date"] == "oct03" and "Chicago" in r["site"]
        )

    for k, v in data.items():
        a, b = port(v["omit434"]), port(v["low437"])
        out.append(
            f"{names[k]} | {a['nominal']['gain']:+.4f} | {a['trial']['gain']:+.4f} | {b['trial']['gain']:+.4f} | {a['influence']['first']:.2f} h"
        )

    out += [
        "",
        "Port Chicago has a known location conflict. A gap of four thousandths cannot establish which model is more physically accurate. It still counts as a loss under the fixed benchmark. The better aligned five-site comparison is reported separately. No gauge is discarded after seeing a result.",
        "",
        "## What matters upstream?",
        "",
        "The first detectable change shown above arrives more than a day after issue. At the same station the first 25 hours account for under 0.00001% of the mean square difference associated with removing the Sherman increment. This is a simulated influence, without evidence of real travel time.",
        "",
        "At the same October start, lowering the Mallard input made each candidate beat the archived five-day error at both Antioch and Collinsville, reversing prior losses. The margin at Antioch ranged from 8.73 to 27.81 µS/cm. The trials also lost ground elsewhere, including on October 18. The full arrays and tests remain available in the paired files.",
        "",
        "[Every paired margin and its sensitivity](competitor-swings.json) · [Physical candidate decision](dilution-choice.json) · [Which sites match](matched.md) · [Daily magnitudes](days.md)",
    ]
    (HERE / "western.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    report()
