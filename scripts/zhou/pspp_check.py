"""Additional, separate GNU PSPP 2.0.1 replication. Does not invoke IBM SPSS."""

from pathlib import Path
import argparse
import shutil
import subprocess
import json
import numpy as np
import pyreadstat
from syntax import make_syntax
from variables import book


def welch(name, filtered):
    """Welch one-way test using group weights n/s². See group_sensitivity.csv."""
    sample = "unflagged" if filtered else "all"
    cmd = [
        "TITLE 'GNU PSPP | Welch ANOVA | " + sample + " | " + name + "'.",
        "GET FILE='PSPP_check.sav'.",
    ]
    if filtered:
        cmd += ["SELECT IF flag70=0."]
    cmd += [
        f"AGGREGATE OUTFILE=* /BREAK={name} /gn=N /gm=MEAN(ui) /gs=SD(ui).",
        "COMPUTE allgroup=1.",
        "COMPUTE wt=gn/(gs**2).",
        "COMPUTE weighted=gm*wt.",
        "AGGREGATE OUTFILE=* MODE=ADDVARIABLES /BREAK=allgroup /sw=SUM(wt) /sy=SUM(weighted) /ng=N.",
        "COMPUTE partA=wt*(gm-sy/sw)**2.",
        "COMPUTE partB=(1-wt/sw)**2/(gn-1).",
        "AGGREGATE OUTFILE=* /BREAK=allgroup /ncase=SUM(gn) /k=MAX(ng) /ssA=SUM(partA) /ssB=SUM(partB).",
        "COMPUTE df1=k-1.",
        "COMPUTE df2=(k**2-1)/(3*ssB).",
        "COMPUTE fw=(ssA/df1)/(1+2*(k-2)*ssB/(k**2-1)).",
        "COMPUTE sigp=1-CDF.F(fw,df1,df2).",
        "FORMATS ncase k df1 (F5.0) fw df2 sigp (F14.9).",
        "LIST VARIABLES=ncase k df1 df2 fw sigp.",
        f"SAVE OUTFILE='check_{sample}_{name}.sav' /KEEP=ncase k df1 df2 fw sigp.",
    ]
    return cmd


def pspp_syntax():
    s = make_syntax()
    lines = [
        "* Independent check using GNU PSPP 2.0.1. No IBM SPSS output in this run.",
        "TITLE 'GNU PSPP 2.0.1 | Independent analysis of Zhou et al. (2024)'.",
        "SHOW VERSION.",
    ]
    for t in s.splitlines():
        if t.startswith(("CD ", "OUTPUT ", "SET ", "SHOW ", "* ", "ONEWAY ", " /SCATTERPLOT")):
            continue
        if t.startswith("NONPAR CORR"):
            lines += [
                "* Spearman correlation from mean ranks for ties.",
                "RANK VARIABLES=pu peou ui its pv pr /RANK INTO rpu rpeou rui rits rpv rpr /TIES=MEAN.",
                "CORRELATIONS /VARIABLES=rpu rpeou rui rits rpv rpr /PRINT=TWOTAIL.",
                "SORT CASES BY id.",
                "DELETE VARIABLES rpu rpeou rui rits rpv rpr.",
            ]
            continue
        if t.startswith("REGRESSION /MISSING"):
            t = "REGRESSION /STATISTICS COEFF R ANOVA CI(95) TOL"
        if t.startswith(" /DEPENDENT"):
            t += "."
        if " /ROTATION OBLIMIN" in t:
            t = t.replace(" /ROTATION OBLIMIN", " /ROTATION NOROTATE")
        if t.startswith("FACTOR "):
            lines.append("* Check PAF extraction only. Direct oblimin is computed in Python.")
        if t.startswith("QUICK CLUSTER"):
            lines.append("* A separate initialization. Compare group means and counts.")
        if t.startswith("FILTER BY "):
            lines.append("TITLE 'GNU PSPP | Sensitivity analysis, 177 respondents'.")
        if t.startswith("FILTER OFF"):
            lines.append("TITLE 'GNU PSPP | Restore the full sample'.")
        lines.append(t.replace("zhou_analysis.sav", "PSPP_check.sav"))
    for f in (False, True):
        for x in ("educ", "income", "living"):
            lines.extend(welch(x, f))
    lines += [
        "TITLE 'GNU PSPP | Final check after reloading 200 cases'.",
        "GET FILE='PSPP_check.sav'.",
        "DESCRIPTIVES VARIABLES=ui.",
    ]
    return "\n".join(lines) + "\n"


def run(folder, dest):
    import pandas as pd

    if not shutil.which("pspp") or not shutil.which("pspp-output"):
        raise RuntimeError("Install GNU PSPP and pspp-output before running this optional check")
    dest.mkdir(parents=True, exist_ok=False)
    for f in ("demographics_numeric.csv", "items_numeric.csv"):
        shutil.copyfile(folder / f, dest / f)
    sps = dest / "PSPP_check.sps"
    sps.write_text(pspp_syntax(), encoding="utf-8")
    subprocess.run(
        [
            "pspp",
            "-i",
            "--syntax-encoding=UTF-8",
            "-e",
            "messages.log",
            "-o",
            "PSPP_check.spv",
            "-o",
            "PSPP_check.pdf",
            "-o",
            "PSPP_check.csv",
            sps.name,
        ],
        cwd=dest,
        check=True,
    )
    subprocess.run(["pspp-output", "detect", "PSPP_check.spv"], cwd=dest, check=True)
    data, m = pyreadstat.read_sav(str(dest / "PSPP_check.sav"))
    ref, meta = pyreadstat.read_sav(str(folder / "zhou_prepared.sav"))
    if list(data) != list(book) or data.shape != (200, 32):
        raise ValueError("PSPP schema mismatch")
    np.testing.assert_allclose(data, ref, atol=1e-12, rtol=0)
    for attr in ["column_names_to_labels", "variable_measure", "variable_value_labels"]:
        if getattr(m, attr) != getattr(meta, attr):
            raise ValueError("PSPP metadata mismatch: " + attr)
    tests = pd.read_csv(folder / "tables/group_sensitivity.csv")
    results = []
    for r in tests[tests.variable.isin(["educ", "income", "living"])].itertuples():
        v = pyreadstat.read_sav(str(dest / f"check_{r.sample}_{r.variable}.sav"))[0].iloc[0]
        np.testing.assert_allclose(
            v[["ncase", "df1", "df2", "fw", "sigp"]],
            [r.n, r.df1, r.df2, r.stat, r.p],
            rtol=0,
            atol=1e-8,
        )
        results.append(dict(sample=r.sample, variable=r.variable, **v.to_dict()))
    summary = dict(
        engine=subprocess.check_output(["pspp", "--version"], text=True).splitlines()[0],
        matched_cells=6400,
        metadata_verified=True,
        welch=results,
    )
    (dest / "PSPP_checks.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    run(args.folder, args.destination)
