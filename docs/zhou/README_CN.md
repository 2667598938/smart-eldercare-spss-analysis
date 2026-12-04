# 智慧康养 SPSS 正式执行包 V1

题目：基于SPSS的智慧康养数据综合统计分析——老年人智能家居使用意愿及其影响因素研究。

## 证据边界
- source.csv 为用户提供的 Item Response Warehouse 规范化长表，200个案、2600条响应。与出版社原始Excel尚未逐字节比对。原论文：Zhou C, Qian Y, Kaner J (2024), PLOS ONE 19(3):e0300574, DOI:10.1371/journal.pone.0300574。数据入口：https://itemresponsewarehouse.org/tables/zhou_2024_smart_home_intention/ 。公开许可与署名参见原论文与仓库。
- demographics_numeric.csv 与 items_numeric.csv 是同一调查拆分出的两个同源表，非独立调查。按id排序后合并。所有原始响应保留，变量编码见variable_dictionary.csv。
- 统计结果是真实Python计算，不是SPSS结果。run_in_spss.sps 已静态检查关键命令，尚未在IBM SPSS实际运行。当前环境未安装SPSS、PSPP或pyreadstat，不能生成已核验的SAV/SPV。
- PR原始方向保留，同时构造pr_rev=6-pr作为方向敏感性检查。公开数据原方向总体α=0.9071，再反向后为0.7614；不得根据这一现象声称已确定原始Excel方向。原文说明反向处理，存在不确定性，PR方向不作实质解释。
- 原论文的70%同选项剔除规则在现有数据仍标记23人（包括14名完全同选项者）。全样本作为主分析，177人作为敏感性分析。不能直接将23人认定为造假或自动剔除。

## Windows SPSS操作（建议26或以上桌面版）
1. 把整个ZIP解压到 C:\\zhou_formal_v1，保持文件同目录。另建空的工作目录避免覆盖以前输出。
2. 打开IBM SPSS Statistics；文件→打开→语法，选择run_in_spss.sps。修改首行CD路径为实际解压目录。运行→全部；若存在错误，先处理错误，不继续引用后续输出。
3. 数据编辑器：检查200行、编号唯一；输出中indemo、initem、idcount均应为1（每项200）。变量视图核对标签、值标签和尺度。保存zhou_analysis.sav。
4. 查看各段输出，核对下列预期值。结果查看器保存zhou_analysis.spv；不能用文本或截图代替SPV。SPSS标准OLS p值、Games–Howell事后比较、聚类初始化可能和Python辅助计算不同，必须分别注明。
5. 保存本人在SPSS软件中真实操作截图：变量视图、合并对账、描述统计、独立样本检验、Welch ANOVA、相关矩阵、回归模型和残差图、KMO/Bartlett与模式矩阵、聚类中心和人数。按实际操作顺序编号。
6. 把SAV、SPV和真实截图上传以核对最终报告。检测报告与评分表必须由本人实际取得，不能凭空生成。

## 预期对账值（Python独立计算）
N=200；UI均值3.13；总体α=.907102；KMO=.909218；Bartlett χ²=1351.653、df=78；OLS R²=.522486、调整R²=.510179。模型五项B：PU=.411609、PEOU=.136018、ITS=.015781、PV=.221197、PR=.051293。排除质量标记后R²=.375700。聚类K=2的Python轮廓系数=.470955，SPSS的类别编号和人数不一定完全相同。

## 新增复核结论
- HC3稳健t推断：全样本PU及PV显著，177人敏感性仍显著；反转PR仅改变其系数符号及截距，不改变模型拟合。
- BP检验p=.309，残差Shapiro p=.536；不能证明方差齐性或正态性。RESET HC3 p=.014，提示线性模型可能遗漏非线性或其他结构。将该模型定位为探索性关联模型，不作预测或因果保证。
- 六项组间检验Holm校正：全样本自理能力p=.043、居住方式p=.008；177人样本分别为.573和.071，结论对质量筛选敏感。
- 聚类50次80%子抽样，ARI中位数1.000、10%分位数.434、最小.189，部分重抽样不稳定，不能作为确定性人群标签。
- 13题相关矩阵平行分析推荐2因子；现有数据维度与原TAM六构念不完全对应。模式矩阵不代表独立验证；二题量表信度及方向需要谨慎解释。

## 文件
build.py：数据转换与核验、补充诊断、SPSS语法生成。复现：安装 numpy pandas scipy statsmodels scikit-learn，执行 python build.py source.csv。此前统计结果放在 pilot_tables（含原方向主分析、因子载荷与轮廓系数）。请以本轮 regression_recheck.csv 的 HC3 t 分布 p值为新版推断口径。说明、表格、语法均不得视为已经通过实际SPSS验证。
