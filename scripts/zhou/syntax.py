"""Single source for both the public .sps and private SPSS run folder."""

from variables import book, items, mappings, predictors, scales


def group_tests(sample):
    commands = []
    for g in ["gender", "age2", "care2"]:
        cases = "1 2" if g == "gender" else "0 1"
        commands.append(f"T-TEST GROUPS={g}({cases}) /VARIABLES=ui /CRITERIA=CI(.95).")
    for g in ["educ", "income", "living"]:
        gh = " /POSTHOC=GH ALPHA(.05)" if g == "living" else ""
        commands.append(f"ONEWAY ui BY {g} /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH{gh}.")
    for name, label, method, groups in [
        ("gender", "Gender", "M-W", "1 2"),
        ("age2", "Age group", "M-W", "0 1"),
        ("care2", "Self-care ability", "M-W", "0 1"),
        ("educ", "Education", "K-W", "1 4"),
        ("income", "Monthly income category", "K-W", "1 4"),
        ("living", "Living arrangement", "K-W", "1 4"),
    ]:
        commands.append(
            f"ECHO '{sample}  |  Rank test for UI  |  Grouping variable = {name} ({label})'."
        )
        commands.append(f"NPAR TESTS /{method}=ui BY {name}({groups}).")
    return commands


def make_syntax(folder=r"C:\zhou"):
    path = str(folder).replace("'", "''")
    s = [
        "* 在新的 SPSS 会话中执行，手动运行时先核对下一行路径。.",
        f"CD '{path}'.",
        "SET OLANG=SCHINESE.",
        "SET PRINTBACK=OFF.",
        "ECHO 'Smart home use intention  |  Secondary analysis  |  N = 200'.",
        "SHOW VERSION.",
        "ECHO '01  |  Match both files by respondent ID'.",
        "* 01 两张同源表按编号升序排列并逐个匹配。.",
    ]
    for stem, cols in [("demographics", list(mappings)), ("items", items)]:
        s.extend(
            [
                f"GET DATA /TYPE=TXT /FILE='{stem}_numeric.csv'",
                " /ARRANGEMENT=DELIMITED /FIRSTCASE=2 /DELCASE=LINE /DELIMITERS=','",
                " /VARIABLES=id F8.0 " + " ".join(v + " F2.0" for v in cols) + ".",
                "SORT CASES BY id (A).",
                f"SAVE OUTFILE='{stem}.sav'.",
            ]
        )
    s.extend(
        [
            "MATCH FILES /FILE='demographics.sav' /IN=indemo /FILE='items.sav' /IN=initem /BY id.",
            "EXECUTE.",
            "AGGREGATE /OUTFILE=* MODE=ADDVARIABLES /BREAK=id /idcount=N.",
            "FREQUENCIES VARIABLES=indemo initem idcount.",
            "* 三项均应仅出现数值 1 且各有 200 人。若不符，停止后续分析。.",
            "DELETE VARIABLES indemo initem idcount.",
            "DISPLAY DICTIONARY.",
            "ECHO '02  |  Scoring, response quality and descriptive statistics'.",
            "* 02 计算量表均分、二分组及同选项质量标记。.",
        ]
    )
    for name, cols in scales.items():
        s.append(f"COMPUTE {name}=MEAN.{len(cols)}({','.join(cols)}).")
    s += ["COMPUTE pr_rev=6-pr.", "COMPUTE age2=(agegrp>=2).", "COMPUTE care2=(care>=2)."]
    it = " ".join(items)
    for i in range(1, 6):
        s.append(f"COUNT f{i}={it} ({i}).")
    s += [
        "COMPUTE maxsame=MAX(f1,f2,f3,f4,f5).",
        "COMPUTE flag70=(maxsame>=10).",
        "EXECUTE.",
        "DELETE VARIABLES f1 f2 f3 f4 f5.",
    ]
    for name, (label, level, values, _) in book.items():
        s += [f"VARIABLE LABELS {name} '{label}'.", f"VARIABLE LEVEL {name} ({level.upper()})."]
        if values:
            s.append(
                "VALUE LABELS "
                + name
                + " "
                + " ".join(f"{n} '{lab}'" for n, lab in values.items())
                + "."
            )
    s += [
        "FORMATS pu peou ui its pv pr pr_rev (F8.3) age2 care2 maxsame flag70 (F8.0).",
        "DISPLAY DICTIONARY.",
        "FREQUENCIES VARIABLES=gender agegrp educ income care living exper age2 care2 flag70 maxsame "
        + it
        + ".",
        "FREQUENCIES VARIABLES=ui /STATISTICS=MEAN MEDIAN STDDEV /BARCHART FREQ.",
        "DESCRIPTIVES VARIABLES=pu peou ui its pv pr /STATISTICS=MEAN STDDEV MIN MAX.",
        "CROSSTABS /TABLES=UI1 BY UI2 /CELLS=COUNT.",
        "ECHO '03  |  Group comparisons and distribution checks'.",
        "* 03 分组诊断与差异检验。双组读取不假定等方差行，多组读取 Welch 表。.",
    ]
    for g in ["gender", "age2", "care2", "educ", "income", "living"]:
        s.append(
            f"EXAMINE VARIABLES=ui BY {g} /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES /NOTOTAL."
        )
    s += group_tests("All cases, N = 200")
    s += [
        "ECHO '04  |  Spearman correlations and multiple linear regression'.",
        "* 04 相关与多元线性回归。常规标准误，HC3 另见复核表。.",
        "NONPAR CORR /VARIABLES=pu peou ui its pv pr /PRINT=SPEARMAN TWOTAIL /MISSING=LISTWISE.",
        "REGRESSION /MISSING LISTWISE /STATISTICS COEFF OUTS R ANOVA COLLIN TOL CI(95)",
        " /DEPENDENT ui /METHOD=ENTER pu peou its pv pr",
        " /SCATTERPLOT=(*ZRESID,*ZPRED) /RESIDUALS HISTOGRAM(ZRESID) NORMPROB(ZRESID).",
        "ECHO '05  |  Internal consistency and principal axis factoring'.",
        "* 05 信度与主轴因子法。两因子来自补充平行分析。.",
    ]
    for k, v in {"all13": items, **scales}.items():
        s.append(f"RELIABILITY /VARIABLES={' '.join(v)} /SCALE('{k}') ALL /MODEL=ALPHA.")
    s += [
        f"FACTOR /VARIABLES {it} /MISSING LISTWISE",
        " /PRINT INITIAL KMO EXTRACTION ROTATION /PLOT EIGEN",
        " /CRITERIA FACTORS(2) ITERATE(100) /EXTRACTION PAF /ROTATION OBLIMIN.",
        "ECHO '06  |  K-means on five standardized scores (UI excluded)'.",
        "* 06 五项解释变量标准化后分两类。使用意愿仅作外部描述。.",
        "DESCRIPTIVES VARIABLES=" + " ".join(f"{v} (z{v})" for v in predictors) + ".",
        "QUICK CLUSTER zpu zpeou zits zpv zpr /CRITERIA=CLUSTER(2) MXITER(100)",
        " /PRINT=INITIAL /SAVE=CLUSTER(group2).",
        "MEANS TABLES=pu peou its pv pr ui BY group2 /CELLS=COUNT MEAN STDDEV.",
        "DELETE VARIABLES zpu zpeou zits zpv zpr group2.",
        "ECHO '07  |  Sensitivity analysis  |  Unflagged cases only, n = 177'.",
        "* 07 对未标记样本重复六项分组检验以及两次回归。.",
        "COMPUTE keep_sens=(flag70=0).",
        "FREQUENCIES VARIABLES=keep_sens.",
        "FILTER BY keep_sens.",
        "FREQUENCIES VARIABLES=flag70.",
    ] + group_tests("Unflagged, n = 177")
    for pr in ["pr", "pr_rev"]:
        s.append(
            "REGRESSION /STATISTICS COEFF R ANOVA CI(95) /DEPENDENT ui /METHOD=ENTER pu peou its pv "
            + pr
            + "."
        )
    s += [
        "FILTER OFF.",
        "EXECUTE.",
        "DELETE VARIABLES keep_sens.",
        "ECHO '08  |  Restore all 200 cases, save and reopen the data file'.",
        "* 08 恢复 200 人，保留 21 个原始字段和 11 个派生字段。.",
        "FREQUENCIES VARIABLES=flag70.",
        "DESCRIPTIVES VARIABLES=ui.",
        "SAVE OUTFILE='zhou_analysis.sav' /KEEP=" + " ".join(book) + ".",
        "GET FILE='zhou_analysis.sav'.",
        "DISPLAY DICTIONARY.",
        "DESCRIPTIVES VARIABLES=ui.",
        "OUTPUT SAVE OUTFILE='zhou_analysis.spv'.",
    ]
    return "\n".join(s) + "\n"
