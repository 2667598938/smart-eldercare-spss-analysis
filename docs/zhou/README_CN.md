# 从源数据重建与复核

本项目使用 Zhou 等（2024）老年人智能家居意愿问卷。[原始资料及校验值](../../data/zhou_source.md)和[字段字典](variable_dictionary.csv)可与本地输出对照。

## 数据准备

在仓库根目录使用 Python 3.12 和 [requirements.txt](../../scripts/zhou/requirements.txt) 中的版本。用 `python scripts/zhou/build.py --download` 建立 `local/zhou/`。同名非空目录不会被覆盖。已下载数据时，改用 `python scripts/zhou/build.py local/raw/source.csv --xls local/raw/publisher.xls --out local/recheck`。如不传入 `--xls`，输出不会包含原工作簿的逐格比对。

`tables/` 保存汇总值。`zhou_prepared.sav` 为 pyreadstat 生成并重新读取的准备文件，回读检查 200×32 个值、变量名称、格式、标签、测量尺度和 23 组值标签。IBM 运行从两张 CSV 开始，按 [Windows 操作指南](SPSS实跑手册_Windows.md) 执行。

## 已完成的两套计算

1. Python 分析含 1,000 次平行分析、主轴因子与直接斜交旋转、五变量回归及 HC3 稳健标准误、Welch 与 Games–Howell 检验、Holm 校正、不同聚类数和子抽样稳定性。结果见[汇总目录](../../output/tables/zhou)。固定种子 20261204，聚类主模型每个 k 尝试 50 次初始化。
2. GNU PSPP 2.0.1 从原输入重新完成排序、合并、计分、描述统计、分组检验、平均秩相关、多元回归、信度、主轴因子提取与 K 均值分析。使用 `python scripts/zhou/pspp_check.py local/zhou local/pspp` 复跑，需已安装 `pspp` 和 `pspp-output`。输出目录必须为新目录。其 SPV、PDF 和 SAV 单独标识，以免与 IBM 输出混淆。
3. 两次运行的 6,400 格数据完全一致。六项多组 Welch 检验以组人数除以组方差作为权重独立复算，统计量、自由度及 p 值通过 1e-8 绝对误差核对。两次敏感性分析回归总自由度均为 176。秩相关采用并列平均秩的 Pearson 相关。GNU PSPP 此次仅核对未旋转的主轴因子解。两类聚类人数分别为 173 与 27、161 与 39，需保留这种差异。[复核记录](../../output/tables/zhou/PSPP_checks.json)列明辅助运行结果。

[IBM SPSS 语法](../../scripts/zhou/run_in_spss.sps)已在 IBM SPSS Statistics 23 中实际运行（见[实跑核验记录](SPSS实跑核验记录.md)）。报告图 1～4、图 8 为 IBM 操作界面截图，图 9～32 为 IBM SPSS 输出节选；GNU PSPP 的复核输出见[复核记录](../../output/tables/zhou/PSPP_checks.json)。不同软件须分别注明，答辩时据实介绍完成的步骤。

## 再现与检查

```sh
python -m unittest discover -s scripts/zhou -v
python scripts/zhou/figures.py
```

没有本地数据时个案核验测试将跳过。可将环境变量 `ZHOU_RUN` 指向已生成的运行目录。图表脚本从公开汇总表读取，需可用的中文字体，或将环境变量 `CJK_FONT` 指向中文 OTF 或 TTF 文件。输出图片在 `output/figures/`。若在其他平台复算，表格末位可因浮点舍入不同而变化。

个人版离线插图工具位于 [scripts/zhou/screens](../../scripts/zhou/screens)。完整下载目录并在本地打开 HTML。内含 JSZip 3.10.1 和原许可声明，实际处理不向网站上传报告。个人版 Word、输出和检测文件只应保留在个人目录。
