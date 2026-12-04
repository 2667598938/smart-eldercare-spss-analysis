# IBM SPSS 实跑手册（Windows）

本手册用于在**已获正版授权**的 IBM SPSS Statistics（26 及以上桌面版）中执行 `scripts/zhou/run_in_spss.sps`，采集合规证据，并把结果回传给助手完成报告与 PPT 定稿。全程约 60–90 分钟。

## 〇、前置确认

| 项 | 要求 |
|---|---|
| 软件 | IBM SPSS Statistics 26 / 27 / 28 / 29 桌面版，学校机房或自购授权 |
| 授权 | 必须为正版；不得使用破解版或共享号 |
| 环境 | Windows 10/11；关闭杀毒软件对 .sav 写入的锁定 |
| 记录 | 打开 帮助 → 关于，记下版本号与 build 号，写进报告第三章开头 |

## 一、准备目录

1. 解压 `zhou_formal_v1.zip` 到 `C:\zhou_formal_v1`，确认目录下有：`source.csv`、`demographics_numeric.csv`、`items_numeric.csv`、`analysis_numeric.csv`、`run_in_spss.sps`。
2. 核对 `source.csv` 的 SHA-256 应为 `a1bf4f077099603b4acb68794945899e43d75231d08b65dd5ee96a5a94e2ec37`（PowerShell：`Get-FileHash source.csv -Algorithm SHA256`）。
3. 另建输出目录 `C:\zhou_out`，避免覆盖。

## 二、打开语法并改路径

1. SPSS 菜单：文件 → 打开 → 语法，选择 `run_in_spss.sps`。
2. 把首行 `CD "C:\zhou_formal_v1".` 改为实际解压路径（反斜杠、结尾带英文句点）。
3. 若语法文件提示编码问题，另存为 UTF-8 后再打开；`SET UNICODE=ON.` 必须在首行区域。

## 三、分段执行（不要一次性 Run All）

按下列段落依次选中执行，每段核对通过再继续。出错时只回退当前段，不要带着错误往下跑。

| 段 | 内容 | 通过标准 |
|---|---|---|
| 1 | `GET DATA` 导入两份 CSV、`SORT CASES`、`SAVE` | 两个 .sav 生成，个案数各 200 |
| 2 | `MATCH FILES`、`FREQUENCIES indemo initem`、`AGGREGATE`、`FREQUENCIES idcount` | indemo/initem 全为 1；idcount 全为 1；N=200 |
| 3 | `VARIABLE LABELS / LEVEL / VALUE LABELS` 全部标签段 | 变量视图标签、值标签、度量尺度齐全 |
| 4 | `COMPUTE`/`COUNT`/`maxsame`/`flag70`、`FREQUENCIES`、`DESCRIPTIVES` | 描述统计中 UI 均值 3.13 左右；flag70 计 23 人 |
| 5 | `EXAMINE`、三个 `T-TEST`、三个 `ONEWAY` | Welch t 自由度为小数；ONEWAY 输出 Levene 与 Welch |
| 6 | 七条 `RELIABILITY`、`NONPAR CORR`、`REGRESSION` | α=.907；回归 R²≈.522、VIF、DW、残差图齐全 |
| 7 | `FACTOR`、`DESCRIPTIVES /SAVE`、`QUICK CLUSTER`、`MEANS` | KMO≈.909、Bartlett χ²≈1351.653（df=78）；两类人数 |
| 8 | 敏感性段（`keep_sens`/`FILTER`）两条回归、`FILTER OFF` | 频数显示 177/23；两模型 n 均为 177 |
| 9 | `SAVE OUTFILE='zhou_analysis.sav'`、`OUTPUT SAVE OUTFILE='zhou_analysis.spv'` | 两个文件落盘且能重新打开 |

## 四、截图清单（按此编号插入报告）

| 编号 | 截图内容 | 用途 |
|---|---|---|
| 图 1 | 变量视图（滚动到标签与值标签列） | 证明变量属性规范（评分 20%） |
| 图 2 | 数据视图前 20 行 + 变量数 | 证明合并结果 |
| 图 3 | `indemo`/`initem`/`idcount` 频数输出 | 证明合并核对 |
| 图 4 | 描述统计表（六个均值变量） | 描述性统计 |
| 图 5 | 性别组 Welch t 检验 | 参数检验 |
| 图 6 | 自理能力组 Welch t 检验 | 参数检验 |
| 图 7 | 居住方式 Welch 方差分析 + Games-Howell | 参数检验 |
| 图 8 | Spearman 相关矩阵 | 相关分析 |
| 图 9 | 回归系数表（含 VIF）与模型摘要 | 回归分析 |
| 图 10 | 残差散点图与 P-P 图 | 回归前提检验 |
| 图 11 | KMO/Bartlett 表与旋转后模式矩阵 | 因子分析 |
| 图 12 | 聚类初始中心、最终中心、各类人数 | 聚类分析 |
| 图 13 | 敏感性回归（177 人）两模型摘要 | 稳健性 |

截图要求：只截输出窗口内容，不出现账号、桌面其他窗口、文件名含个人信息的路径；分辨率足够看清数字；每张保存为 PNG，命名 `fig01_variable_view.png` 这样的格式。

## 五、保存与回传

1. 输出窗口：文件 → 另存为 → `zhou_analysis.spv`（若 `OUTPUT SAVE` 未识别，用此方式）。
2. 数据窗口：文件 → 另存为 → `zhou_analysis.sav`，勾选“写入变量标签”。
3. 关闭并重新打开两个文件，确认能正常打开、变量数与个案数正确。
4. 回传清单：`zhou_analysis.sav`、`zhou_analysis.spv`、13 张截图、版本号截图。
5. **不要把 .sav/.spv/截图提交到公开仓库**，用私聊或私有渠道回传。

## 六、常见错误处理

| 现象 | 原因 | 处理 |
|---|---|---|
| 中文变量名乱码 | 语法文件编码不是 UTF-8 | 另存为 UTF-8（含 BOM），重开 |
| `WELCH` 子命令报错 | 版本低于 27 | 记录版本；改用 `UNIANOVA` 或跳过该子命令，Welch 结果注明由独立计算补充 |
| `OUTPUT SAVE` 报错 | 命令不被识别 | 改用 文件→另存为 .spv |
| `MATCH FILES` 后 N≠200 | 未排序或 id 类型不一致 | 检查两表 id 均为数值 F8.0，先 `SORT CASES BY id` 再合并 |
| `QUICK CLUSTER` 人数与 Python 不同 | 初始中心算法不同 | 属正常差异，记录初始中心与迭代次数，不作一致性要求 |
| 保存 .sav 提示文件被占用 | 杀毒软件或已打开同名文件 | 关闭占用后另存新名 |

## 七、跑完后交给助手的内容

1. `zhou_analysis.sav`、`zhou_analysis.spv`；
2. 13 张截图；
3. SPSS 版本号与 build 号；
4. 每一步与预期值不一致的地方（如有），连同输出原文位置。

助手据此替换报告与 PPT 中的 Python 基线数字，补齐截图编号，并逐项对照教师任务书验收。
