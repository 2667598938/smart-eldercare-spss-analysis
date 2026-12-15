* 先在空白的 IBM SPSS Statistics 桌面会话中打开此语法。按需改下一行目录。
* 本文件与 2026-12-15 实际执行的版本一致，仅第二行路径改为通用示例路径。
CD 'C:\zhou_formal_v1'.
SET OLANG=SCHINESE.
SET PRINTBACK=OFF.
ECHO 'Smart home use intention  |  Secondary analysis  |  N = 200'.
SHOW VERSION.
ECHO '01  |  Match both files by respondent ID'.
* 01 两张同源表按编号升序排列并逐个匹配。
GET DATA /TYPE=TXT /FILE='demographics_numeric.csv'
 /ARRANGEMENT=DELIMITED /FIRSTCASE=2 /DELCASE=LINE /DELIMITERS=','
 /VARIABLES=id F8.0 gender F2.0 agegrp F2.0 educ F2.0 income F2.0 care F2.0 living F2.0 exper F2.0.
SORT CASES BY id (A).
SAVE OUTFILE='demographics.sav'.
GET DATA /TYPE=TXT /FILE='items_numeric.csv'
 /ARRANGEMENT=DELIMITED /FIRSTCASE=2 /DELCASE=LINE /DELIMITERS=','
 /VARIABLES=id F8.0 PU1 F2.0 PU2 F2.0 PU3 F2.0 PEOU1 F2.0 PEOU2 F2.0 UI1 F2.0 UI2 F2.0 ITS1 F2.0 ITS2 F2.0 PV1 F2.0 PV2 F2.0 PR1 F2.0 PR2 F2.0.
SORT CASES BY id (A).
SAVE OUTFILE='items.sav'.
MATCH FILES /FILE='demographics.sav' /IN=indemo /FILE='items.sav' /IN=initem /BY id.
EXECUTE.
AGGREGATE /OUTFILE=* MODE=ADDVARIABLES /BREAK=id /idcount=N.
FREQUENCIES VARIABLES=indemo initem idcount.
* 三项均应仅出现数值 1 且各有 200 人。若不符，停止后续分析。
DELETE VARIABLES indemo initem idcount.
DISPLAY DICTIONARY.
ECHO '02  |  Scoring, response quality and descriptive statistics'.
* 02 计算量表均分、二分组及同选项质量标记。
COMPUTE pu=MEAN.3(PU1,PU2,PU3).
COMPUTE peou=MEAN.2(PEOU1,PEOU2).
COMPUTE ui=MEAN.2(UI1,UI2).
COMPUTE its=MEAN.2(ITS1,ITS2).
COMPUTE pv=MEAN.2(PV1,PV2).
COMPUTE pr=MEAN.2(PR1,PR2).
COMPUTE pr_rev=6-pr.
COMPUTE age2=(agegrp>=2).
COMPUTE care2=(care>=2).
COUNT f1=PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 (1).
COUNT f2=PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 (2).
COUNT f3=PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 (3).
COUNT f4=PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 (4).
COUNT f5=PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 (5).
COMPUTE maxsame=MAX(f1,f2,f3,f4,f5).
COMPUTE flag70=(maxsame>=10).
EXECUTE.
DELETE VARIABLES f1 f2 f3 f4 f5.
VARIABLE LABELS id '受访者编号'.
VARIABLE LEVEL id (NOMINAL).
VARIABLE LABELS gender '性别'.
VARIABLE LEVEL gender (NOMINAL).
VALUE LABELS gender 1 '男' 2 '女'.
VARIABLE LABELS agegrp '年龄组'.
VARIABLE LEVEL agegrp (ORDINAL).
VALUE LABELS agegrp 1 '60–74岁' 2 '75–90岁' 3 '90岁以上'.
VARIABLE LABELS educ '学历'.
VARIABLE LEVEL educ (ORDINAL).
VALUE LABELS educ 1 '未接受正规教育' 2 '小学' 3 '初中' 4 '高中及以上'.
VARIABLE LABELS income '月收入类别（保留来源边界）'.
VARIABLE LEVEL income (ORDINAL).
VALUE LABELS income 1 '低于1000元' 2 '1000–2000元' 3 '2001–3000元' 4 '高于3001元（原标签）'.
VARIABLE LABELS care '自理能力'.
VARIABLE LEVEL care (ORDINAL).
VALUE LABELS care 1 '完全自理' 2 '需要部分帮助' 3 '完全依赖'.
VARIABLE LABELS living '居住方式'.
VARIABLE LEVEL living (NOMINAL).
VALUE LABELS living 1 '独居' 2 '仅与配偶居住' 3 '仅与子女居住' 4 '与配偶及子女居住'.
VARIABLE LABELS exper '智能家居了解程度（原始类别）'.
VARIABLE LEVEL exper (ORDINAL).
VALUE LABELS exper 1 '不了解' 2 '了解' 3 '熟悉' 4 '掌握' 5 '熟练'.
VARIABLE LABELS PU1 '智能家居是生活必需系统'.
VARIABLE LEVEL PU1 (ORDINAL).
VALUE LABELS PU1 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PU2 '智能家居更能满足需要'.
VARIABLE LEVEL PU2 (ORDINAL).
VALUE LABELS PU2 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PU3 '智能家居改善生活质量'.
VARIABLE LEVEL PU3 (ORDINAL).
VALUE LABELS PU3 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PEOU1 '智能家居容易学习操作'.
VARIABLE LEVEL PEOU1 (ORDINAL).
VALUE LABELS PEOU1 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PEOU2 '智能家居生活便利'.
VARIABLE LEVEL PEOU2 (ORDINAL).
VALUE LABELS PEOU2 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS UI1 '未来主动购买智能家居产品'.
VARIABLE LEVEL UI1 (ORDINAL).
VALUE LABELS UI1 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS UI2 '愿向亲友分享智能家居产品'.
VARIABLE LEVEL UI2 (ORDINAL).
VALUE LABELS UI2 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS ITS1 '子女会指导使用'.
VARIABLE LEVEL ITS1 (ORDINAL).
VALUE LABELS ITS1 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS ITS2 '子女指导下容易操作'.
VARIABLE LEVEL ITS2 (ORDINAL).
VALUE LABELS ITS2 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PV1 '购买和使用费用可接受'.
VARIABLE LEVEL PV1 (ORDINAL).
VALUE LABELS PV1 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PV2 '智能家居物有所值'.
VARIABLE LEVEL PV2 (ORDINAL).
VALUE LABELS PV2 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PR1 '相信智能家居安全稳定（原始编码）'.
VARIABLE LEVEL PR1 (ORDINAL).
VALUE LABELS PR1 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS PR2 '相信智能家居不会泄露隐私（原始编码）'.
VARIABLE LEVEL PR2 (ORDINAL).
VALUE LABELS PR2 1 '完全不同意' 2 '不同意' 3 '中立' 4 '同意' 5 '完全同意'.
VARIABLE LABELS pu '感知有用性'.
VARIABLE LEVEL pu (SCALE).
VARIABLE LABELS peou '感知易用性'.
VARIABLE LEVEL peou (SCALE).
VARIABLE LABELS ui '使用意愿'.
VARIABLE LEVEL ui (SCALE).
VARIABLE LABELS its '代际技术支持'.
VARIABLE LEVEL its (SCALE).
VARIABLE LABELS pv '感知价值'.
VARIABLE LEVEL pv (SCALE).
VARIABLE LABELS pr 'PR原始方向得分'.
VARIABLE LEVEL pr (SCALE).
VARIABLE LABELS pr_rev 'PR反向敏感性得分'.
VARIABLE LEVEL pr_rev (SCALE).
VARIABLE LABELS age2 '年龄二分组'.
VARIABLE LEVEL age2 (NOMINAL).
VALUE LABELS age2 0 '60–74岁' 1 '75岁及以上'.
VARIABLE LABELS care2 '自理能力二分组'.
VARIABLE LEVEL care2 (NOMINAL).
VALUE LABELS care2 0 '完全自理' 1 '需要帮助或依赖'.
VARIABLE LABELS maxsame '13题同一选项的最大次数'.
VARIABLE LEVEL maxsame (SCALE).
VARIABLE LABELS flag70 '同一选项达70%的质量标记'.
VARIABLE LEVEL flag70 (NOMINAL).
VALUE LABELS flag70 0 '未达到' 1 '达到'.
FORMATS pu peou ui its pv pr pr_rev (F8.3) age2 care2 maxsame flag70 (F8.0).
DISPLAY DICTIONARY.
FREQUENCIES VARIABLES=gender agegrp educ income care living exper age2 care2 flag70 maxsame PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2.
FREQUENCIES VARIABLES=ui /STATISTICS=MEAN MEDIAN STDDEV /BARCHART FREQ.
DESCRIPTIVES VARIABLES=pu peou ui its pv pr /STATISTICS=MEAN STDDEV MIN MAX.
CROSSTABS /TABLES=UI1 BY UI2 /CELLS=COUNT.
ECHO '03  |  Group comparisons and distribution checks'.
* 03 分组诊断与差异检验。双组读取不假定等方差行，多组读取 Welch 表。
EXAMINE VARIABLES=ui BY gender /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES /NOTOTAL.
EXAMINE VARIABLES=ui BY age2 /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES /NOTOTAL.
EXAMINE VARIABLES=ui BY care2 /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES /NOTOTAL.
EXAMINE VARIABLES=ui BY educ /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES /NOTOTAL.
EXAMINE VARIABLES=ui BY income /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES /NOTOTAL.
EXAMINE VARIABLES=ui BY living /PLOT BOXPLOT NPPLOT /STATISTICS DESCRIPTIVES /NOTOTAL.
T-TEST GROUPS=gender(1 2) /VARIABLES=ui /CRITERIA=CI(.95).
T-TEST GROUPS=age2(0 1) /VARIABLES=ui /CRITERIA=CI(.95).
T-TEST GROUPS=care2(0 1) /VARIABLES=ui /CRITERIA=CI(.95).
ONEWAY ui BY educ /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH.
ONEWAY ui BY income /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH.
ONEWAY ui BY living /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH /POSTHOC=GH ALPHA(.05).
ECHO 'All cases, N = 200  |  Rank test for UI  |  Grouping variable = gender (Gender)'.
NPAR TESTS /M-W=ui BY gender(1 2).
ECHO 'All cases, N = 200  |  Rank test for UI  |  Grouping variable = age2 (Age group)'.
NPAR TESTS /M-W=ui BY age2(0 1).
ECHO 'All cases, N = 200  |  Rank test for UI  |  Grouping variable = care2 (Self-care ability)'.
NPAR TESTS /M-W=ui BY care2(0 1).
ECHO 'All cases, N = 200  |  Rank test for UI  |  Grouping variable = educ (Education)'.
NPAR TESTS /K-W=ui BY educ(1 4).
ECHO 'All cases, N = 200  |  Rank test for UI  |  Grouping variable = income (Monthly income category)'.
NPAR TESTS /K-W=ui BY income(1 4).
ECHO 'All cases, N = 200  |  Rank test for UI  |  Grouping variable = living (Living arrangement)'.
NPAR TESTS /K-W=ui BY living(1 4).
ECHO '04  |  Spearman correlations and multiple linear regression'.
* 04 相关与多元线性回归。常规标准误，HC3 另见复核表。
NONPAR CORR /VARIABLES=pu peou ui its pv pr /PRINT=SPEARMAN TWOTAIL /MISSING=LISTWISE.
REGRESSION /MISSING LISTWISE /STATISTICS COEFF OUTS R ANOVA COLLIN TOL CI(95)
 /DEPENDENT ui /METHOD=ENTER pu peou its pv pr
 /SCATTERPLOT=(*ZRESID,*ZPRED) /RESIDUALS HISTOGRAM(ZRESID) NORMPROB(ZRESID).
ECHO '05  |  Internal consistency and principal axis factoring'.
* 05 信度与主轴因子法。两因子来自补充平行分析。
RELIABILITY /VARIABLES=PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 /SCALE('all13') ALL /MODEL=ALPHA.
RELIABILITY /VARIABLES=PU1 PU2 PU3 /SCALE('pu') ALL /MODEL=ALPHA.
RELIABILITY /VARIABLES=PEOU1 PEOU2 /SCALE('peou') ALL /MODEL=ALPHA.
RELIABILITY /VARIABLES=UI1 UI2 /SCALE('ui') ALL /MODEL=ALPHA.
RELIABILITY /VARIABLES=ITS1 ITS2 /SCALE('its') ALL /MODEL=ALPHA.
RELIABILITY /VARIABLES=PV1 PV2 /SCALE('pv') ALL /MODEL=ALPHA.
RELIABILITY /VARIABLES=PR1 PR2 /SCALE('pr') ALL /MODEL=ALPHA.
FACTOR /VARIABLES PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 /MISSING LISTWISE
 /PRINT INITIAL KMO EXTRACTION ROTATION /PLOT EIGEN
 /CRITERIA FACTORS(2) ITERATE(100) /EXTRACTION PAF /ROTATION OBLIMIN.
ECHO '06  |  K-means on five standardized scores (UI excluded)'.
* 06 五项解释变量标准化后分两类。使用意愿仅作外部描述。
DESCRIPTIVES VARIABLES=pu (zpu) peou (zpeou) its (zits) pv (zpv) pr (zpr).
QUICK CLUSTER zpu zpeou zits zpv zpr /CRITERIA=CLUSTER(2) MXITER(100)
 /PRINT=INITIAL /SAVE=CLUSTER(group2).
MEANS TABLES=pu peou its pv pr ui BY group2 /CELLS=COUNT MEAN STDDEV.
DELETE VARIABLES zpu zpeou zits zpv zpr group2.
ECHO '07  |  Sensitivity analysis  |  Unflagged cases only, n = 177'.
* 07 对未标记样本重复六项分组检验以及两次回归。
COMPUTE keep_sens=(flag70=0).
FREQUENCIES VARIABLES=keep_sens.
FILTER BY keep_sens.
FREQUENCIES VARIABLES=flag70.
T-TEST GROUPS=gender(1 2) /VARIABLES=ui /CRITERIA=CI(.95).
T-TEST GROUPS=age2(0 1) /VARIABLES=ui /CRITERIA=CI(.95).
T-TEST GROUPS=care2(0 1) /VARIABLES=ui /CRITERIA=CI(.95).
ONEWAY ui BY educ /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH.
ONEWAY ui BY income /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH.
ONEWAY ui BY living /STATISTICS DESCRIPTIVES HOMOGENEITY WELCH /POSTHOC=GH ALPHA(.05).
ECHO 'Unflagged, n = 177  |  Rank test for UI  |  Grouping variable = gender (Gender)'.
NPAR TESTS /M-W=ui BY gender(1 2).
ECHO 'Unflagged, n = 177  |  Rank test for UI  |  Grouping variable = age2 (Age group)'.
NPAR TESTS /M-W=ui BY age2(0 1).
ECHO 'Unflagged, n = 177  |  Rank test for UI  |  Grouping variable = care2 (Self-care ability)'.
NPAR TESTS /M-W=ui BY care2(0 1).
ECHO 'Unflagged, n = 177  |  Rank test for UI  |  Grouping variable = educ (Education)'.
NPAR TESTS /K-W=ui BY educ(1 4).
ECHO 'Unflagged, n = 177  |  Rank test for UI  |  Grouping variable = income (Monthly income category)'.
NPAR TESTS /K-W=ui BY income(1 4).
ECHO 'Unflagged, n = 177  |  Rank test for UI  |  Grouping variable = living (Living arrangement)'.
NPAR TESTS /K-W=ui BY living(1 4).
REGRESSION /STATISTICS COEFF R ANOVA CI(95) /DEPENDENT ui /METHOD=ENTER pu peou its pv pr.
REGRESSION /STATISTICS COEFF R ANOVA CI(95) /DEPENDENT ui /METHOD=ENTER pu peou its pv pr_rev.
FILTER OFF.
EXECUTE.
DELETE VARIABLES keep_sens.
ECHO '08  |  Restore all 200 cases, save and reopen the data file'.
* 08 恢复 200 人，保留 21 个原始字段和 11 个派生字段。
FREQUENCIES VARIABLES=flag70.
DESCRIPTIVES VARIABLES=ui.
SAVE OUTFILE='zhou_analysis.sav' /KEEP=id gender agegrp educ income care living exper PU1 PU2 PU3 PEOU1 PEOU2 UI1 UI2 ITS1 ITS2 PV1 PV2 PR1 PR2 pu peou ui its pv pr pr_rev age2 care2 maxsame flag70.
GET FILE='zhou_analysis.sav'.
DISPLAY DICTIONARY.
DESCRIPTIVES VARIABLES=ui.
OUTPUT SAVE OUTFILE='zhou_analysis.spv'.
