# 数据来源与逐项比对

Zhou C, Qian Y, Kaner J. A study on smart home use intention of elderly consumers based on technology acceptance models. *PLOS ONE*, 2024, 19(3), e0300574. [原论文](https://doi.org/10.1371/journal.pone.0300574)。

| 资料 | 用途 | SHA-256 |
|---|---|---|
| [论文附件 S1](https://doi.org/10.1371/journal.pone.0300574.s001) | 200 行的原始宽表 | `45eb3f52b489a6e09b62f4b59a1851ccb96e8ad94aad067d32ae740a05ca3627` |
| [Item Response Warehouse](https://itemresponsewarehouse.org/tables/zhou_2024_smart_home_intention/) | Redivis v37_0 的 2,600 行长表 | `a1bf4f077099603b4acb68794945899e43d75231d08b65dd5ee96a5a94e2ec37` |

原调查于 2023 年 3 月在长三角地区开展，采用便利抽样。问卷 236 份，有效 200 份。长表和宽表都记录这 200 人，不能相加。通过 `id` 排序逐格比较，200 个编号均匹配，1,400 格基本信息和 2,600 格题项回答的差异为 0。两份文件格式不同，分别固定各自的哈希值。复核结果见 [verification.json](../output/tables/zhou/verification.json)。

同值只能说明两份文件记录一致，不能证明数据发布前的所有计分操作。PR 维度保留原始分值并另做方向敏感性分析。月收入最高档沿用来源的“高于 3001 元”，不擅自改变边界。数据再使用应保留原研究者与整理者署名，并遵循相应来源的条款。个案级文件和包含本机路径的输出均留在本地。
