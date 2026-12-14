"""Cross-check the published report, slide tables and chart against the actual aggregates."""

import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import pandas as pd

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
            cls.slides = {
                i: ET.fromstring(slides.read(f"ppt/slides/slide{i}.xml")) for i in range(1, 9)
            }
            cls.notes = [slides.read(f"ppt/notesSlides/notesSlide{i}.xml") for i in range(1, 9)]
            cls.chart = ET.fromstring(
                slides.read(next(n for n in slides.namelist() if n.endswith("/chart1.xml")))
            )

    def test_rubric_and_slide_notes(self):
        self.assertEqual(len(self.report), 12)
        self.assertEqual(len(list(self.word.iter(W + "drawing"))), 13)
        with ZipFile(ROOT / "docs/项目作业任务书.docx") as original:
            rub = tables(ET.fromstring(original.read("word/document.xml")), W)[-1]
        for i in [1, 3, 5, 7]:
            self.assertEqual(self.report[-1][i][1:7], rub[i][1:7])
        self.assertEqual(len(self.notes), 8)
        for sec, n in zip([20, 35, 40, 30, 40, 45, 45, 45], self.notes):
            self.assertIn(("建议用时 " + str(sec) + " 秒").encode(), n)

    def test_distribution(self):
        data = pd.read_csv(T / "ui_counts.csv")
        ser = self.chart.find(".//" + C + "ser")

        def cached(key):
            return [v.text for v in ser.find(C + key).iter(C + "v")]

        self.assertEqual(cached("cat"), [f"{x:g}分" for x in data.score])
        self.assertEqual(list(map(float, cached("val"))), list(data.n))
        self.assertEqual(sum(data.n), 200)

    def test_robust_intervals_word_and_deck(self):
        reg = (
            pd.read_csv(T / "regression_recheck.csv")
            .query("model=='all_raw'")
            .set_index("variable")
        )
        rows = tables(self.slides[6], A)[0]
        for idx, key in enumerate(["pu", "peou", "its", "pv", "pr"], 1):
            q = reg.loc[key]
            lo, hi = (f"{v:.3f}".replace("-", "−") for v in [q.CI_low, q.CI_high])
            word = self.report[7][idx]
            ppt = rows[["pu", "pv", "peou", "its", "pr"].index(key) + 1]
            self.assertEqual(word[2], f"{q.B:.3f}")
            self.assertEqual(ppt[2], word[2])
            self.assertEqual(word[5], f"［{lo}，{hi}］")
            self.assertEqual(ppt[3], f"{lo} 至 {hi}")

    def test_holm(self):
        data = pd.read_csv(T / "group_sensitivity.csv")
        rows = tables(self.slides[5], A)[0]
        for i, key in enumerate(["gender", "age2", "care2", "educ", "income", "living"], 1):
            expected = [f"{v:.4f}" for v in data.query("variable==@key").p_holm]
            self.assertEqual(self.report[5][i][-2:], expected)
            if key in ("care2", "living"):
                self.assertEqual(rows[1 if key == "care2" else 2][1:], expected)


if __name__ == "__main__":
    unittest.main()
