"""Build a private SPSS run folder, plus reproducible aggregate tables."""

import argparse
import hashlib
import json
import shutil
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from variables import book, cov, items, mappings, scales
from syntax import make_syntax

ROOT = Path(__file__).resolve().parent
CSV_URL = "https://redivis.com/api/v1/tables/datapages.item_response_warehouse_2:v37_0.zhou_2024_smart_home_intention/rows?format=csv"
XLS_URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0300574.s001"
CSV_SHA = "a1bf4f077099603b4acb68794945899e43d75231d08b65dd5ee96a5a94e2ec37"
XLS_SHA = "45eb3f52b489a6e09b62f4b59a1851ccb96e8ad94aad067d32ae740a05ca3627"


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(url, target, sha):
    if not target.exists():
        with urllib.request.urlopen(url, timeout=90) as f:
            data = f.read(20_000_000)
        require(
            hashlib.sha256(data).hexdigest() == sha,
            "Upstream version changed. Verify the new edition separately.",
        )
        with target.open("xb") as stream:
            stream.write(data)
    require(digest(target) == sha, "Checksum mismatch: " + target.name)


def reshape(df):
    require(
        set(df) == set(["id", "item", "resp"] + cov) and df.shape == (2600, 10),
        "Unexpected schema or record count",
    )
    require(not df.isna().any().any(), "Missing values detected")
    require(df.id.nunique() == 200 and df.id.isin(range(1, 201)).all(), "Bad ID set")
    require(not df.duplicated(["id", "item"]).any(), "Duplicate respondent/item")
    require(
        set(df.item) == set(items) and df.resp.isin(range(1, 6)).all(), "Invalid item or response"
    )
    require(df.groupby("id").size().eq(13).all(), "Incomplete responses")
    require(df.groupby("id")[cov].nunique().eq(1).all().all(), "Inconsistent demographics")
    demo = df[["id"] + cov].drop_duplicates("id").set_index("id").sort_index()
    answers = df.pivot(index="id", columns="item", values="resp")[items].sort_index().astype(int)
    answers.columns.name = None
    require(demo.index.equals(answers.index), "Mismatched IDs")
    return demo, answers


def compare_xls(path, demo, answers):
    require(digest(path) == XLS_SHA, "Workbook checksum differs from the archived edition")
    x = pd.read_excel(path, engine="xlrd").set_index("ID").sort_index()
    require(
        x.shape == (200, 20) and x.index.equals(demo.index), "Workbook IDs or dimensions differ"
    )
    names = [
        "Gender",
        "Age",
        "Education level",
        "Monthly income",
        "Self-care ability",
        "Living condition",
        "Experience",
    ]
    require(list(x.columns) == names + items, "Unexpected workbook columns")
    d = int((x[names].to_numpy() != demo.to_numpy()).sum())
    a = int((x[items].to_numpy() != answers.to_numpy()).sum())
    require(d == 0 and a == 0, "Workbook differs from CSV values")
    return dict(
        workbook_sha256=digest(path),
        matched_ids=200,
        covariate_cells=1400,
        response_cells=2600,
        mismatches=d + a,
    )


def prepare(demo, answers):
    coded = pd.DataFrame(index=demo.index)
    for (name, (_, _, levels)), col in zip(mappings.items(), cov, strict=True):
        code = {en: i for i, (en, _) in enumerate(levels, 1)}
        require(set(demo[col]) == set(code), "Unexpected categories for " + name)
        coded[name] = demo[col].map(code).astype(int)
    d = coded.join(answers, validate="one_to_one")
    for k, cols in scales.items():
        d[k] = d[cols].mean(axis=1, skipna=False)
    d["pr_rev"] = 6 - d.pr
    d["age2"] = (d.agegrp >= 2).astype(int)
    d["care2"] = (d.care >= 2).astype(int)
    d["maxsame"] = answers.apply(lambda r: r.value_counts().max(), axis=1)
    d["flag70"] = (d.maxsame >= 10).astype(int)
    require(list(d.reset_index()) == list(book) and d.shape == (200, 31), "Dictionary mismatch")
    return coded, d


def write_sav(d, path):
    import pyreadstat

    labels = {k: v[0] for k, v in book.items()}
    levels = {k: v[1] for k, v in book.items()}
    values = {k: v[2] for k, v in book.items() if v[2]}
    formats = {k: ("F8.3" if k in list(scales) + ["pr_rev"] else "F8.0") for k in book}
    frame = d.reset_index()
    pyreadstat.write_sav(
        frame,
        str(path),
        file_label="Zhou et al. (2024) | course data | Python preparation",
        column_labels=labels,
        variable_value_labels=values,
        variable_measure=levels,
        variable_format=formats,
    )
    back, meta = pyreadstat.read_sav(str(path))
    require(
        list(back) == list(book) and np.allclose(back, frame, rtol=0, atol=1e-12),
        "SAV data mismatch",
    )
    require(
        meta.column_names_to_labels == labels and meta.variable_measure == levels,
        "SAV attribute mismatch",
    )
    require(meta.variable_value_labels == values, "SAV value labels differ")
    require(meta.original_variable_types == formats, "SAV display format mismatch")
    return {
        "shape": list(back.shape),
        "cell_count": int(back.size),
        "labels": len(labels),
        "value_label_sets": len(values),
        "all_matched": True,
        "writer": "pyreadstat",
    }


def dictionary():
    return pd.DataFrame(
        [
            [k, label, "numeric", level, "；".join(f"{i}={t}" for i, t in values.items()), rule]
            for k, (label, level, values, rule) in book.items()
        ],
        columns=["variable", "label", "type", "measure", "value_labels", "rule"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--xls", type=Path, help="Optional PLOS ONE S1 original workbook")
    parser.add_argument(
        "--download", action="store_true", help="Fetch pinned public data to a private folder"
    )
    parser.add_argument("--out", type=Path, default=ROOT.parents[1] / "local" / "zhou")
    args = parser.parse_args()
    out = args.out.resolve()
    if args.download:
        require(not args.source and not args.xls, "Use local inputs OR --download")
        raw = out.parent / "raw"
        raw.mkdir(exist_ok=True, parents=True)
        args.source = raw / "source.csv"
        args.xls = raw / "publisher.xls"
        fetch(CSV_URL, args.source, CSV_SHA)
        fetch(XLS_URL, args.xls, XLS_SHA)
    if not args.source:
        parser.error("Provide source.csv or --download")
    require(
        not out.exists() or (out.is_dir() and not any(out.iterdir())),
        "Use a new or empty --out folder to keep previous results",
    )
    from analysis import analyse

    source = pd.read_csv(args.source)
    demo, answers = reshape(source)
    require(digest(args.source) == CSV_SHA, "CSV checksum differs from the archived edition")
    comparison = compare_xls(args.xls, demo, answers) if args.xls else None
    coded, d = prepare(demo, answers)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        p = Path(tmp)
        t = p / "tables"
        t.mkdir()
        coded.to_csv(p / "demographics_numeric.csv", lineterminator="\n")
        answers.to_csv(p / "items_numeric.csv", lineterminator="\n")
        d.to_csv(p / "analysis_numeric.csv", encoding="utf-8-sig", lineterminator="\n")
        dictionary().to_csv(
            p / "variable_dictionary.csv", index=False, encoding="utf-8-sig", lineterminator="\n"
        )
        check = write_sav(d, p / "zhou_prepared.sav")
        (p / "run_in_spss.sps").write_text(make_syntax(), encoding="utf-8-sig", newline="\n")
        shutil.copyfile(ROOT / "start.cmd", p / "start.cmd")
        summary = analyse(d, t)
        summary.update(
            sha256=digest(args.source),
            workbook_comparison=comparison,
            prepared_sav=check,
            status="Python baseline only. IBM SPSS results are documented separately.",
        )
        (t / "verification.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        out.mkdir(exist_ok=True)
        for f in p.iterdir():
            shutil.move(str(f), out / f.name)
    print(
        f"Verified {len(d)} IDs and {len(answers)*len(items)} responses. Private run folder: {out}"
    )
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
