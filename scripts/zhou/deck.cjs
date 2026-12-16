// One source for the slide content, layout (points) and chart data.
// All input CSVs read here are numeric tables with unquoted delimiters.
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '../..');
const at = file => path.join(root, file);
const read = file => fs.readFileSync(at(file), 'utf8');
const {notes, source} = JSON.parse(read('slides/talk.json'));
const aggregate = file => read('output/tables/zhou/' + file);
function csv(name) {
  const [head, ...rows] = aggregate(name + '.csv').trim().split(/\r?\n/).map(r => r.split(','));
  return rows.map(r => {
    if (r.length !== head.length) throw Error('Unexpected CSV columns in ' + name);
    return Object.fromEntries(r.map((v,i) => [head[i], v !== '' && Number.isFinite(+v) ? +v : v]));
  });
}
const meta = JSON.parse(aggregate('verification.json'));
const ibm = JSON.parse(aggregate('ibm_checks.json'));
const counts = csv('ui_counts'), pairs = csv('intention_pairs');
const living = csv('group_descriptives').filter(r => r.group === 'living' && r.sample === 'all');
const groups = csv('group_sensitivity'), reg = csv('regression_recheck');
const rank = csv('spearman_rho').find(row => row[''] === 'ui');
const eig = csv('parallel_analysis'), selection = csv('cluster_selection');
const [high, low] = ibm.clusters, [pyHigh, pyLow] = csv('cluster_profiles');
const variables = ['pu','pv','peou','its','pr'];
const labels = ['感知有用性','感知价值','感知易用性','代际技术支持','隐私与安全原分'];
const model = (v,m='all_raw') => reg.find(r => r.variable === v && r.model === m);
const fmt = (v,n=3) => v.toFixed(n).replace('-','−');
const interval = (lo,hi) => fmt(lo) + ' 至 ' + fmt(hi);
const sum = items => items.reduce((a,b) => a+b, 0);
const holm = (variable,sample) => fmt(groups.find(r => r.variable===variable && r.sample===sample).p_holm,4);
const main = 9;
if (notes.length!==14 || sum(notes.map(n=>n.dur))!==300 ||
    notes.some((n,i)=>n.id!==i+1 || (i<main)!==(n.dur>0))) throw Error('Check the five-minute timeline');
if (meta.n!==200 || meta.flag70!==23 || meta.workbook_comparison.mismatches ||
    sum(counts.map(r=>r.n))!==200 || sum(counts.filter(r=>r.score>3).map(r=>r.n))!==95 ||
    pairs[2].UI2_3!==30 || pairs[3].UI2_2!==11 || pairs[1].UI2_4!==7 ||
    [high.n,low.n,pyHigh.n,pyLow.n].join()!=='151,49,173,27')
  throw Error('Source values changed. Recheck the captions and talk before exporting.');

const font = 'Noto Sans CJK SC';
const navy='102F42', ink='122F42', muted='405C6A', teal='006C65', rust='AC421E';
const gold='FFC26C', ice='D6E9EA', white='FFFFFF', paper='FCFBF7', warm='FCEBD8';
const pages=[];
let slide;
function text(value,x,y,w,h,pt=17,color=ink,bold=false,role='正文',align='left') {
  slide.items.push({kind:'text',value,x,y,w,h,pt,color,bold,role,align});
}
function picture(file,x,y,w,h,alt) {
  slide.items.push({kind:'image',file:at(file),x,y,w,h,alt});
}
function start(bg=paper) {
  const id=pages.length+1;
  slide={id,bg,items:[],hidden:id>main,notes:notes[id-1]};
  pages.push(slide);
}
function heading(topic,title,sub,foot) {
  start();
  const key=slide.hidden?'备答 '+String.fromCharCode(64+slide.id-main)+'    ':'';
  text(key+topic,44,18,745,23,13,teal,true,'Section');
  text(title,42,48,883,55,32,ink,true,'Title');
  text(sub,44,108,878,32,17,muted,false,'Subtitle');
  text(foot,44,496,826,25,10.5,muted,false,'Source');
  text(String(slide.id),880,495,36,26,12,muted,true,'Slide number','right');
}
const label = (s,x,y,w) => text(s,x,y,w,32,18,ink,true,'Panel heading');
function table(values,x,y,widths,rh,opts={}) {
  const {highlight=[],pt=17,hpt=15,align=[],mark}=opts;
  const rows=values.map((r,i)=>r.map((value,j)=>{
    const accent=highlight.includes(i);
    const cell={value:String(value),pt:i?pt:hpt,align:align[j]||(j?'right':'left'),
      color:!i?white:accent?teal:ink,fill:!i?navy:accent?'DDEFE8':i%2?'F0F3F1':paper,
      bold:!i||accent||!j};
    return Object.assign(cell,mark?.(i,j,value)||{});
  }));
  slide.items.push({kind:'table',x,y,w:sum(widths),h:rh*rows.length,widths,rh,rows});
}
function chart(type,x,y,w,h,labels,series,config) {
  slide.items.push({kind:'chart',type,x,y,w,h,labels,series,...config});
}
// 1. The night-light is an illustrative use case, not a survey item.
start(navy);
picture('slides/art/night.jpg',0,0,960,540,'夜间起身时，感应夜灯照亮过道。情境插画。');
text('齐齐哈尔工程学院信息学院     SPSS 数据分析',50,37,662,33,15,ice,true,'Course');
text('老年人用智能家居，',47,139,655,77,48,white,true,'Title');
text('看重什么？',47,216,588,83,55,gold,true,'Title continuation');
text('长三角 200 名老年人的问卷分析',51,326,595,40,22,white,false,'Subtitle');
text('基于SPSS的智慧康养数据综合统计分析',51,436,537,29,15,ice);
text('2026—2027 学年第一学期      指导教师  姜梦琪',51,471,545,29,14,ice);

// 2. The two input tables share one ID column.
heading('数据整合','2,600 条答题记录来自 200 位老人',
 '2023 年 3 月，研究者在长三角采用便利抽样，收回 236 份问卷，其中 200 份有效。',
 '资料来源为 Zhou 等（2024）的论文附件 S1 和同一调查的 Item Response Warehouse 长表。详见报告表 1、表 2 和图 9。');
table([['数据文件','行数','列数','每行的内容'],['人口特征表','200','8','编号和 7 项特征'],
 ['答题宽表','200','14','编号和 13 道题'],['按编号合并','200','21','两表共用一个编号'],
 ['最终分析文件','200','32','新增 11 个派生变量']],44,181,[150,78,71,200],51,
 {pt:16,hpt:15,align:['left','right','right','left'],highlight:[4]});
label('如何排除重复计数？',583,177,330);
text('两表按编号升序排列，再按编号',583,224,342,31,16.5);
text('配对。200 个编号均一一匹配。',583,255,343,31,16.5);
text('4,000 个值',581,305,336,63,35,teal,true);
text('与论文附件逐项比对，全部一致。',583,380,340,33,16.5);
text('SPSS 中将居住方式设为名义变量，单题设为有序变量，六项维度均分设为标度变量。',44,448,878,33,15.5,muted);

// 3. Keep the SPSS frequency output as documentary evidence.
heading('数据预处理','为什么保留 23 份集中作答的问卷？',
 '13 题均无缺失或越界值。若同一选项至少出现 10 次，就把这份问卷标记为集中作答。',
 '左图为 IBM SPSS Statistics 23 频率表。详见报告第二章。筛选仅用于复算，保存前恢复全部个案。');
picture('report/screens/A03.png',47,157,355,321.7,'SPSS 输出显示 23 人达到集中作答阈值，177 人未达到。');
text('11.5%',474,166,163,72,46,rust,true);
text('的问卷达到标记条件',650,191,270,39,18,ink,true);
text('23 人中有 14 人在全部 13 题选了同一项。',477,250,442,34,16.5,ink,true);
text('答案一致可能反映真实想法，单凭这条',477,305,442,32,17);
text('标记无法判定问卷无效。',477,336,442,32,17);
text('先分析全体 200 人，再用未标记的',477,397,442,32,18,teal,true);
text('177 人复算组间检验和回归。',477,430,442,32,18,teal,true);

// 4. Counts, not purchases. The nine bars use the same denominator.
heading('描述统计','95 人的使用意愿高于量表中点，占 47.5%',
 '购买意愿和分享意愿各计 1 至 5 分，两题取平均。全体均值为 3.13 分，标准差为 0.90 分。',
 '数据来自报告图 5、图 11 和表 4。问卷测量的是意愿，未记录实际购买。');
label('各意愿得分的人数（共 200 人）',44,173,536);
chart('count',39,217,525,219,counts.map(r=>String(r.score)),[{name:'人数（人）',values:counts.map(r=>r.n),color:teal}],
  {colors:counts.map(r=>r.score<3?'97AFB5':r.score===3?'C65A27':teal),max:56,step:10,format:'0',category:'意愿得分（分）',source:'ui_counts.csv，200 人，各分值频数'});
text('使用意愿得分（分）',45,441,516,27,14,muted,false,'Axis caption','center');
label('同样是 3 分，回答有何不同？',592,173,338);
table([['购买','分享','人数'],['3 分','3 分','30'],['4 分','2 分','11'],['2 分','4 分','7']],593,225,[104,104,108],42,
 {align:['right','right','right'],pt:16,hpt:15,highlight:[2,3]});
text('48 人中有 18 人给出相反评价，',593,413,332,29,16,teal,true);
text('回访时应分开问购买和分享。',593,444,330,29,16,teal,true);

// 5. Show both family-wise corrections alongside the complete-sample means.
heading('参数检验','换用未标记样本，两项组间差异均未达显著水平',
 '自理能力两组方差不齐（Levene p = 0.0067）。两组用 Welch t 检验，四组用 Welch 方差分析。',
 '数据来自报告表 5、表 6 和图 12 至图 16。Python 对每个样本的六项检验分别做 Holm 校正。');
label('按居住方式分组的意愿均分（满分 5 分）',44,171,480);
const homes=['独居','仅与配偶','仅与子女','与配偶及子女'];
const reverse=living.slice().reverse();
chart('means',38,211,460,215,reverse.map(g=>homes[g.code-1]+'（'+g.n+' 人）'),
 [{name:'意愿均分（分）',values:reverse.map(g=>+fmt(g.mean)),color:teal}],
 {colors:[teal,teal,teal,'C65A27'],max:5,step:1,format:'0.000',category:'居住方式和组内人数',source:'group_descriptives.csv，all 样本的 living 组，保留三位小数'});
label('两项组间检验的校正 p 值',527,171,390);
table([['分组依据','全部 200 人','未标记 177 人'],...['living','care2'].map((v,i)=>[i?'自理能力':'居住方式',holm(v,'all'),holm(v,'unflagged')])],
 527,224,[113,127,150],46,{pt:16,hpt:14,mark:(i,j)=>i&&j===1?{color:rust,bold:true}:{}});
text('其余四项在两种样本中均未达显著水平。',526,379,400,32,14.5,muted);
text('独居组均分最高，但只有 15 人。仅凭居住方式或自理能力很难判断个人意愿。',44,439,881,38,17.5,teal,true);

// 6. Juxtapose marginal ranks and conditional slopes, with uncertainty.
heading('相关与多元线性回归','有用性和价值评分越高，使用意愿也越高',
 '感知价值与意愿的秩相关最高。五项得分同时进入回归后，感知有用性的非标准化系数最大。',
 '数据来自报告表 7 和图 7。ρ 为 Spearman 秩相关系数，B 为非标准化系数。Python 补算 HC3 稳健区间和 RESET 检验。');
table([['解释变量','秩相关 ρ','B（200 人）','B（177 人）','200 人的 HC3 稳健 95% 区间'],
 ...variables.map((v,i)=>{const g=model(v);return [labels[i],fmt(rank[v]),fmt(g.B),fmt(model(v,'unflagged_raw').B),interval(g.CI_low,g.CI_high)];})],
 44,163,[173,114,146,146,293],40,{pt:16,hpt:14.5,highlight:[1,2]});
text('其余四项相同时，有用性每高 1 分，模型估计的意愿均值高 0.412 分。',44,416,879,34,18,teal,true);
text('全样本 R² = 0.522。RESET 检验提示可能存在非线性关系（p = 0.014）。',44,456,878,30,15.5,muted);

// 7. Use IBM pattern coefficients, which differ slightly from the Python reproduction.
heading('探索性因子分析','用途评价和使用意愿集中在同一因子上',
 'KMO = 0.909，Bartlett 检验 p < 0.001。主轴因子法提取两个因子，累计解释 52.496% 的方差。',
 '报告表 8、图 24 至图 27。表中节选直接斜交旋转后的 SPSS 模式矩阵。两因子的相关系数为 0.614。');
table([['题项（节选）','因子 1','因子 2'],['子女会指导使用','0.863','−0.137'],['容易学习操作','0.773','0.013'],
 ['更能满足需要','−0.067','0.708'],['愿意主动购买','0.266','0.541'],['愿向亲友分享','0.056','0.656']],
 44,180,[219,116,116],46,{pt:17,mark:(i,j)=>i&&j===(i<3?1:2)?{bold:true,color:i<3?teal:rust,fill:i<3?'DDEFE8':warm}:{}});
label('因子 1 主要反映使用条件与支持',535,180,391);
text('子女指导和操作难易的载荷较高。',535,225,395,32,16.5);
label('因子 2 同时包含用途和意愿',535,287,398);
text('“能满足需要”和“愿意购买”落在',535,333,391,32,16.5);
text('同一因子上。题意接近可能解释',535,365,393,32,16.5);
text('一部分回归关联。',535,397,391,32,16.5);

// A different background separates measurement of items from grouping respondents.
slide.bg=navy;
for (const o of slide.items) {
  if(o.kind==='text') o.color=o.color===muted?ice:o.role==='Section'||o.value.startsWith('因子 2')?gold:white;
  if(o.kind==='table') o.rows.forEach((row,i)=>row.forEach(c=>{
    if(c.fill===warm||c.fill==='DDEFE8')return;
    c.color=i?white:ice; c.fill=i?'1B4256':'28566A';
  }));
}

// 8. Unsupervised grouping excludes the outcome.
heading('K 均值聚类','同一批老人，两种聚类结果的低分组人数不同',
 '将回归中的五项解释变量标准化，用 K 均值法分成两类。使用意愿只在分组后比较。',
 '数据来自报告表 9、表 10 和图 28、图 29。Python 对两种划分复算的平均轮廓系数分别为 0.377 和 0.471。');
label('两种方法的分组人数（各 200 人）',44,174,512);
chart('stack',36,224,500,185,['Python 多起点','IBM SPSS'],
 [{name:'相对低分组（人）',values:[pyLow.n,low.n],color:rust},{name:'相对高分组（人）',values:[pyHigh.n,high.n],color:teal}],
 {max:200,step:50,format:'0',category:'K 均值聚类方法',source:'cluster_profiles.csv 和 ibm_checks.json。分组依据为五项标准分，不含使用意愿'});
label('SPSS 两组的意愿均分',574,174,355);
text(fmt(high.mean_scores.ui)+' 分',571,215,336,58,33,teal,true);
text('相对高分组，共 151 人',575,275,342,27,15.5,muted);
text(fmt(low.mean_scores.ui)+' 分',571,313,337,58,33,rust,true);
text('相对低分组，共 49 人',575,374,342,27,15.5,muted);
text('Python 尝试了 50 组初始中心。分组随算法设置而变，社区不宜用它决定试用资格。',44,434,880,39,17.5,teal,true);

// 9. Only the extra opportunity to try the device differs between arms.
start(navy);
picture('slides/art/morning.jpg',502.75,0,457.25,540,'老人亲手查看感应夜灯的开关。情境插画。');
text('社区试点建议',43,33,420,27,15,gold,true,'Section');
text('亲手试过的夜灯，',41,81,450,54,33,white,true,'Title');
text('一周后还在用吗？',41,136,450,57,33,white,true,'Title continuation');
text('从用途和费用入手',44,220,432,37,20,gold,true);
text('征得同意后随机分组，两组都听介绍，',44,262,443,31,16,white);
text('了解设备、安装和维护的首年总费用。',44,294,443,31,16,white);
text('其中一组再亲手试一次亮灯和关灯。',44,326,443,31,16,white);
text('第 7 天比较确认使用比例',44,380,440,36,20,gold,true);
text('确认仍在用的人数除以该组全部入组人数。',44,425,450,31,16,white);
text('单列拒绝试用、已停用和失访人数。',44,458,447,30,16,white);
text('本方案尚未实施。问卷没有追踪实际使用情况。',44,503,444,23,11,ice,false,'Source');

// 10–14 are hidden in slide-show mode and included in the review PDF.
heading('组间检验','全样本有两项均值差异在 Holm 校正后仍显著',
 '先比较均值。考虑到部分组偏离正态，再用秩检验补充核对，单独校正这六次秩检验。',
 '报告表 5 和图 12 至图 16。统计量和原始 p 均来自全样本。前三项为 Welch t 检验，后三项为 Welch 方差分析。');
const groupNames={gender:'性别',age2:'年龄',care2:'自理能力',educ:'学历',income:'月收入',living:'居住方式'};
table([['分组依据','Welch 统计量','原始 p','200 人校正 p','177 人校正 p'],
 ...Object.keys(groupNames).map((v,i)=>{
   const g=groups.find(r=>r.sample==='all'&&r.variable===v);
   return [groupNames[v],(i<3?'t':'F')+' = '+fmt(g.stat),fmt(g.p,4),fmt(g.p_holm,4),holm(v,'unflagged')];
 })],44,161,[145,179,135,201,212],39,{pt:16,hpt:15,highlight:[3,6]});
text('全样本秩检验校正后，居住方式 p = 0.0333，自理能力 p = 0.2743。',44,449,874,35,17,teal,true);

heading('回归诊断','两种标准误下，有用性和价值的区间均高于零',
 '全样本 F(5, 194) = 42.454，p < 0.001。R² = 0.5225，调整后 R² = 0.5102。',
 '报告表 7 和图 18 至图 22。SPSS 提供常规区间，Python 用 HC3 和 t 分布补算稳健区间。VIF 为方差膨胀因子。');
table([['解释变量','秩相关 ρ','B','SPSS 常规 95% 区间','HC3 稳健 95% 区间','VIF'],
 ...variables.map((v,i)=>{
   const g=model(v),delta=1.9722675325794563*g.SE_OLS;
   return [labels[i],fmt(rank[v]),fmt(g.B),interval(g.B-delta,g.B+delta),interval(g.CI_low,g.CI_high),fmt(g.VIF,2)];
 })],44,161,[154,92,78,230,231,87],41,{pt:15.5,hpt:14.5,highlight:[1,2]});
text('残差正态性检验 p = 0.536，异方差检验 p = 0.309，最大 VIF 为 2.76。',44,419,875,32,16);
text('仅看 177 名未标记者，R² 降至 0.376。模型的解释力随样本选择变化。',44,457,875,30,16.5,teal,true);

heading('操作路径','如何在 SPSS 中复核合并、计分和分析结果？',
 '使用 IBM SPSS Statistics 23。以受访者编号配对，使用意愿的变量名为 ui。',
 '报告各章列出操作路径和参数，附录 A 至 I 收录关键输出。筛选 flag70 = 0 后复算，取消筛选后应恢复 200 个案、32 个变量。');
table([['任务','菜单路径','关键设置'],
 ['合并','数据 › 合并文件 › 添加变量','两表按 id 升序排列，按 id 配对并检查匹配标记'],
 ['计分','转换 › 计算变量','ui = MEAN.2(UI1, UI2)，同选次数 ≥ 10 时标记'],
 ['描述','分析 › 描述统计 › 频率、交叉表','查看 ui 频率，以购买题为行、分享题为列'],
 ['组间检验','分析 › 比较均值','两组读不假定等方差行，多组选 Welch'],
 ['相关','分析 › 相关 › 双变量','选 Spearman，双侧检验'],
 ['回归','分析 › 回归 › 线性','五项同时输入，查看 95% 区间、VIF 和残差图'],
 ['因子','分析 › 降维 › 因子','13 题，主轴法提取 2 个因子，直接斜交旋转'],
 ['聚类','分析 › 分类 › K 均值聚类','五项标准分，2 类，最多迭代 100 次']],
 44,154,[103,291,478],36.5,{align:['left','left','left'],pt:14.5,hpt:15});

heading('原始交叉频数','48 人均分为 3 分，其中 30 人两题都选了 3 分',
 '每行代表购买评分，每列代表分享评分。表格中的数字为人数，两题得分之和为 6 的组合均分为 3 分。',
 '数据来自报告图 11。样本共 200 人。以 UI1 为行、UI2 为列，读取交叉表中的计数。');
table([['购买／分享','1 分','2 分','3 分','4 分','5 分'],...pairs.map(r=>[r.UI1+' 分',...Object.values(r).slice(1)])],
 44,178,[121,80,80,80,80,80],46,{align:Array(6).fill('center'),pt:17,
 mark:(i,j,v)=>i*j&&i+j===6&&v?{fill:i===3?'FBD193':warm,color:rust,bold:true}:{}});
label('另外 18 人怎么选？',612,179,311);
text('11 人',610,230,300,50,30,rust,true);
text('购买打 4 分，分享打 2 分。',612,288,310,32,17);
text('7 人',610,353,302,50,30,rust,true);
text('购买打 2 分，分享打 4 分。',612,409,313,32,17);

heading('模型选择','因子数和聚类数分别依据什么选择？',
 '因子分析关注题项之间的关系，聚类关注受访者之间的相似程度。两次选出“2”的依据不同。',
 '报告第四章（一）（二）和表 9。Python 做 1,000 次平行分析模拟，并为每个候选聚类数尝试 50 组初始中心。');
label('因子分析的实际特征值与随机参照',44,161,517);
chart('line',39,208,493,206,eig.map((_,i)=>String(i+1)),
 [{name:'实际特征值',values:eig.map(e=>e.observed),color:teal},{name:'随机特征值的第 95 百分位',values:eig.map(e=>e.random95),color:rust}],
 {max:7,step:2,format:'0',category:'特征值序号',source:'parallel_analysis.csv，13 个观测特征值与 1,000 次独立正态模拟参照'});
text('第 2 项为 1.471，略高于参照值 1.407。',44,420,490,29,15.5,teal,true);
text('从第 3 项起，实际值均低于参照值。',44,452,490,29,15.5);
label('多起点聚类的平均轮廓系数',572,161,353);
table([['候选类别数','平均轮廓系数'],...selection.map(r=>[r.k+' 类',fmt(r.silhouette)])],573,213,[152,190],37,
 {pt:15.5,hpt:15,highlight:[1]});
text('在这五种方案中，两类的系数最高。',573,446,350,31,15,teal,true);
module.exports={pages,notes,source,font,ink,navy,paper,white,muted,at};
