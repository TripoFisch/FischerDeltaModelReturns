"""Pre-outcome checks of cohort identity and non-numerical wrapper behavior."""
import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("candidate_coupled_wrapper", Path(__file__).with_name("coupled_run.py"))
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def test_exact_original_cohort_and_only_declared_zero_dye_changes():
    _, run = R.load_prior()
    records = list(R.declarations(run))
    assert len(records) == 47
    original = {(g, c["id"]): c for g, c, zero in records if not zero}
    assert len(original) == 42
    counts = {g: sum(not z and group == g for group, _, z in records) for g in R.GROUPS}
    assert counts == {"primary": 31, "refinement": 6, "fine_grid": 3, "fine_cfl": 2}
    zero = [(g, c) for g, c, z in records if z]
    assert len(zero) == 5
    for group, case in zero:
        reference = original[group, case["id"].removesuffix("-zero-dye")]
        assert reference["family"] == "density_exchange"
        assert case["release_kg"] == case["constant_tracer_kgm3"] == 0
        for key in set(case) | set(reference):
            if key not in ("id", "release_kg", "constant_tracer_kgm3"):
                assert case[key] == reference[key]


def test_empty_audit_still_retains_explicit_schema(tmp_path):
    output = tmp_path / "audit.csv"
    R.write_counts(output, [])
    assert output.read_text().startswith("step,start_s,end_s,substeps,iterations,native_audit_available")
