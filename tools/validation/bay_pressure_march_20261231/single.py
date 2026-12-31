"""Report both time refinements and both water curves in a single reproduction."""

from pathlib import Path

from audit import save
from march_inputs import parser, prepare
from transport_check import run

if __name__ == "__main__":
    args = parser().parse_args()
    state = prepare(args)
    folder = Path(args.out)
    save(folder / "march_inputs.json", state.info)
    for key, m, curve in (
        ("transport_check", 1, False),
        ("balanced", 1, True),
        ("refined", 2, False),
        ("refined_balanced", 2, True),
    ):
        save(folder / (key + ".json"), run(state, m, curve))
