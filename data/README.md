# 数据目录

请先阅读[数据来源和校验记录](zhou_source.md)。从仓库根目录运行 `python scripts/zhou/build.py --download` 会把两份原文件保存在 `local/raw/`，并在 `local/zhou/` 生成运行材料。早期预留的 raw、processed 目录不参与运算。

- `source.csv` 每行是一人一道题。原始数据不改写。
- `publisher.xls` 按编号与长表核对 7 项个人特征和 13 项回答。
- `demographics_numeric.csv` 与 `items_numeric.csv` 是经编码的两张同源输入表。两者都含 id。
- `analysis_numeric.csv` 与 `zhou_prepared.sav` 可供交叉检查。两张输入表才是 SPSS 合并的起点。
- 完整[字段与编码](../docs/zhou/variable_dictionary.csv)可供逐项核对，公开目录只保留[汇总统计](../output/tables/zhou)。
