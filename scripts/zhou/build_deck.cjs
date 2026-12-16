// Node 20+, pptxgenjs@4.0.1, jszip@3.10.1.
// Run with a new output path, e.g. node scripts/zhou/build_deck.cjs defense.pptx
const fs=require('node:fs'), path=require('node:path'), Pptx=require('pptxgenjs'),JSZip=require('jszip');
const src=path.resolve(__dirname,'../..');
const output=process.argv[2];
if (!output || path.extname(output).toLowerCase() !== '.pptx') {
  throw new Error('Specify a new output .pptx path');
}
const {notes,source,ibm:cmp}=JSON.parse(fs.readFileSync(path.join(src,'slides/talk.json'),'utf8'));
// The published tables used below have no quoted fields containing commas.
const csv=name=>fs.readFileSync(path.join(src,'output/tables/zhou',name+'.csv'),'utf8').trim().split(/\r?\n/).map(l=>l.split(','));
function records(name){let [hdr,...row]=csv(name);return row.map(r=>Object.fromEntries(r.map((v,i)=>[hdr[i],v!==''&&isFinite(v)?Number(v):v])))}
const rows=records('ui_counts'), cross=csv('intention_pairs').slice(1),groups=records('group_sensitivity'),living=records('group_descriptives').filter(r=>r.sample==='all'&&r.group==='living'),models=records('regression_recheck'),rho=records('spearman_rho').find(r=>r['']==='ui'), eig=records('parallel_analysis'),clusters=records('cluster_profiles'),sel=records('cluster_selection'),meta=JSON.parse(fs.readFileSync(path.join(src,'output/tables/zhou/verification.json'),'utf8'));
const sum=x=>x.reduce((a,b)=>a+b,0),fmt=(x,n=3)=>x.toFixed(n).replace('-','−'), model=(v,s='all_raw')=>models.find(a=>a.model===s&&a.variable===v);
if(cmp.lo!==49||cmp.hi!==151||sum(rows.map(r=>r.n))!==200||sum(rows.filter(r=>r.score>3).map(r=>r.n))!==95||cross[2][3]!=='30'||cross[3][2]!=='11'||cross[1][4]!=='7'||meta.workbook_comparison.mismatches||cmp.hi+cmp.lo!==200)throw Error('unexpected source values');
let ppt=new Pptx();ppt.layout='LAYOUT_WIDE';
const cn='Microsoft YaHei',nu='Segoe UI', ink='0C2942',navy='082845',muted='435E6F',teal='12635F',brick='A03D1E',orange='C54C26',cream='FCFAF5',pale='E5EEE9',line='CFDAD8',gold='FFBF60',white='FFFBEE',ice='C3D9E1';
ppt.author='智慧康养课程项目';ppt.title='老年人愿意用智能家居吗？';ppt.subject='基于SPSS的智慧康养数据综合统计分析';ppt.company='';ppt.theme={headFontFace:cn,bodyFontFace:cn,lang:'zh-CN'};
const rect=(x,y,w,h)=>({x:x/72,y:y/72,w:w/72,h:h/72});
const text=(s,t,x,y,w,h,pt,c=ink,bold=false,align='left',font=cn,name)=>s.addText(t,{...rect(x,y,w,h),fontFace:font,fontSize:pt,margin:0,bold,color:c,align,valign:'middle',wrap:false,paraSpaceAfter:0,paraSpaceBefore:0,lang:'zh-CN',objectName:name||t.substring(0,34)});
const box=(s,x,y,w,h,c,n='色块')=>s.addShape('rect',{...rect(x,y,w,h),fill:{color:c},line:{transparency:100},objectName:n});
const dot=(s,x,y,r,c,n)=>s.addShape('ellipse',{...rect(x-r,y-r,2*r,2*r),fill:{color:c},line:{transparency:100},objectName:n||'数据点'});
const rule=(s,y,x=46,w=868,c=line,h=1)=>box(s,x,y,w,h,c,'分隔线');
const image=(s,file,x,y,w,h,altText)=>s.addImage({path:path.join(src,'slides/art',file+'.jpg'),...rect(x,y,w,h),altText,objectName:altText});
const divider=(s,x,y,h,c=line)=>box(s,x,y,.85,h,c,'分隔线');
const add=(idx,topic,title,foot,dark=false)=>{
 let s=ppt.addSlide();s.background={color:dark?navy:cream};s.hidden=idx>9;
 if(topic){
   box(s,46,29,23,4,dark?gold:orange,'章节标识');
   text(s,topic,79,19,540,24,13,dark?gold:brick,true);
   text(s,idx>9?'答辩备查    /    0'+(idx-9):('0'+idx+'   /   09'),694,19,220,24,12.5,dark?ice:muted,true,'right');
   text(s,title,44,53,875,51,29,dark?white:ink,true);
   rule(s,488,46,868,dark?'36536C':line);
   text(s,foot,46,495,878,29,11.1,dark?ice:muted);
 }
 const item=notes[idx-1];
 if (!item || item.id !== idx || (item.dur === 0) !== s.hidden) {
   throw new Error('Check the speaking order for slide '+idx);
 }
 const {when,title:heading,body,hint,ev}=item;
 s.addNotes([when+'　'+heading,body,'讲述提示　'+hint,'核对依据　'+ev,source].join('\n\n'));
 return s;
};
function table(s,grid,x,y,ws,rh,sty){
 let cells=grid.map((row,m)=>row.map((t,j)=>{const v=sty(m,j,t),bg=v.bg||cream;return{text:String(t),options:{fontFace:v.font||cn,fontSize:v.pt||15,bold:!!v.b,color:v.fg||ink,align:v.align||'center',fill:{color:bg},border:{color:v.edge||bg,pt:v.stroke||.5,type:'solid'},margin:[0,.06,0,.06],valign:'middle'}}}));
 s.addTable(cells,{...rect(x,y,sum(ws),rh*grid.length),colW:ws.map(v=>v/72),rowH:rh/72,autoPage:false,fontFace:cn,fontSize:14,margin:0,paraSpaceBefore:0,paraSpaceAfter:0,valign:'middle',objectName:grid[0].join(' · ')});
}
function chart(s,type,series,pos,colors,mx,step,opt={}){
 const col=type==='line',bg=opt.bg||cream;
 s.addChart(type,series,{...rect(...pos),showLegend:false,chartColors:colors,showTitle:false,showLabel:false,showValue:!col,catAxisLabelPos:'low',catAxisLabelColor:ink,catAxisLabelFontFace:cn,catAxisLabelFontSize:13,catAxisLineColor:'91A4AC',catAxisLineShow:true,catAxisLineSize:.9,catAxisMajorTickMark:'none',catAxisMinorTickMark:'none',catGridLine:{style:'none'},valAxisMinVal:0,valAxisMaxVal:mx,valAxisMajorUnit:step,valAxisLabelPos:col?'low':'none',valAxisLabelColor:muted,valAxisLabelFontFace:nu,valAxisLabelFontSize:12,valAxisLineShow:false,valAxisMajorTickMark:'none',valAxisMinorTickMark:'none',valGridLine:col?{style:'solid',color:line,size:.75}:{style:'none'},plotArea:{fill:{color:bg}},chartArea:{fill:{color:bg}},dataLabelColor:ink,dataLabelFontSize:15,dataLabelFontFace:nu,dataLabelFontBold:true,dataLabelFormatCode:'0',valLabelFormatCode:'0',valAxisLabelFormatCode:'0',lang:'zh-CN',dataLabelPosition:'outEnd',barDir:'col',barGapWidthPct:55,barGrouping:'clustered',barOverlapPct:0,lineSize:2.4,lineDataSymbol:'circle',lineDataSymbolSize:6,lineSmooth:false,showCatName:false,showSerName:false,objectName:series[0].name,...opt});
}
// Opening image is from the supplied repository, retained full frame.
{
 const s=add(1);image(s,'night',0,0,960,540,'夜间起身，感应灯照亮床边的路。');
 box(s,52,44,26,4,gold); text(s,'齐齐哈尔工程学院信息学院     /     SPSS 数据分析',89,32,595,26,13.4,white,true);
 text(s,'老年人愿意用',48,111,615,86,52,white,true);
 text(s,'智能家居吗？',48,191,610,86,52,gold,true);
 text(s,'长三角 200 位老年人的问卷回答',52,300,597,49,22,white,true);
 rule(s,390,52,421,'45627A',.9);
 text(s,ppt.subject,52,404,563,32,15,ice);
 text(s,'SPSS 数据分析课程项目答辩',52,444,231,32,16,white,true);
 text(s,'指导教师    姜梦琪',299,444,223,32,15,white);

}
{
 const s=add(2,'样本与数据整合','2,600 条回答，来自 200 位老人','数据源    Zhou 等（2024），PLOS ONE 论文附件 S1 与 Item Response Warehouse 同源长表。仅展示汇总数据。');
 text(s,'2023 年 3 月，研究者在长三角采用便利抽样，收回 236 份问卷，其中 200 份有效。',46,112,865,36,16.5,muted);
 let entries=[['2,600','条题项记录','每人 13 题','编号与题号共同定位一条回答'],['200','个唯一编号','每人合并为一行','在 SPSS 中按 id 升序排列并合并两表'],['32','个分析变量','21 个原始字段','另计算 11 个得分、分组和标记变量']];
 for(let i=0;i<3;i++){
   const x=[45,347,651][i],[big,label,l1,l2]=entries[i];text(s,big,x,182,223,68,45,i===1?brick:ink,true,'left',nu);
   text(s,label,x+1,252,220,38,19,i===1?brick:ink,true);
   text(s,l1,x+1,316,260,28,15.3,ink,true);text(s,l2,x+1,345,272,34,13.6,muted);
   if(i<2)text(s,'→',x+222,193,60,49,29,teal,false,'center',nu);
 }
 rule(s,398);text(s,'交叉核对',46,415,110,43,16,teal,true);text(s,'4,000 个值逐项一致，13 题无缺失、无越界，保留全部有效问卷。',167,415,758,43,16,ink);

}
{
 const s=add(3,'描述统计','平均 3.13 分，得分高于中点的人过半了吗？','量表范围为 1 至 5 分。全样本中位数 3 分，标准差 0.904 分。问卷测量的是意愿，实际购买情况未知。');
 text(s,'47.5%',43,152,310,92,54,brick,true,'left',nu);
 text(s,'95 人的得分高于 3 分',46,250,308,44,20,ink,true);
 text(s,'受访者分别给购买和分享意愿打分，',46,323,301,29,14.5,muted);
 text(s,'取两题的平均值作为使用意愿。',46,353,305,29,14.5,muted);
 rule(s,401,46,265);text(s,'低于 3 分有 57 人，恰好 3 分有 48 人。',46,412,320,31,13.5,muted);
 text(s,'使用意愿得分分布',362,140,360,33,16.5,ink,true);
 text(s,'单位    人',770,140,142,33,12.5,muted,false,'right');
 chart(s,'bar',[{name:'各分值对应人数',labels:rows.map(r=>String(r.score)),values:rows.map(r=>r.n)}],[353,185,571,250],rows.map(r=>r.score<3?'93A8AE':r.score===3?teal:orange),56,10);
 text(s,'使用意愿得分（分）',366,438,545,27,12.5,muted,false,'center');

}
{
 const s=add(4,'购买与分享','同样得 3 分，48 人给出了三种回答','交叉表的行对应购买意愿，列对应分享意愿，格内为人数。暖色格标出均分为 3 分且有人选择的组合。',true);
 const a=[['购买 / 分享',...Array.from({length:5},(_,i)=>(i+1)+' 分')],...cross.map(([n,...v])=>[n+' 分',...v])];
 table(s,a,42,143,[112,74,74,74,74,74],49,(m,j,t)=>{const hl=(m+j===6&&Number(t)>0&&m*j);return{fg:!m||!j?ice:hl?ink:t==='0'?'96B3C0':white,bg:!m||!j?navy:hl?m===3?gold:'FFE3B4':'153C58',edge:navy,stroke:2.3,pt:!m||!j?14:hl?21:17,b:!!hl||!m||!j}});
 text(s,'18 人',573,145,340,69,42,gold,true);
 text(s,'一题选 4 分，另一题选 2 分',575,222,340,45,18,white,true);
 text(s,'11 人给购买的分数更高。',575,285,330,30,16,white);
 text(s,'7 人给分享的分数更高。',575,316,330,30,16,white);
 rule(s,375,575,312,'395B73');text(s,'另有 30 人两题都选了 3 分。',575,386,340,42,15,ice);

}
{
 const s=add(5,'组间比较','独居组均分最高，但这组只有 15 人','四组比较使用 Welch 方差分析。两个样本各对六项组间检验做 Holm 校正，右侧列出居住方式的校正结果。');
 const reverse=living.slice().reverse(),labels=['独居','仅与配偶同住','仅与子女同住','与配偶及子女同住'];
 text(s,'按居住方式分组的意愿均分',46,133,415,36,17,ink,true);
 text(s,'满分 5 分',439,133,117,36,13,muted,false,'right');
 chart(s,'bar',[{name:'各居住组使用意愿均值',labels:reverse.map(r=>labels[r.code-1]+'  ('+r.n+' 人)'),values:reverse.map(r=>+fmt(r.mean))}],[35,178,539,270],[teal,teal,teal,orange],5,1,{barDir:'bar',barGapWidthPct:95,catAxisLabelFontSize:13,dataLabelFormatCode:'0.000',dataLabelFontSize:15});
 divider(s,592,138,309);
 text(s,'23 人的回答很集中',620,131,297,42,20,brick,true);
 text(s,'13 题中至少 10 题选了同一分值。',620,184,300,29,14.1,muted);
 text(s,'主分析保留全体，另对未标记者复算。',620,212,312,29,14.1,muted);
 rule(s,262,620,293);
 [['全部 200 人','0.0083'],['未标记的 177 人','0.0711']].forEach(([k,p],j)=>{
  const yy=273+j*49;text(s,k,620,yy,168,34,14.5,ink);text(s,'p = '+p,780,yy,133,34,16.5,j?muted:brick,true,'right',nu);
 });
 rule(s,371,620,293);text(s,'复算后独居组均分仍最高，差异证据变弱。',620,387,311,34,13.5,teal,true);

}
const vars=['pu','pv','peou','its','pr'],vlabels=['感知有用性','感知价值','感知易用性','代际技术支持','隐私与安全原分'];
{
 const s=add(6,'秩相关与多元回归','觉得有用、物有所值的人，使用意愿更高','圆点为非标准化系数 B，横线为全样本的 HC3 稳健 95% 置信区间。稳健区间用 Python 计算。横截面关联不能推断因果。');
 text(s,'感知价值与意愿的秩相关最高（ρ = 0.526）。五项得分同时纳入回归后，有用性的系数最大。',46,109,875,34,14.8,muted);
 const y0=205,dy=42,xx=v=>230+(v+.2)*500;
 text(s,'解释变量',46,158,162,30,13.4,muted,true);
 text(s,'回归系数与区间',230,158,401,30,13.4,muted,true,'center');
 text(s,'B（200 人）',655,158,128,30,13.4,muted,true,'center');
 text(s,'B（177 人）',787,158,128,30,13.4,muted,true,'center');
 for(let i=0;i<5;i++){
  let v=(i-1)*.2,x=xx(v);box(s,x-.5,195,i===1?1.7:.8,201,i===1?'698292':line,'系数网格 '+fmt(v,1));text(s,i===1?'0':fmt(v,1),x-23,396,46,22,11.5,i===1?ink:muted,i===1,'center',nu);
 }
 vars.forEach((v,i)=>{
   const g=model(v),u=model(v,'unflagged_raw'),y=y0+i*dy+7,col=i<2?brick:muted;
   text(s,vlabels[i],46,y-16,176,32,15.1,col,i<2);
   box(s,xx(g.CI_low),y-1.55,xx(g.CI_high)-xx(g.CI_low),3.1,i<2?orange:'7B929B','95% CI '+fmt(g.CI_low)+' 至 '+fmt(g.CI_high));dot(s,xx(g.B),y,5.6,col,vlabels[i]+' B = '+fmt(g.B));
   text(s,fmt(g.B),655,y-16,128,32,16.5,col,i<2,'center',nu);text(s,fmt(u.B),787,y-16,128,32,16.5,col,i<2,'center',nu);
 });
 rule(s,427);text(s,'其余四项得分相同时，有用性每高 1 分，全样本模型估计的使用意愿均值高 0.412 分。',46,437,875,36,15.4,teal,true);

}
{
 const s=add(7,'探索性因子分析','“觉得有用”和“愿意使用”能分得开吗？','KMO = 0.909，Bartlett 检验 p < 0.001。主轴因子法提取 2 个因子，累计解释 52.496% 的方差。直接斜交旋转后按模式矩阵解释。');
 text(s,'前两个特征值高于随机参照',46,127,530,39,17,ink,true);
 [['实际特征值',teal,46],['随机特征值的第 95 百分位',orange,183]].forEach(([label,c,x])=>{box(s,x,184,24,3.2,c);dot(s,x+12,185.6,4,c);text(s,label,x+32,170,290,29,12.6,muted)});
 const labels=eig.map((r,i)=>String(i+1));chart(s,'line',[{name:'实际特征值',labels,values:eig.map(r=>r.observed)},{name:'随机特征值的第95百分位',labels,values:eig.map(r=>r.random95)}],[38,207,493,209],[teal,orange],7,2,{catAxisLabelFontSize:11.5});
 text(s,'按大小排序的特征值序号',44,413,493,25,11.8,muted,false,'center');text(s,'第二项为 1.471，略高于随机参照值 1.407。',46,442,500,28,13.4,teal,true);
 divider(s,552,137,309);
 text(s,'因子 1    使用条件与支持',581,132,334,38,17.5,ink,true);
 text(s,'操作是否方便、子女能否指导等',581,177,340,31,14.7,muted);
 text(s,'题项在这个因子上载荷较高。',581,206,334,31,14.7,muted);
 text(s,'因子 2    用途认知与使用意愿',581,264,343,39,17.2,brick,true);
 text(s,'对用途的评价与购买、分享意愿',581,310,340,31,14.7,muted);
 text(s,'落在同一因子上。',581,339,334,31,14.7,muted);
 rule(s,389,581,325);text(s,'两者的关联可能部分来自题意重叠。',581,402,340,40,14.7,teal,true);

}
{
 const s=add(8,'K 均值聚类','聚类结果适合用来决定谁能试用吗？','五项解释得分先标准化，使用意愿只在分组后描述。轮廓系数均由 Python 复算。在 2 至 6 类的多起点方案中，分两类时最高。');
 const a=clusters.slice().sort((a,b)=>a.ui-b.ui),k2=sel.find(t=>t.k===2);
 text(s,'同一批 200 人，两种聚类结果',46,133,515,40,17,ink,true);
 text(s,'单位    人',436,133,132,40,12.5,muted,false,'right');
 const d=[{name:'相对低分组',labels:['Python',cmp.name],values:[a[0].n,cmp.lo]},{name:'相对高分组',labels:['Python',cmp.name],values:[a[1].n,cmp.hi]}];
 chart(s,'bar',d,[36,185,540,164],[orange,teal],200,50,{barGrouping:'stacked',barOverlapPct:100,barGapWidthPct:75,barDir:'bar',dataLabelColor:white,dataLabelPosition:'ctr',dataLabelFontSize:14,catAxisLabelFontSize:12.7,catAxisLineShow:false});
 [[orange,'相对低分组',154],[teal,'相对高分组',311]].forEach(([c,t,x])=>{box(s,x,368,13,13,c);text(s,t,x+21,359,132,32,13.5,muted)});
 text(s,'两类的平均轮廓系数    SPSS 分组 '+fmt(cmp.silhouette)+'    /    Python 分组 '+fmt(k2.silhouette),46,410,532,37,14,muted);
 divider(s,596,139,306);
 text(s,'低分组人数并不固定',624,131,309,46,19,brick,true);
 if(a[0].n!==27 || a[1].n!==173) throw Error('Check cluster counts against the published slides');
 text(s,'SPSS 的低分组有 '+cmp.lo+' 人。',624,198,302,31,14.3,ink);
 text(s,'Python 尝试 50 组初始中心后，',624,229,302,31,14.3,ink);
 text(s,'低分组有 '+a[0].n+' 人。',624,260,302,31,14.3,ink);
 rule(s,314,624,287);
 text(s,'让老人自己选体验方式，',624,338,301,36,16.6,teal,true);
 text(s,'保留现场讲解和动手试用。',624,373,303,36,16.6,teal,true);

}
{
 const s=add(9);s.background={color:navy};image(s,'morning',502.75,0,457.25,540,'清晨，老人拿起夜灯查看开关。');
 box(s,45,39,23,4,gold);text(s,'社区试点建议',78,27,353,27,13,gold,true);
 text(s,'一周以后，',42,77,445,57,32,white,true);text(s,'这盏灯还在用吗？',42,132,448,57,32,white,true);
 const lines=[['01','听介绍，或亲手试一遍','征得同意后随机分组，使用同一款灯。'],['02','两组都说清首年费用','分开列明设备、安装和维护费用。'],['03','第七天回访','比较确认仍在使用的比例，单列失访人数。']];
 lines.forEach(([n,l1,l2],i)=>{let y=218+i*78;text(s,n,45,y,48,30,15.2,gold,true,'left',nu);text(s,l1,93,y,390,30,17.6,white,true);text(s,l2,93,y+31,390,27,13.6,ice)});
 rule(s,469,46,399,'395771');text(s,'试点尚未实施，问卷没有记录实际使用情况。',46,480,414,34,12.3,ice);

}
const style=hl=>(m,j,t)=>({fg:!m?white:hl.includes(m)&&j===0?brick:ink,bg:!m?navy:hl.includes(m)?'FBEAD5':m%2===1?'EDF2F0':cream,b:!m||hl.includes(m)||j===0,pt:m?14.4:13.2,edge:cream,stroke:1.2});
{
 const s=add(10,'六项组间检验','居住方式与自理能力的结果都受样本选择影响','统计量及原始 p 来自全样本。前三项使用不假定方差相等的 t 检验，后三项使用 Welch 方差分析。Holm 校正用 Python 完成。');
 const names=['性别','年龄','自理能力','学历','月收入','居住方式'];
 const grid=[['分组依据','Welch 统计量','原始 p','200 人校正 p','177 人校正 p']];
 groups.filter(r=>r.sample==='all').forEach((g,i)=>{
  let u=groups.find(z=>z.sample==='unflagged'&&z.variable===g.variable);grid.push([names[i],(i<3?'t':'F')+' = '+fmt(g.stat),fmt(g.p,4),fmt(g.p_holm,4),fmt(u.p_holm,4)]);
 });
 table(s,grid,46,128,[144,184,140,200,200],40.5,style([3,6]));
 text(s,'两个样本分别对六项检验做校正。只看 177 人时，六项校正后的 p 值均大于 0.05。',46,425,875,40,14.9,teal,true);

}
{
 const s=add(11,'回归诊断','同一个回归系数，两种区间估计', '全样本 200 人，五个解释变量同时进入。SPSS 输出常规区间，Python 用 HC3 标准误和 t 分布补算稳健区间。');
 const grid=[['解释变量','秩相关 ρ','B','SPSS 常规 95% 区间','HC3 稳健 95% 区间','VIF']];
 vars.forEach((v,i)=>{
  let g=model(v),q=1.9722675325794563;grid.push([vlabels[i],fmt(rho[v]),fmt(g.B),fmt(g.B-q*g.SE_OLS)+' 至 '+fmt(g.B+q*g.SE_OLS),fmt(g.CI_low)+' 至 '+fmt(g.CI_high),fmt(g.VIF,2)]);
 });
 table(s,grid,46,123,[154,95,76,220,220,103],42,style([1,2]));
 text(s,'R² = 0.5225，调整后 R² = 0.5102。模型在本样本中解释约 52% 的意愿得分变异。',46,388,876,36,14.5,ink);
 text(s,'RESET 检验 p = 0.014，线性模型可能遗漏非线性关系。',46,429,876,36,15.5,teal,true);

}
{
 const s=add(12,'操作与复核','在 IBM SPSS Statistics 23 中怎样复核结果？','补充计算使用 Python，包括 Holm 校正、HC3 区间、RESET 检验、平行分析、轮廓系数与多起点聚类。');
 const m=[
 ['整理个案','数据 → 合并文件 → 添加变量','按 id 升序配对，核对两侧匹配标记和编号频数。'],
 ['意愿分布','分析 → 描述统计 → 频率 / 交叉表','ui 取两题均值。交叉表用 UI1 作行、UI2 作列。'],
 ['组间检验','分析 → 比较均值','自理能力取不等方差行，居住方式选 Welch。'],
 ['多元回归','分析 → 回归 → 线性','因变量 ui，五项得分一起输入，查看区间与 VIF。'],
 ['因子分析','分析 → 降维 → 因子','13 题，主轴因子法，固定 2 个因子，直接斜交。'],
 ['人群聚类','分析 → 分类 → K 均值聚类','五项得分标准化后分 2 类，迭代上限 100 次。']
 ];
 const grid=[['复核内容','菜单入口','关键设置'],...m];table(s,grid,46,126,[119,308,441],41.5,(i,j)=>({...style([])(i,j),align:j&&i?'left':'center',pt:i?13.3:13.8}));
 text(s,'分析结束后关闭筛选。重新打开保存的数据文件，应看到 200 个案、32 个变量。',46,431,877,35,14.7,teal,true);

}
async function build(){
 if(notes.length!==12 || sum(notes.map(n=>n.dur))!==300) throw Error('Expected 12 slides and a 5-minute talk');
 const buf=await ppt.write({outputType:'uint8array',compression:true});
 const z=await JSZip.loadAsync(buf,{checkCRC32:true});
 for(let i=1;i<=12;i++){
   const xml=await z.file('ppt/slides/slide'+i+'.xml').async('string');
   if((i>9)!==xml.includes('show="0"')) throw Error('Unexpected visibility on slide '+i);
 }
 fs.writeFileSync(output,buf,{flag:'wx'});
}
build().catch(err=>{console.error(err.message);process.exitCode=1});
