# 基于SPSS的智慧康养数据综合统计分析

**居家养老场景下老年人智能家居使用意愿及其相关因素研究**

社区上门介绍感应夜灯时，先让老人亲手试用、说清第一年的费用，是否值得一试？本项目对长三角地区 200 名老年人的公开问卷做二次分析，区分使用意愿、实际购买和持续使用，并给出可用一周随访检验的服务建议。

[课程任务书](docs/项目作业任务书.docx) · [公开版 Word](report/智慧康养统计分析_项目报告.docx) · [报告 PDF](report/智慧康养统计分析_项目报告.pdf) · [答辩演示](slides/智慧康养统计分析_答辩演示.pptx) · [Windows 运行指南](docs/zhou/SPSS实跑手册_Windows.md) · [SPSS 语法](scripts/zhou/run_in_spss.sps)

**公开版与课程提交版**　这里提供脱敏的报告、演示文稿、讲稿、操作截图、程序和汇总结果。含个人信息的课程提交包、逐人数据及 IBM SPSS 生成的 `.sav`、`.spv` 仅保留在本机。学校的文字复制比与 AIGC 检测报告尚未取得。

## 目前可以核对的结果

![200人使用意愿得分频数图](output/figures/ui_distribution.png)

- 使用意愿由购买及分享两题的均值得到。200 人的均值为 3.130 分，95 人高于量表中点，48 人恰好 3 分。
- [交叉频数](output/tables/zhou/intention_pairs.csv)显示，均分 3 分的 48 人中，30 人两题都选 3 分，11 人给购买打 4 分、分享打 2 分，另 7 人恰好相反。
- 全样本中，居住方式和自理能力两项组间检验经 Holm 校正后达到 0.05 水平。去掉集中作答标记个案后，两项校正值分别为 0.0711 和 0.5728，结论对样本选择敏感。
- 同时纳入五项得分时，感知有用性和感知价值与意愿的关联较稳定。线性模型可能遗漏非线性关系，不能从这一次问卷推断因果或本地购买率。
- IBM SPSS 主轴因子法提取两个因子，累计解释 52.496% 的方差。K 均值聚类得到 151 人和 49 人两组。Python 尝试 50 组初始中心后得到 173 人和 27 人，分组对初始条件敏感。

[数据来源](data/zhou_source.md)记录了两份同源材料的 4,000 个值如何逐项核对。[实跑核验记录](docs/zhou/SPSS实跑核验记录.md)说明了 IBM SPSS Statistics 23 的主要统计分析及输出核验。Python 补算 Holm 校正、HC3 稳健区间、平行分析和轮廓系数等。GNU PSPP 仅用于交叉检查。

## 按评分项查找材料

| 评分项 | 比例 | 已有材料 | 实跑或答辩时核对 |
|---|---:|---|---|
| 数据文件建立与整合 | 20% | 报告表 1～3、[变量字典](docs/zhou/variable_dictionary.csv)、语法第 01～02 段 | 两张表按编号排序并合并。200 个案，21 个原始字段，最终 32 个变量 |
| 数据预处理与统计方法运用 | 30% | [分析方案](docs/分析方案.md)、语法第 02～08 段、[复核表](output/tables/zhou) | 核对质量标记、检验前提、两次筛选回归、因子与聚类结果 |
| 结果解读与报告质量 | 30% | Word 四章正文、10 张统计表、4 张界面截图、3 幅统计图、25 张 SPSS 输出截图、文献与评分表 | 图 1～32 已嵌入，课程提交前另附两份学校检测报告 |
| 答辩表现 | 20% | 9 页主讲、3 页隐藏备答页、逐页备注、[答辩练习](docs/zhou/答辩练习.md) | 用约 5 分钟解释处理依据、本人实际操作、局限和服务建议 |

## 答辩演示

从第 1 页的感应夜灯讲到第 9 页的一周回访。第 10 至 12 页分别为六项组间检验、回归诊断与操作复核，正常放映时隐藏。插画用于说明假设的试点情境，问卷没有记录夜灯实际使用情况。

[下载 PowerPoint](https://github.com/2667598938/smart-eldercare-spss-analysis/raw/refs/heads/main/slides/智慧康养统计分析_答辩演示.pptx) · [含备答页的 PDF](slides/智慧康养统计分析_答辩演示.pdf) · [五分钟逐页讲稿](docs/zhou/五分钟逐页讲稿.md) · [答辩练习](docs/zhou/答辩练习.md)

若需重新导出，在本地副本安装 `npm install --no-save --no-package-lock pptxgenjs@4.0.1 jszip@3.10.1`，运行 `node scripts/zhou/build_deck.cjs defense.pptx`。输出路径须为新文件。程序读取[演示内容](slides/talk.json)、[汇总表](output/tables/zhou)与 `slides/art` 中的情境插画。修改汇总结果后须同步更新演示内容，重新运行下方测试。

## 运行

**第一步，准备数据。** 建议使用 Python 3.12 和独立虚拟环境。在仓库根目录执行以下命令，从公开来源建立本地运行目录并核对材料。

```sh
python -m pip install -r scripts/zhou/requirements.txt
python scripts/zhou/build.py --download
python -m unittest discover -s scripts/zhou -v
```

程序要求目标目录为空，以便保留既有输出。也可使用已核对的两份原文件离线重建。

```sh
python scripts/zhou/build.py local/raw/source.csv --xls local/raw/publisher.xls --out local/second
```

**第二步，在 IBM SPSS 中执行。** 在 Windows 上双击生成目录中的 `start.cmd`（默认位于 `local/zhou/`）。在新的 SPSS 会话中打开脚本创建的 `run_日期时间` 文件夹内的 `run_in_spss.sps`，确认工作目录指向该文件夹，选择“运行 → 全部”。详见[操作指南](docs/zhou/SPSS实跑手册_Windows.md)。

**第三步，核对结果。** 运行目录中的 `zhou_analysis.sav` 应有 200 行、32 列，`zhou_analysis.spv` 中使用意愿均值应为 3.130。第一步产生的 `zhou_prepared.sav` 由 pyreadstat 写入并回读，仅供准备与核对。详见[复核说明](docs/zhou/README_CN.md)。

作业要求个人独立完成，文字复制比和 AIGC 检测率均须不超过 30%，以学校出具的结果为准。
