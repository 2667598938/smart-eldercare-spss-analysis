"""Run with python -m unittest discover -s scripts/zhou. Optional ZHOU_RUN private folder."""

import hashlib
import json
import os
import unittest
from pathlib import Path
import pandas as pd
import numpy as np
from build import reshape, dictionary
from syntax import make_syntax
from variables import book, items, scales, cov

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
T = ROOT / "output/tables/zhou"
R = Path(os.environ.get("ZHOU_RUN", ROOT / "local/zhou"))
S = make_syntax()


class PublicChecks(unittest.TestCase):
    def test_generated_sps_matches(self):
        self.assertEqual(S, (HERE / "run_in_spss.sps").read_text(encoding="utf-8-sig"))
        self.assertIn("CD 'C:\\A''s test'.", make_syntax(r"C:\A's test"))
        self.assertEqual(S.splitlines()[1], r"CD 'C:\zhou'.")
        for line in S.splitlines():
            if line.startswith("*"):
                self.assertTrue(line.endswith("."), line)
        self.assertIn("CROSSTABS", S)
        run = json.loads((T / "ibm_checks.json").read_text(encoding="utf8"))
        self.assertEqual(hashlib.sha256(S.encode("utf-8-sig")).hexdigest(), run["syntax_sha256_lf"])
        self.assertEqual(run["shape"], [200, 32])
        self.assertEqual(run["sav_cells_verified"], 6400)

    def test_sensitivity_scope(self):
        self.assertNotIn("TEMPORARY.", S)
        full, rest = S.split("FILTER BY keep_sens.")
        subset, end = rest.split("FILTER OFF.")
        for part in [full, subset]:
            self.assertEqual(part.count("T-TEST GROUPS="), 3)
            self.assertEqual(part.count("ONEWAY ui BY"), 3)
            self.assertEqual(part.count("NPAR TESTS"), 6)
        self.assertEqual(subset.count("REGRESSION /"), 2)
        self.assertIn("pv pr_rev.", subset)
        self.assertIn("pv pr.", subset)
        self.assertIn("SAVE OUTFILE='zhou_analysis.sav'", end)
        self.assertIn("OUTPUT SAVE OUTFILE='zhou_analysis.spv'.", end)

    def test_column_contract(self):
        self.assertIn(" /KEEP=" + " ".join(book) + ".", S)
        self.assertEqual(len(book), 32)
        self.assertEqual(S.count("VARIABLE LABELS "), 32)
        self.assertEqual(S.count("VARIABLE LEVEL "), 32)
        self.assertIn("(*ZRESID,*ZPRED)", S)
        self.assertEqual(
            dictionary().to_csv(index=False, lineterminator="\n"),
            (ROOT / "docs/zhou/variable_dictionary.csv").read_text(encoding="utf-8-sig"),
        )

    def test_tables(self):
        data = json.loads((T / "verification.json").read_text())
        self.assertEqual((data["n"], data["flag70"], data["all_same"]), (200, 23, 14))
        self.assertEqual(data["workbook_comparison"]["mismatches"], 0)
        by_name = {v["model"]: v for v in data["diagnostics"]}
        for name, n, r in [("all", 200, 0.5224857784), ("unflagged", 177, 0.3756998582)]:
            for variant in ["raw", "reverse"]:
                record = by_name[name + "_" + variant]
                self.assertEqual(record["n"], n)
                self.assertAlmostEqual(record["r2"], r, 8)
        self.assertAlmostEqual(data["kmo"], 0.909218, 6)
        self.assertAlmostEqual(data["raw_item_alpha"], 0.907102, 6)
        self.assertEqual(list(pd.read_csv(T / "cluster_profiles.csv").n), [173, 27])
        self.assertEqual(pd.read_csv(T / "ui_counts.csv").query("score>3").n.sum(), 95)

    def test_rank_and_welch(self):
        f = pd.read_csv(T / "group_sensitivity.csv")
        self.assertEqual(list(f.groupby("sample").size()), [6, 6])
        self.assertEqual(list(f.query("p_holm<.05").variable), ["care2", "living"])
        self.assertEqual(list(f.query("rank_holm<.05").variable), ["living"])

    def test_negative_controls(self):
        # A structural fixture for validation failures only. Never used for any analysis.
        f = pd.DataFrame(
            {
                "id": np.repeat(np.arange(1, 201), 13),
                "item": items * 200,
                "resp": 3,
                **{v: 1 for v in cov},
            }
        )
        for col, value in [
            ("item", "PR2"),
            ("id", 201),
            ("resp", 6),
            ("resp", np.nan),
            (cov[0], 2),
        ]:
            with self.subTest(col=col):
                bad = f.copy()
                bad.loc[0, col] = value
                with self.assertRaises(ValueError):
                    reshape(bad)

    def test_startup(self):
        cmd = (HERE / "start.cmd").read_text(encoding="ascii")
        for word in (
            "demographics_numeric.csv",
            "items_numeric.csv",
            "run_in_spss.sps",
            r"C:\zhou",
        ):
            self.assertIn(word, cmd)
            if word.endswith(".sps"):
                self.assertTrue((HERE / word).is_file())
            else:
                self.assertIn(word, S)
        self.assertIn("New-Item -ItemType Directory", cmd)


@unittest.skipUnless((R / "zhou_prepared.sav").is_file(), "Set ZHOU_RUN to a private build")
class DataChecks(unittest.TestCase):
    def test_run_directory(self):
        self.assertEqual((R / "run_in_spss.sps").read_text(encoding="utf-8-sig"), S)
        self.assertEqual((R / "start.cmd").read_text(), (HERE / "start.cmd").read_text())
        self.assertEqual(list(pd.read_csv(R / "variable_dictionary.csv").variable), list(book))

    def test_roundtrip(self):
        import pyreadstat

        back, meta = pyreadstat.read_sav(str(R / "zhou_prepared.sav"))
        full = pd.read_csv(R / "analysis_numeric.csv")
        self.assertEqual(back.shape, (200, 32))
        self.assertEqual(list(back), list(book))
        np.testing.assert_allclose(back, full, rtol=0, atol=1e-12)
        self.assertEqual(meta.variable_measure, {k: v[1] for k, v in book.items()})
        self.assertEqual(meta.variable_value_labels, {k: v[2] for k, v in book.items() if v[2]})
        self.assertEqual(meta.column_names_to_labels, {k: v[0] for k, v in book.items()})

    def test_reconstruct(self):
        a, b = [pd.read_csv(R / (n + "_numeric.csv")) for n in ("demographics", "items")]
        self.assertEqual((a.shape, b.shape), ((200, 8), (200, 14)))
        self.assertTrue(a.id.is_monotonic_increasing and b.id.is_monotonic_increasing)
        d = a.merge(b, on="id", validate="one_to_one")
        self.assertEqual(d.shape, (200, 21))
        full = pd.read_csv(R / "analysis_numeric.csv")
        np.testing.assert_allclose(d, full[list(d)])
        for k, cols in scales.items():
            np.testing.assert_allclose(d[cols].mean(axis=1), full[k])
        self.assertAlmostEqual(full.ui.mean(), 3.13)
        self.assertEqual(int((full.flag70 == 0).sum()), 177)

    def test_summary_consistency(self):
        for p in (R / "tables").iterdir():
            ref = T / p.name
            if p.suffix == ".csv":
                pd.testing.assert_frame_equal(
                    pd.read_csv(p), pd.read_csv(ref), check_exact=False, rtol=1e-6, atol=1e-7
                )
            else:
                actual = json.loads(p.read_text(encoding="utf8"))
                self.assertEqual(actual["prepared_sav"]["cell_count"], 6400)
                self.assertEqual(
                    actual["sha256"], json.loads(ref.read_text(encoding="utf8"))["sha256"]
                )


if __name__ == "__main__":
    unittest.main()
