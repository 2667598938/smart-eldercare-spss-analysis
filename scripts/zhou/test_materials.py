"""Cross-check the published report, slide tables and chart against the actual aggregates."""

import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import pandas as pd
from scipy.stats import t

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "output/tables/zhou"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"


def tables(root, ns):
    def cell(tc):
        return "".join(e.text or "" for e in tc.iter(ns + "t"))

    return [
        [[cell(c) for c in r.findall(ns + "tc")] for r in t.findall(ns + "tr")]
        for t in root.iter(ns + "tbl")
    ]


class MaterialChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(ROOT / "report/智慧康养统计分析_项目报告.docx") as doc:
            cls.word = ET.fromstring(doc.read("word/document.xml"))
            cls.report = tables(cls.word, W)
        with ZipFile(ROOT / "slides/智慧康养统计分析_答辩演示.pptx") as slides:
            count = len(ET.fromstring(slides.read("ppt/presentation.xml")).find("{*}sldIdLst"))
            cls.slides = {
                i: ET.fromstring(slides.read(f"ppt/slides/slide{i}.xml")) for i in range(1, count + 1)
            }
            cls.notes = [
                "".join(ET.fromstring(slides.read(f"ppt/notesSlides/notesSlide{i}.xml")).itertext())
                for i in cls.slides
            ]
            cls.chart = ET.fromstring(
                slides.read(next(n for n in slides.namelist() if n.endswith("/chart1.xml")))
            )

    def test_rubric_and_slide_notes(self):
        self.assertEqual(len(self.report), 12)
        self.assertEqual(len(list(self.word.iter(W + "drawing"))), 32)
        with ZipFile(ROOT / "docs/项目作业任务书.docx") as original:
            rub = tables(ET.fromstring(original.read("word/document.xml")), W)[-1]
        for i in [1, 3, 5, 7]:
            self.assertEqual(self.report[-1][i][1:7], rub[i][1:7])
        self.assertEqual(len(self.notes), 12)
        self.assertEqual([i for i, pg in self.slides.items() if pg.get("show") == "0"], [10, 11, 12])
        notes = json.loads((ROOT / "slides/talk.json").read_text(encoding="utf8"))["notes"]
        script = (ROOT / "docs/zhou/五分钟逐页讲稿.md").read_text(encoding="utf8")
        elapsed = 0
        def stamp(seconds):
            return f"{seconds // 60:02d}:{seconds % 60:02d}"
        for i, (item, n) in enumerate(zip(notes, self.notes, strict=True), 1):
            self.assertEqual(item["id"], i)
            self.assertEqual(item["dur"] > 0, i <= 9)
            end = elapsed + item["dur"]
            timing = f"{stamp(elapsed)} – {stamp(end)}" if i <= 9 else "隐藏备答"
            self.assertEqual(item["when"], timing)
            for field in ["when", "title", "body", "hint", "ev"]:
                self.assertIn(item[field], n)
                self.assertIn(item[field], script)
            elapsed = end
        self.assertEqual(elapsed, 300)

    def test_distribution(self):
        data = pd.read_csv(T / "ui_counts.csv")
        ser = self.chart.find(".//" + C + "ser")

        def cached(key):
            return [v.text for v in ser.find(C + key).iter(C + "v")]

        self.assertEqual(cached("cat"), [f"{x:g}" for x in data.score])
        self.assertEqual(list(map(float, cached("val"))), list(data.n))
        self.assertEqual(sum(data.n), 200)

    def test_pairs(self):
        counts = pd.read_csv(T / "intention_pairs.csv", index_col="UI1")
        rows = tables(self.slides[4], A)[0]
        cells = [[int(x) for x in row[1:]] for row in rows[1:]]
        self.assertEqual(cells, counts.values.tolist())
        self.assertEqual([cells[i][4 - i] for i in range(5)], [0, 7, 30, 11, 0])
        for score, count in pd.read_csv(T / "ui_counts.csv")[["score", "n"]].values:
            total = sum(v for i, row in enumerate(cells, 1)
                        for j, v in enumerate(row, 1) if (i + j) / 2 == score)
            self.assertEqual(total, count)

    def chart_values(self, no):
        with ZipFile(ROOT / "slides/智慧康养统计分析_答辩演示.pptx") as ppt:
            self.assertEqual(len([f for f in ppt.namelist() if f.endswith(".xlsx")]), 4)
            chart = ET.fromstring(ppt.read(f"ppt/charts/chart{no}.xml"))
        return [[float(value.text) for value in data.iter(C + "v")]
                for data in chart.iter(C + "val")]

    def test_means_and_regression(self):
        means = pd.read_csv(T / "group_descriptives.csv").query(
            "group=='living' and sample=='all'"
        )
        self.assertEqual(self.chart_values(2), [list(means["mean"].round(3))[::-1]])
        reg = pd.read_csv(T / "regression_recheck.csv")
        labels = [e.text for e in self.slides[6].iter(A + "t")]
        models = reg.set_index(["model", "variable"])
        for name, key in zip(["感知有用性", "感知价值", "感知易用性", "代际技术支持", "隐私与安全原分"],
                             ["pu", "pv", "peou", "its", "pr"], strict=True):
            offset = labels.index(name) + 1
            expected = [f"{models.loc[(m, key), 'B']:.3f}" for m in ["all_raw", "unflagged_raw"]]
            self.assertEqual(labels[offset:offset+2], expected)

    def test_factor_and_cluster_charts(self):
        parallel = pd.read_csv(T / "parallel_analysis.csv", float_precision="round_trip")
        self.assertEqual(self.chart_values(3), parallel.T.values.tolist())
        higher, lower = pd.read_csv(T / "cluster_profiles.csv").n
        ibm = json.loads((T / "ibm_checks.json").read_text(encoding="utf8"))["clusters"]
        hi, lo = [row["n"] for row in ibm]
        self.assertEqual([hi, lo], [151, 49])
        self.assertEqual(self.chart_values(4), [[lower, lo], [higher, hi]])
        self.assertEqual(self.report[10][0][1:], [f"第1类（{hi}人）", f"第2类（{lo}人）"])

    def test_robust_intervals_word_and_deck(self):
        reg = (
            pd.read_csv(T / "regression_recheck.csv")
            .query("model=='all_raw'")
            .set_index("variable")
        )
        rows = tables(self.slides[11], A)[0]
        for idx, key in enumerate(["pu", "peou", "its", "pv", "pr"], 1):
            q = reg.loc[key]
            lo, hi = (f"{v:.3f}".replace("-", "−") for v in [q.CI_low, q.CI_high])
            word = self.report[7][idx]
            ppt = rows[["pu", "pv", "peou", "its", "pr"].index(key) + 1]
            self.assertEqual(word[2], f"{q.B:.3f}")
            self.assertEqual(ppt[2], word[2])
            self.assertEqual(word[5], f"［{lo}，{hi}］")
            self.assertIn("HC3", rows[0][4])
            self.assertEqual(ppt[4], f"{lo} 至 {hi}")
            delta = t.ppf(.975, int(q.n) - 6) * q.SE_OLS
            expected = f"{q.B-delta:.3f} 至 {q.B+delta:.3f}".replace("-", "−")
            self.assertEqual(ppt[3], expected)

    def test_holm(self):
        data = pd.read_csv(T / "group_sensitivity.csv")
        rows = tables(self.slides[10], A)[0]
        for i, key in enumerate(["gender", "age2", "care2", "educ", "income", "living"], 1):
            expected = [f"{v:.4f}" for v in data.query("variable==@key").p_holm]
            self.assertEqual(self.report[5][i][-2:], expected)
            self.assertEqual(rows[i][-2:], expected)
            self.assertEqual(rows[i][2], f"{data.query('variable==@key').p.iloc[0]:.4f}")


if __name__ == "__main__":
    unittest.main()
