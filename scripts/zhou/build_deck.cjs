// Rebuild the anonymized PowerPoint. In a clean directory install pptxgenjs@4.0.1 and jszip@3.10.1.
// Choose a new output path. Keep the public slide data free of student names and identifiers.
const fs = require('node:fs');
const path = require('node:path');
const PptxGenJS = require('pptxgenjs');
const JSZip = require('jszip');
const directory = path.resolve(__dirname, '../../slides');
const schema = JSON.parse(fs.readFileSync(path.join(directory, 'talk.json'), 'utf8'));
const cell = (i,m,j,v)=>{const mat=i===4,a=j===0,h=m===0,f=mat&&m+j===6&&!a&&!h&&+v>0,o=(i===10&&(m===3||m===6))||(i===11&&(m===1||m===2));return {bg:mat?(h||a?'102F49':f?(m===3?'FFBE60':'F7D9A0'):'1D425E'):h?'102E47':o?'F6E8D0':m%2===0?'F3F0E7':'FBF8EF',clr:mat?(h||a?'C3D3DB':f?'102E47':(+v===0?'91A8B7':'FFF7E5')):h?'FFF7E5':o&&a?'A74626':'102E47',bold:mat?(f||a||h):h||o||a,pt:mat?(a||h?14:f?22:18):h?14:15,align:mat?'center':a?'left':'right',edge:mat?'102F49':'E5DECD'}};
function imageData(key) {
  const name = key === 'cover' ? 'night.jpg' : 'morning.jpg';
  return fs.readFileSync(path.join(directory, 'art', name)).toString('base64');
}
async function build(output) {
  if (!output || !output.endsWith('.pptx')) throw new Error('Specify an output .pptx path');
let p = new PptxGenJS();
p.layout='LAYOUT_WIDE';p.author='智慧康养课程项目';p.title='老年人愿意用智能家居吗？';p.subject='基于SPSS的智慧康养数据综合统计分析';p.company='';const F='宋体';p.theme={headFontFace:F,bodyFontFace:F,lang:'zh-CN'};
for(const row of schema){const s=p.addSlide(),i=row.id;s.background={color:row.bg};s.hidden=i>9;s.addNotes(row.notes)
for(let [j,e] of row.objects.entries()){
 const rect={x:e.x/96,y:e.y/96,w:e.w/96,h:e.h/96},key='P'+i+'_'+(j+1);
 if(e.type==='text'){s.addText(e.str,{...rect,fontFace:F,fontSize:e.pt,color:e.c,bold:e.bold,margin:0,align:e.align,valign:'middle',wrap:true,paraSpaceBefore:0,paraSpaceAfter:0,lang:'zh-CN',objectName:key})}
 if(e.type==='art'){s.addImage({data:'data:image/jpeg;base64,'+imageData(e.key),...rect,altText:i===1?'夜间，感应灯照亮老人脚下的路。':'清晨，老人手持夜灯查看开关。',objectName:key})}
 if(e.type==='table'){
 let vals=e.rows.map((cols,m)=>cols.map((v,j)=>{let c=cell(i,m,j,v);return{text:v,options:{fontFace:F,fontSize:c.pt,bold:c.bold,color:c.clr,align:c.align,fill:{color:c.bg},border:{color:c.edge,type:'solid',pt:i===4?1.5:.6},valign:'middle',margin:i===4?0:[0,.09,0,.09]}}}))
 s.addTable(vals,{...rect,colW:e.ws.map(w=>w/96),rowH:e.rh/96,autoPage:false,fontFace:F,fontSize:14,margin:0,valign:'middle',paraSpaceAfter:0,paraSpaceBefore:0,objectName:key})}
 if(e.type==='chart'){
 let c=i==8?'FFF7E5':'102E47';
 let options={...rect,showLegend:e.series.length>1,legendPos:'b',legendFontSize:13,legendColor:c,legendFontFace:F,chartColors:e.colors,showTitle:false,showLabel:false,showValue:!e.line,catAxisLabelPos:'low',catAxisLabelColor:c,catAxisLabelFontFace:F,catAxisLabelFontSize:e.cat,catAxisLineColor:i===8?'7B93A0':'A5AAA5',catAxisLineSize:0.7,catAxisLineShow:true,catAxisMajorTickMark:'none',catAxisMinorTickMark:'none',catGridLine:{style:'none'},valAxisMinVal:0,valAxisMaxVal:e.max,valAxisMajorUnit:e.step,valAxisLabelPos:e.line?'low':'none',valAxisLabelColor:'475B64',valAxisLabelFontFace:F,valAxisLabelFontSize:12,valAxisLineShow:false,valAxisMajorTickMark:'none',valAxisMinorTickMark:'none',valGridLine:e.line?{style:'solid',color:'CFD4CE',size:0.7}:{style:'none'},plotArea:{fill:{color:row.bg}},chartArea:{fill:{color:row.bg}},dataLabelColor:'102E47',dataLabelFontSize:e.lab||14,dataLabelFontFace:F,dataLabelFontBold:true,dataLabelFormatCode:e.fmt||'0',valLabelFormatCode:e.fmt||'0',valAxisLabelFormatCode:'0',objectName:key,lang:'zh-CN',dataLabelPosition:e.stack?'ctr':'outEnd',barDir:e.dir||'col',barGapWidthPct:e.gap||50,barGrouping:e.stack?'stacked':'clustered',barOverlapPct:e.stack?100:0,lineSize:2.4,lineDataSymbol:'circle',lineDataSymbolSize:5,lineSmooth:false,showCatName:false,showSerName:false}
 s.addChart(e.line?p.ChartType.line:p.ChartType.bar,e.series.map(([name,values])=>({name,labels:e.labels.slice(),values:values.slice()})),options)
 }}}
let bytes=await p.write({outputType:'uint8array',compression:true})
const zip=await JSZip.loadAsync(bytes,{checkCRC32:true});let out=await zip.generateAsync({type:'uint8array',compression:'DEFLATE',compressionOptions:{level:6}});
fs.writeFileSync(output, out, { flag: 'wx' });
}
build(process.argv[2]).catch(e=>{console.error(e.message);process.exitCode=1});
