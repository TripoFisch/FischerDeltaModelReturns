"""Run the separately declared raw-base replacement, with unchanged solver."""
from tools.validation.coastal_join_constraints.probe import main
from tools.validation.coastal_join_constraints.raw_method import (
    RawConstrained,
    RawInputs,
    raw_diagnostics,
)

if __name__ == "__main__":
    main("raw-plan.json", RawInputs, RawConstrained, raw_diagnostics)
