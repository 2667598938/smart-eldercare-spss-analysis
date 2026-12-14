"use strict";
const $ = id => document.getElementById(id);
const topics = [
  "按编号合并后的匹配标记与编号频数",
  "变量视图中的标签、值标签与测量尺度",
  "集中作答标记与使用意愿的频率分布",
  "各维度的描述统计与分组分布检查",
  "自理能力两组的独立样本 t 检验",
  "居住方式的 Welch 检验与 Games–Howell 比较",
  "使用意愿与五项得分的 Spearman 相关",
  "回归模型摘要、方差分析与系数",
  "回归标准化残差图与正态概率图",
  "信度与 KMO、Bartlett 球形检验",
  "主轴因子法与斜交旋转模式矩阵",
  "K 均值聚类中心、人数与组内均值",
  "筛选后两次回归与恢复全部个案后的核对"
];
const W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main";
const R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
const A = "http://schemas.openxmlformats.org/drawingml/2006/main";
const WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing";
const PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture";
const nodes = (e,local,ns=W) => [...e.getElementsByTagNameNS(ns,local)];
const first = (e,local,ns=W) => nodes(e,local,ns)[0];
let pictures = [];
topics.forEach(t=>{ const li=document.createElement("li"); li.textContent=t; $("sequence").append(li); });
function update() {
  $("status").textContent = "";
  $("go").disabled = !$("report").files.length || !pictures.length || !window.JSZip;
  if(!window.JSZip) $("status").textContent="请完整解压文件，保留同目录的 jszip.min.js。";
}
$("report").onchange = update;
$("pictures").onchange = () => {
  pictures = [...$("pictures").files].sort((x,y)=>x.name.localeCompare(y.name,"zh-CN",{numeric:true}));
  $("rows").replaceChildren();
  pictures.forEach((pic,i)=>{
    const line = document.createElement("label");
    line.textContent="附图 "+(i+1)+"　"+pic.name;
    const title=document.createElement("input");
    title.type="text";title.maxLength=48;
    title.value=topics[Number(pic.name.match(/^\d+/)?.[0])-1] || pic.name.replace(/\.[^.]+$/,"");
    line.append(title);$("rows").append(line);
  });
  update();
};
function dimensions(file) {
  return new Promise((ok,fail)=>{
    const im=new Image(),url=URL.createObjectURL(file);
    im.onload=()=>{URL.revokeObjectURL(url);ok([im.naturalWidth,im.naturalHeight]);};
    im.onerror=()=>{URL.revokeObjectURL(url);fail(new Error("图片无法读取，请检查 "+file.name));};
    im.src=url;
  });
}
async function generate(template,files,captions) {
  const zip=await JSZip.loadAsync(await template.arrayBuffer());
  const parser=new DOMParser(),xml=new XMLSerializer();
  async function get(name){
    const node=zip.file(name);
    if(!node) throw new Error("请选择本项目的 DOCX 报告。");
    const doc=parser.parseFromString(await node.async("string"),"application/xml");
    if(doc.getElementsByTagName("parsererror").length) throw new Error("Word 文档无法解析。");
    return doc;
  }
  const doc=await get("word/document.xml");
  const rel=await get("word/_rels/document.xml.rels");
  const types=await get("[Content_Types].xml");
  const body=first(doc,"body");
  const pp=[...body.children].filter(p=>p.localName==="p");
  const score=pp.find(p=>p.textContent.trim()==="项目作业评分表");
  const stop=pp.slice(0,pp.indexOf(score)).reverse().find(e=>first(e,"sectPr"));
  const figure=pp.find(e=>first(e,"blip",A));
  const caption=pp.find(e=>/^图\s*1\D/.test(e.textContent.trim()));
  if(!score||!stop||!figure||!caption) throw new Error("请使用本项目提供的原报告，保留图 1、图题和评分表。");
  if(pp.some(e=>/^附图\s*\d/.test(e.textContent.trim()))) throw new Error("报告已有附图，请选未插图的报告以免重复。");
  let uid=Math.max(0,...nodes(doc,"docPr",WP).map(e=>Number(e.getAttribute("id"))));
  const relIds=new Set([...rel.documentElement.children].map(e=>e.getAttribute("Id")));
  function prop(para,what,enable){
    let pr=first(para,"pPr");
    if(!pr){pr=doc.createElementNS(W,"w:pPr");para.prepend(pr);}
    let val=first(pr,what);
    if(!val){val=doc.createElementNS(W,"w:"+what);pr.prepend(val);}
    val.setAttributeNS(W,"w:val",enable?"1":"0");
  }
  let remaining=0;
  for (let i=0;i<files.length;i++){
    const f=files[i];
    const fmt=f.type==="image/png"?"png":f.type==="image/jpeg"?"jpg":null;
    if(!fmt)throw new Error("只支持 PNG 和 JPG 格式的截图。");
    const head=captions[i].trim();
    if(!head)throw new Error("请补全第 "+(i+1)+" 张图的图题。");
    const [w,h]=await dimensions(f);
    const factor=Math.min(15.8/w,19.8/h);
    const cx=Math.round(w*factor*360000),cy=Math.round(h*factor*360000);
    let rid,file;
    do{uid++;rid="rIdScreen"+uid;file="media/spss-"+uid+"."+fmt;}
    while(relIds.has(rid)||zip.file("word/"+file));
    zip.file("word/"+file,await f.arrayBuffer());
    const link=rel.createElementNS(rel.documentElement.namespaceURI,"Relationship");
    link.setAttribute("Id",rid);link.setAttribute("Target",file);link.setAttribute("Type",R+"/image");rel.documentElement.append(link);
    if(![...types.documentElement.children].some(e=>e.getAttribute("Extension")===fmt)){
      const def=types.createElementNS(types.documentElement.namespaceURI,"Default");
      def.setAttribute("Extension",fmt);def.setAttribute("ContentType",f.type);types.documentElement.prepend(def);
    }
    const p=figure.cloneNode(true), c=caption.cloneNode(true);
    for(const z of [p,c]) {
      for (const a of [...z.attributes]) if(["paraId","textId"].includes(a.localName))z.removeAttributeNode(a);
      for (const a of [...nodes(z,"bookmarkStart"),...nodes(z,"bookmarkEnd")])a.remove();
    }
    const label="附图 "+(i+1)+"　"+head;
    for(const x of [first(p,"docPr",WP),first(p,"cNvPr",PIC)]){
      x.setAttribute("id",String(uid));x.setAttribute("name","SPSS "+String(i+1));x.setAttribute("descr",head);
    }
    for(const x of [first(p,"extent",WP),first(first(p,"xfrm",A),"ext",A)]){
      x.setAttribute("cx",cx);x.setAttribute("cy",cy);
    }
    first(p,"blip",A).setAttributeNS(R,"r:embed",rid);
    nodes(c,"t").forEach((el,j)=>el.textContent=j?"":label);
    const cost=h*factor+2.25, newPage=cost>remaining;
    if(newPage)remaining=23.5;
    remaining-=cost;
    prop(p,"pageBreakBefore",newPage);prop(p,"keepNext",true);prop(c,"keepNext",false);
    body.insertBefore(p,stop);body.insertBefore(c,stop);
  }
  zip.file("word/document.xml",xml.serializeToString(doc));
  zip.file("word/_rels/document.xml.rels",xml.serializeToString(rel));
  zip.file("[Content_Types].xml",xml.serializeToString(types));
  return zip.generateAsync({type:"blob",mimeType:"application/vnd.openxmlformats-officedocument.wordprocessingml.document",compression:"DEFLATE"});
}
$("go").onclick = async()=>{
  const files=[...pictures];
  $("go").disabled=true;$("status").textContent="正在排版…";
  try{
    const out=await generate($("report").files[0],files,[...$("rows").querySelectorAll("input")].map(x=>x.value));
    const a=document.createElement("a");
    a.href=URL.createObjectURL(out);a.download="智慧康养_项目报告_含截图.docx";
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
    $("status").textContent="已插入 "+files.length+" 幅图。请检查下载的副本。";
  }catch(err){$("status").textContent=err.message||"请检查报告和图片格式。";}
  finally{$("go").disabled=false;}
};
update();
