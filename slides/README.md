# 答辩材料

[PowerPoint](智慧康养统计分析_答辩演示.pptx)用于放映，[PDF](智慧康养统计分析_答辩演示.pdf)保留所有页面，方便检索。[逐页讲稿](../docs/zhou/五分钟逐页讲稿.md)中的第一段是口述稿，提示和来源供备课使用。

| 主讲页 | 内容 | 追问时可用的备答页 |
|---|---|---|
| 1 至 3 | 研究问题、合并和集中作答标记 | 12，SPSS 菜单与参数 |
| 4 | 使用意愿得分和两题分歧 | 13，完整交叉频数 |
| 5 | 两种样本的均值检验 | 10，六项检验及校正结果 |
| 6 | 相关、回归和模型限制 | 11，常规区间、稳健区间和 VIF |
| 7、8 | 因子结构与分组的稳定性 | 14，平行分析与轮廓系数 |
| 9 | 试点设计和第七天回访 | [报告第四章](../report/智慧康养统计分析_项目报告.pdf) |

## 重新生成

[页面内容和版式](../scripts/zhou/deck.cjs)读取[汇总表](../output/tables/zhou)、[讲稿数据](talk.json)、[两幅情境插画](art)和[集中作答频率表](../report/screens/A03.png)。主成分与主轴因子法的解释率不同，模式系数以[报告表 8 对应的 SPSS 输出](../report/screens/09.png)为准。更新数据时要同时检查标题、正文数字、备注和答辩练习。

在仓库根目录使用 Node.js 20 或更高版本。演示使用 Noto Sans CJK SC 字体。以下命令会向新文件导出内容相同的可编辑 PPTX，目标文件已存在时会停止。不同导出程序的版式、备注格式和内嵌表样式可能略有不同。

```sh
npm install --no-save --no-package-lock pptxgenjs@4.0.1 jszip@3.10.1
node scripts/zhou/build_deck.cjs defense.pptx
```

单独查看根据 JSON 生成的 Markdown 讲稿可运行 `node scripts/zhou/build_deck.cjs --script`。该操作使用 Node.js 内置模块，无需安装 npm 依赖。更新时间时须保证前 9 页合计 300 秒，第 10 至 14 页时长为 0。

在 PowerShell 中检查刚生成的演示文稿，使用以下命令。测试还会与仓库内的逐页讲稿和 Word 报告对照。

```powershell
$env:ZHOU_DECK = "defense.pptx"
python -m unittest discover -s scripts/zhou -p test_materials.py -v
Remove-Item Env:ZHOU_DECK
```

更新发布文件前，请在放映模式下核对主讲只显示 9 页。导出 PDF 时勾选包含隐藏幻灯片，检查总页数为 14。讲稿和 PPT 的时间均为排练建议，现场语速和停顿会影响时长。
