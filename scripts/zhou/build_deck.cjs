// Node 20+, pptxgenjs 4.0.1 and jszip 3.10.1. No individual records needed.
const fs = require('node:fs');
const path = require('node:path');
const {pages,notes,source,font,ink,white,muted} = require('./deck.cjs');
const output = process.argv[2];
if (!output) throw Error('Specify a new .pptx path, or --script for the Markdown script');

function speech() {
  const intro = '# 老年人用智能家居，看重什么？\n\n' +
    '[放映版](../../slides/智慧康养统计分析_答辩演示.pptx)第 1 至 9 页共 5 分钟。只朗读每页第一段。第 10 至 14 页在放映时隐藏，可在[完整 PDF](../../slides/智慧康养统计分析_答辩演示.pdf)中查阅。复习时请对照[答辩练习](答辩练习.md)，按自己的实际工作调整表述。\n\n';
  return intro + notes.map(n => '## 第 '+n.id+' 页　'+n.when+'　'+n.title+'\n\n'+n.body+
    '\n\n**讲述提示**　'+n.hint+'\n\n**核对依据**　'+n.ev+'\n').join('\n');
}

const frame = ({x,y,w,h}) => ({x:x/72,y:y/72,w:w/72,h:h/72});
function plot(s,o,bg) {
  const stack=o.type==='stack',line=o.type==='line',mean=o.type==='means';
  const data=o.series.map(d=>({name:d.name,labels:o.labels,values:d.values}));
  s.addChart(line?'line':'bar',data,{
    ...frame(o),showLegend:line||stack,legendPos:'b',legendFontFace:font,legendFontSize:12,
    legendColor:ink,showTitle:false,showValue:!line,showCatName:false,showSerName:false,
    chartColors:o.colors||o.series.map(d=>d.color),showLabel:false,
    catAxisLabelFontFace:font,catAxisLabelFontSize:line?11:13,catAxisLabelColor:ink,
    catAxisLabelPos:'low',catAxisLineShow:!stack,catAxisLineColor:'AEC3C5',
    catAxisMajorTickMark:'none',catAxisMinorTickMark:'none',catGridLine:{style:'none'},
    valAxisMinVal:0,valAxisMaxVal:o.max,valAxisMajorUnit:o.step,valAxisLabelPos:line?'low':'none',
    valAxisLineShow:false,valAxisLabelFontFace:font,valAxisLabelFontSize:11,valAxisLabelColor:muted,
    valAxisMajorTickMark:'none',valAxisMinorTickMark:'none',
    valGridLine:line?{style:'solid',color:'CEDCDA',size:0.5}:{style:'none'},
    barDir:stack||mean?'bar':'col',barGrouping:stack?'stacked':'clustered',
    barOverlapPct:stack?100:0,barGapWidthPct:stack?65:50,chartArea:{fill:{color:bg}},plotArea:{fill:{color:bg}},
    dataLabelPosition:stack?'ctr':'outEnd',dataLabelColor:stack?white:ink,dataLabelFormatCode:o.format,
    dataLabelFontSize:stack?15:14,dataLabelFontFace:font,dataLabelFontBold:true,
    lineSize:2,lineDataSymbol:'circle',lineDataSymbolSize:5,lineSmooth:false,objectName:o.category
  });
}

async function build() {
  if(path.extname(output).toLowerCase()!=='.pptx') throw Error('Use a new .pptx file');
  const Pptx = require('pptxgenjs'), JSZip=require('jszip'), ppt=new Pptx();
  ppt.layout='LAYOUT_WIDE';
  ppt.author='智慧康养课程项目';
  ppt.title='老年人用智能家居，看重什么？';
  ppt.subject='基于SPSS的智慧康养数据综合统计分析';
  ppt.company=''; ppt.theme={bodyFontFace:font,headFontFace:font,lang:'zh-CN'};
  for(const page of pages) {
    const s=ppt.addSlide(),n=page.notes;
    s.background={color:page.bg}; s.hidden=page.hidden;
    s.addNotes([n.when+'　'+n.title,n.body,n.hint,n.ev,source].join('\n\n'));
    for(const o of page.items) {
      if(o.kind==='text') {
        s.addText(o.value,{...frame(o),fontFace:font,fontSize:o.pt,bold:o.bold,align:o.align,
          color:o.color,valign:'middle',margin:0,wrap:false,paraSpaceBefore:0,paraSpaceAfter:0,objectName:o.role});
      } else if(o.kind==='image') {
        s.addImage({...frame(o),path:o.file,altText:o.alt});
      } else if(o.kind==='table') {
        const rows=o.rows.map(r=>r.map(c=>({text:c.value,options:{
          align:c.align,bold:c.bold,fontFace:font,fontSize:c.pt,color:c.color,
          fill:{color:c.fill},border:{color:page.bg,pt:1,type:'solid'},
          margin:[0,0.13,0,0.13],valign:'middle'}})));
        s.addTable(rows,{...frame(o),colW:o.widths.map(n=>n/72),rowH:o.rh/72,autoPage:false,
          fontFace:font,margin:0,paraSpaceAfter:0,paraSpaceBefore:0});
      } else plot(s,o,page.bg);
    }
  }
  const buf=await ppt.write({outputType:'uint8array',compression:true});
  const archive=await JSZip.loadAsync(buf,{checkCRC32:true});
  for (const p of pages) {
    const xml=await archive.file('ppt/slides/slide'+p.id+'.xml').async('string');
    if(p.hidden!==xml.includes('show="0"')) throw Error('Check visibility of slide '+p.id);
  }
  fs.writeFileSync(output,buf,{flag:'wx'});
}
if(output==='--script') process.stdout.write(speech());
else build().catch(e=>{console.error(e);process.exitCode=1;});
