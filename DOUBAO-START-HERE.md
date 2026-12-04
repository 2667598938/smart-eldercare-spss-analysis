# 豆包接手入口 · 2026-12-04

## 当前目标
完成《基于SPSS的智慧康养数据综合统计分析——老年人智能家居使用意愿及其影响因素研究》课程作业。200名受访者、2600条响应；正式数据已锁定，不重新选题或生成数据。

## 先读
- [教师任务书](docs/项目作业任务书.docx)：不少于100个案、3000字报告、真实IBM SPSS SAV/SPV和截图、5分钟答辩、评分表及查重/AIGC检测。
- [当前执行说明](docs/zhou/README_CN.md)、[新版变量字典](docs/zhou/variable_dictionary.csv)、[SPSS语法](scripts/zhou/run_in_spss.sps)、[Python复核程序](scripts/zhou/build.py)。
- [独立统计计算对账](output/tables/zhou/verification.json)及同目录统计表。
- [Word初稿](report/智慧康养统计分析_研究初稿.docx)、[答辩PPT](slides/智慧康养统计分析_答辩演示.pptx)。
- 旧docs目录下的变量字典和分析方案为历史候选，仅供对照；当前以docs/zhou为准。

## 本地数据准备
公开仓库不包含逐个案CSV、SAV或完整含数据ZIP。请使用用户交付的“智慧康养_豆包完整接手包.zip”，解压内层zhou_formal_v1.zip到C:\zhou_formal_v1（或修改语法中的CD）。其中含source.csv、demographics_numeric.csv、items_numeric.csv、analysis_numeric.csv及完整执行文件。原始source.csv SHA-256为a1bf4f077099603b4acb68794945899e43d75231d08b65dd5ee96a5a94e2ec37；200个案、每人13题、无缺失或重复id-item。来源：Zhou、Qian、Kaner (2024)，DOI 10.1371/journal.pone.0300574；数据入口 https://itemresponsewarehouse.org/tables/zhou_2024_smart_home_intention/ 。没有用户原文件时应从合法开放入口获取并核验，不得编造。
两张输入表来自同一调查，非两份独立来源。原始工作簿未逐字节核对；PR保留原编码，反向仅作敏感性分析。23例同选项质量标记不自动删除。

## 豆包执行任务（按顺序）
1. 在用户Windows电脑或学校机房使用合法授权IBM SPSS Statistics（26或以上）。不得使用破解版或绕过许可。记录实际版本；如已安装直接复用。
2. 在独立工作目录解压执行包；核对输入CSV和变量字典。打开run_in_spss.sps，调整CD，运行全部；逐条检查警告及错误，修正语法时保留版本差异。核查合并后200行，indemo/initem/idcount均为1；核对标签、值标签及尺度。
3. 真实执行描述统计、Welch t/ANOVA、Spearman相关、多元回归、信度、PAF斜交因子、K-means及敏感性分析；保留参数与实际软件输出。保存zhou_analysis.sav和zhou_analysis.spv，重新打开核验。
4. 对账：N=200、UI均值3.13、alpha=.907102、KMO=.909218、Bartlett χ²=1351.653 df=78、OLS R²=.522486。现有表为Python独立计算；SPSS常规OLS与HC3稳健推断、Games–Howell与Holm、聚类初始中心等差异须注明。不得为匹配预期值调整数据；如结果不同，追查并记录。
5. 截取实际SPSS变量视图、合并对账、各项分析和结果；按操作顺序编号；将截图插入Word、修订报告及PPT。用户本人核对理解、个人信息及评分表并实际完成复制比和AIGC检测（各≤30%）；不得伪造报告。
6. 核验SAV/SPV、截图、报告/PPT并回传用户；公开仓库仅提交允许公开的代码、说明和脱敏汇总证据。不要提交原始个案、派生个案、含身份信息截图或账号凭证。报告和PPT目前均为初稿，不声称实际SPSS已执行。完成后提供真实提交SHA、文件清单及核验结果。

## 统计注意
主分析200人；敏感性177人。全样本感知有用性和感知价值稳健p值显著，筛选后仍显著；组间差异对质量标记敏感；RESET提示模型设定不足；聚类部分重抽样不稳定；13题平行分析建议2因子，不是验证原六维模型。横截面便利样本不能作因果、全国代表性或预测准确率结论。

## 验收未完成
IBM SPSS安装/运行、SAV、SPV、真实操作截图、报告PPT最终修订、封面信息、评分表及查重/AIGC检测。严禁把Python计算称为SPSS结果。
