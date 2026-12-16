# 基于SPSS的智慧康养数据综合统计分析

**居家养老场景下老年人智能家居使用意愿及其相关因素研究**

社区上门介绍感应夜灯时，先让老人亲手试用、说清第一年的费用，是否值得一试？本项目对长三角地区 200 名老年人的公开问卷做二次分析，区分使用意愿、实际购买和持续使用，并给出可用一周随访检验的服务建议。

[课程任务书](docs/项目作业任务书.docx) · [Word 报告](report/智慧康养统计分析_项目报告.docx) · [答辩演示](slides/智慧康养统计分析_答辩演示.pptx) · [Windows 运行与截图指南](docs/zhou/SPSS实跑手册_Windows.md) · [SPSS 语法](scripts/zhou/run_in_spss.sps)

## 目前可以核对的结果

![200人使用意愿得分频数图](output/figures/ui_distribution.png)

- 使用意愿由购买及分享两题的均值得到。200 人的均值为 3.130 分，95 人高于量表中点，48 人恰好 3 分。
- [交叉频数](output/tables/zhou/intention_pairs.csv)显示，均分 3 分的 48 人中，30 人两题都选 3 分，11 人给购买打 4 分、分享打 2 分，另 7 人恰好相反。
- 全样本中，居住方式和自理能力两项组间检验经 Holm 校正后达到 0.05 水平。去掉集中作答标记个案后，两项校正值分别为 0.0711 和 0.5728，结论对样本选择敏感。
- 同时纳入五项得分时，感知有用性和感知价值与意愿的关联较稳定。线性模型可能遗漏非线性关系，不能从这一次问卷推断因果或本地购买率。
- [公开来源与文件校验](data/zhou_source.md)记录了两份同源材料逐格比对的结果。两份材料共对应 200 人。Python 主分析、GNU PSPP 2.0.1 与 IBM SPSS Statistics 23 均已实跑并复核。报告图 1～4、图 8 为 IBM SPSS 界面截图，图 9～32 为 SPSS 输出节选。学校检测需本人完成。

## 按评分项查找材料

| 评分项 | 比例 | 已有材料 | 实跑或答辩时核对 |
|---|---:|---|---|
| 数据文件建立与整合 | 20% | 报告表 1～3、[变量字典](docs/zhou/variable_dictionary.csv)、语法第 01～02 段 | 两张表按编号排序并合并。200 个案，21 个原始字段，最终 32 个变量 |
| 数据预处理与统计方法运用 | 30% | [分析方案](docs/分析方案.md)、语法第 02～08 段、[复核表](output/tables/zhou) | 核对质量标记、检验前提、两次筛选回归、因子与聚类结果 |
| 结果解读与报告质量 | 30% | Word 四章正文、10 张统计表、3 幅统计图、24 张 SPSS 输出截图、文献与评分表 | 逐项核对统计量，真实截图已按顺序嵌入（图 1～32），附两份学校检测报告 |
| 答辩表现 | 20% | 9 页主讲、3 页隐藏备答页、逐页备注、[答辩练习](docs/zhou/答辩练习.md) | 用约 5 分钟解释处理依据、本人实际操作、局限和服务建议 |

## 答辩演示

从第 1 页的感应夜灯讲到第 9 页的一周回访。第 10 至 12 页分别为六项组间检验、回归诊断与操作复核，正常放映时隐藏。插画用于说明假设的试点情境，问卷没有记录夜灯实际使用情况。

[下载 PowerPoint](https://github.com/2667598938/smart-eldercare-spss-analysis/raw/refs/heads/main/slides/智慧康养统计分析_答辩演示.pptx) · [逐页讲稿和八个问题](docs/zhou/答辩练习.md)

若需重新导出，在本地副本安装 `npm install --no-save --no-package-lock pptxgenjs@4.0.1 jszip@3.10.1`，运行 `node scripts/zhou/build_deck.cjs defense.pptx`。输出路径须为新文件。程序读取 [演示内容](slides/talk.json) 与 `slides/art` 中的情境插画。修改汇总结果后须同步更新演示内容，重新运行下方测试。

## 运行

**已有个人运行包**时，先完整解压。Windows 上双击 `zhou/start.cmd`，在 IBM SPSS Statistics 语法编辑器选择“运行 → 全部”。如果没有启动软件，手动打开新建的 `run_日期时间` 目录中的语法文件。完整过程见[操作指南](docs/zhou/SPSS实跑手册_Windows.md)。

**只有本仓库**时，按以下命令从公开来源建立本地目录。建议使用 Python 3.12 和独立虚拟环境。在仓库根目录执行。

```sh
python -m pip install -r scripts/zhou/requirements.txt
python scripts/zhou/build.py --download
python -m unittest discover -s scripts/zhou -v
```

程序要求目标目录为空，以便保留既有输出。也可使用已核对的两份原文件离线重建。

```sh
python scripts/zhou/build.py local/raw/source.csv --xls local/raw/publisher.xls --out local/second
```

默认在 `local/zhou` 生成两张输入表、语法、Windows 启动脚本、准备版 SAV、变量字典和汇总表。准备版 SAV 已使用 pyreadstat 写入并回读，供预览与核对。完成作业时应保留实际在 IBM SPSS 中生成的 `zhou_analysis.sav` 与 `zhou_analysis.spv`。脚本和数据的校验范围见[复核说明](docs/zhou/README_CN.md)。

公开仓库不收录个人封面、个案级文件、软件原始输出和学校检测报告。作业要求独立完成，文字复制比和 AIGC 检测率均须不超过 30%，以学校出具的结果为准。
