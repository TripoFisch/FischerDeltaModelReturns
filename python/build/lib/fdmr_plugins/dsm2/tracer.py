"""A QUAL study of conservative tracers released at DWR's own inflows: the
inflows DWR's salinity study gives a concentration to, and a bare main file
for a study of one's own beside it (used by the temperature and sediment
studies for their inflows, and by tools/pulse_check.py for a pulse).

QUAL only simulates a constituent that some output asks for, and matches a
concentration to an inflow by the inflow's own name (both found 25 Nov
2026), so a study asks for an output of each constituent and uses DWR's names.
"""

from __future__ import annotations

from pathlib import Path

from . import inp


def inflows(qual_main: Path, env: dict[str, str]) -> list[tuple[str, str, str]]:
    """(name, "node" or "reservoir", where) of every inflow DWR's QUAL study gives a salinity to."""
    out: dict[str, tuple[str, str, str]] = {}
    for f in inp.included(qual_main, env):
        for key, header, rows in inp.blocks(f.read_text(encoding="utf-8", errors="replace")):
            up = [h.upper() for h in header]
            if key == "NODE_CONCENTRATION" and "NODE_NO" in up:
                i, j = up.index("NAME"), up.index("NODE_NO")
                for r in rows:
                    if len(r) > j:
                        out.setdefault(r[i], (r[i], "node", r[j]))
            elif key == "RESERVOIR_CONCENTRATION" and "RES_NAME" in up:
                i, j = up.index("NAME"), up.index("RES_NAME")
                for r in rows:
                    if len(r) > j:
                        out.setdefault(r[i], (r[i], "reservoir", r[j]))
    return list(out.values())


def study_main(stem: str) -> str:
    """A QUAL main file for a study of its own in the run folder: its
    concentrations in `<stem>_conc.inp`, its outputs in `<stem>_out.inp`, its
    results in output/`<stem>`.h5 and .qof, on the run's own tidefile."""
    return f"""CONFIGURATION
config.inp
END
SCALAR
NAME             VALUE
checkdata        false
cont_bad         false
cont_missing     false
cont_question    false
cont_unchecked   true
dispersion       true
display_intvl    1day
init_conc        0.0
printlevel       1
qual_time_step   15min
warn_missing     false
warn_question    false
warn_unchecked   false
run_start_date   ${{QUAL_START_DATE}}
run_end_date     ${{END_DATE}}
run_start_time   ${{START_TIME}}
run_end_time     ${{END_TIME}}
temp_dir         ${{TEMPDIR}}
binary_output    false
dss_direct       true
flush_output     20day
END
IO_FILE
MODEL      TYPE     IO               INTERVAL FILE
qual       output   out              none     ${{DSM2OUTPUTDIR}}/{stem}.qof
qual       hdf5     out              15min    ${{DSM2OUTPUTDIR}}/{stem}.h5
END
TIDEFILE
START_DATE    END_DATE    FILE
runtime       length      ${{HYDROTIDEFILE}}
END
PARAMETER
${{DSM2INPUTDIR}}/scalar_qual_std.inp
END
QUAL_TIME_SERIES
{stem}_conc.inp
END
OUTPUT_TIME_SERIES
{stem}_out.inp
END
"""
