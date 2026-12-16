# 从源数据重建与复核

本项目使用 Zhou 等（2024）老年人智能家居意愿问卷。[原始资料及校验值](../../data/zhou_source.md)和[字段字典](variable_dictionary.csv)可与本地输出对照。

## 数据准备

在仓库根目录准备单独的 Python 3.12 环境，使用 [requirements.txt](../../scripts/zhou/requirements.txt) 中的版本。执行以下命令建立 `local/zhou/`。

```sh
python -m pip install -r scripts/zhou/requirements.txt
python scripts/zhou/build.py --download
python -m unittest discover -s scripts/zhou -v
```

同名非空目录不会被覆盖。已下载数据时，改用 `python scripts/zhou/build.py local/raw/source.csv --xls local/raw/publisher.xls --out local/recheck`。如不传入 `--xls`，输出不会包含原工作簿的逐格比对。

`tables/` 保存汇总值。`zhou_prepared.sav` 为 pyreadstat 生成并重新读取的准备文件，回读检查 200×32 个值、变量名称、格式、标签、测量尺度和 23 组值标签。IBM 运行从两张 CSV 开始，按 [Windows 操作指南](SPSS实跑手册_Windows.md) 执行。

## 如何区分三套结果

| 软件 | 工作内容 | 两类人数（相对高分组、低分组） |
|---|---|---|
| IBM SPSS Statistics 23 | 按[语法](../../scripts/zhou/run_in_spss.sps)合并两表、计分、描述统计、分组检验、Spearman 相关、多元回归、信度、主轴因子分析、K 均值聚类与敏感性分析。见[实跑核验记录](SPSS实跑核验记录.md) | 151、49 |
| Python | 校验源数据、复算主要结果，补充 Holm 校正、HC3 稳健区间、RESET 检验、1,000 次平行分析、轮廓系数和子抽样稳定性。见[汇总表](../../output/tables/zhou) | 173、27 |
| GNU PSPP 2.0.1 | 从两张输入表交叉检查，因子分析仅核对未旋转的主轴因子解。见[辅助核验记录](../../output/tables/zhou/PSPP_checks.json) | 161、39 |

聚类统一使用五项解释变量的标准分，使用意愿仅用于分组后的描述。Python 固定种子 20261204，每个 k 尝试 50 组初始中心。不同软件的初始中心和算法设置可能不同，报告表 10 和答辩第 8 页的 SPSS 结果应查 IBM 输出。

在公开版报告中，图 1 用合并后的有效个案数和缺失值汇总代替逐人数据视图。图 2～4、图 8 为操作界面，图 5～7 为根据汇总值绘制的统计图，图 9～32 为 IBM SPSS 输出节选。

核对 IBM 分析文件时，比较 200×32 个值，确认两次敏感性回归总自由度均为 176，并检查最后是否恢复了 200 个案。Python 建表时的 `verification.json` 仅记录该步骤，IBM 运行结果另见上述实跑核验记录。

## 再现与检查

```sh
python -m unittest discover -s scripts/zhou -v
python scripts/zhou/figures.py
```

没有本地数据时个案核验测试将跳过。可将环境变量 `ZHOU_RUN` 指向已生成的运行目录。图表脚本从公开汇总表读取，需可用的中文字体，或将环境变量 `CJK_FONT` 指向中文 OTF 或 TTF 文件。输出图片在 `output/figures/`。若在其他平台复算，表格末位可因浮点舍入不同而变化。

如需单独复跑 GNU PSPP，安装 `pspp` 和 `pspp-output` 后执行 `python scripts/zhou/pspp_check.py local/zhou local/pspp`。输出目录须为新目录。

个人版离线插图工具位于 [scripts/zhou/screens](../../scripts/zhou/screens)。完整下载目录并在本地打开 HTML。内含 JSZip 3.10.1 和原许可声明，实际处理不向网站上传报告。个人版 Word、输出和检测文件只应保留在个人目录。
