// Run from project root after run-all. Uses the optional artifact-tool runtime.
import fs from 'node:fs/promises'
import {Workbook,SpreadsheetFile,FileBlob} from '@oai/artifact-tool'
const cfg=Object.fromEntries((await fs.readFile('configs/valuation.yaml','utf8')).trim().split(/\r?\n/).map(l=>l.split(': ')))
async function csv(name){
 const book=await Workbook.fromCSV(await fs.readFile('outputs/'+name+'.csv','utf8'),{sheetName:'Source'})
 return book.worksheets.getItemAt(0).getUsedRange().values.slice(1).filter(row=>row[0]!=null && row[0]!=='')
}
const b=Workbook.create(),num='#,##0.00;(#,##0.00);"-"',pct='0.00%;(0.00%);0.00%'
const get=(s,r)=>s.getRange(r)
const val=(s,r,v)=>get(s,r).values=[[v]]
const formula=(s,r,v)=>get(s,r).formulas=[['='+v]]
const font={name:'Helvetica Neue',size:10,color:'#193753'}
function sheet(name,title,end,n){
 const s=b.worksheets.add(name)
 s.showGridLines=false
 const all=get(s,'A2:'+end+n)
 all.format.font=font
 all.format.verticalAlignment='center'
 all.format.rowHeight=14
 all.format.columnWidth=17
 get(s,'A2').format.columnWidth=2.83203125
 get(s,'B2').format.columnWidth=36
 get(s,'B2').format.rowHeight=24
 get(s,'B2').format.font={...font,size:14,bold:true}
 get(s,'B2:'+end+'2').format.borders={bottom:{style:'thin',color:'#92B7C2'}}
 val(s,'B2',title)
 val(s,'B3',name)
 get(s,'C6:'+end+n).setNumberFormat(num)
 return s
}
function band(s,row,end,values){
 const r=get(s,'B'+row+':'+end+row)
 r.values=[values]
 r.format.fill='#DDEFF0'
 r.format.font={...font,bold:true}
 r.format.horizontalAlignment='center'
 val(s,'A'+row,'x')
 get(s,'A'+row).format.font={...font,color:'#CEDADD'}
}
const d=sheet('Dashboard','Incremental pipeline investment in real CAD millions','F',24)
const a=sheet('Assumptions','Hypothetical addition at the investment date','E',21)
const f=sheet('Forecast','Annual unlevered cash flows and illustrative cost recovery in CAD millions','P',61)
const h=sheet('History','Monthly Trans Mountain system data from the CER','D',215)
const k=sheet('Risk','Simulation at original assumptions in CAD millions','E',18)
const labels=['Capacity (kb/d)','Construction (C$M)','Annual operations (C$M)','Annual maintenance (C$M)','Toll (C$/bbl)','Utilization','Reserved fraction','Real discount rate','Tax rate','Operating years','Idle years','Closure (C$M)']
const inputs=['capacity','cost','opex','maintenance','toll','utilization','committed','rate','tax','life','delay','retirement']
band(a,5,'D',['Scenario assumption','Value','Entry'])
band(f,5,'C',['Operating driver','Value'])
get(a,'C6:C17').format.fill='#FFF2C7'
get(a,'C6:C17').format.font={...font,color:'#004BCD'}
get(f,'C6:C17').format.font={...font,color:'#008040'}
for(let j=0;j<12;j++){
 const r=j+6
 for(const s of [a,f])val(s,'B'+r,labels[j])
 val(a,'C'+r,+cfg[inputs[j]])
 formula(a,'D'+r,'IF(COUNT(C'+r+')=0,"Missing","")')
 formula(f,'C'+r,'Assumptions!C'+r)
}
for(const s of [a,f])get(s,'C11:C14').setNumberFormat(pct)
formula(a,'C18','IF(OR(COUNT(C6:C17)<12,MIN(C6:C17)<0,C6=0,MAX(C11:C12)>1,C14>=1,C15<1,C15+C16>40,INT(C15)<>C15,INT(C16)<>C16),"Revise inputs","Ready")')
val(a,'B18','Input status')
val(a,'B20','Operating and idle years must total 40 or less. All inputs are scenarios.')
val(a,'B21','Pay the entire construction cost at inception. No residual proceeds or working capital.')
band(f,20,'P',['Year','In service','Firm M bbl','Spot M bbl','Revenue','Operations','Depreciation','Tax','Capex','Closure','Rate base','Requirement','CAD/bbl','Cash flow','PV'])
for(let n=21;n<=61;n++){
 val(f,'B'+n,n-21)
 const row=['IF(AND(B@>$C$16,B@<=$C$15+$C$16),1,0)','C@*$C$6*365/1000*$C$12','C@*$C$6*365/1000*MAX(0,$C$11-$C$12)','SUM(D@:E@)*$C$10','C@*$C$8','IF($C$15>0,C@*$C$7/$C$15,0)','MAX(0,F@-G@-H@)*$C$14','IF(B@=0,$C$7,C@*$C$9)','IF(B@=$C$15+$C$16,$C$17,0)','C@*($C$7-SUM(H$21:H@)+H@/2)','IF($C$14<1,G@+H@+L@*$C$13/(1-$C$14),0)','IFERROR(M@/SUM(D@:E@),"n.a.")','F@-G@-I@-J@-K@','O@/(1+$C$13)^B@']
 get(f,'C'+n+':P'+n).formulas=[row.map(q=>'='+q.replaceAll('@',n))]
}
f.freezePanes.freezeRows(20)
val(f,'E6','NPV (C$M)')
val(f,'E7','IRR')
formula(f,'F6','IF(Assumptions!C18="Ready",SUM(P21:P61),"Revise inputs")')
formula(f,'F7','IF(Assumptions!C18="Ready",IFERROR(IRR(O21:O61),"n.a."),"Revise inputs")')
get(f,'F7').setNumberFormat(pct)
band(d,5,'C',['Owner return','Estimate'])
for(const [r,label,ref] of [[6,'NPV (C$M)','F6'],[7,'IRR','F7'],[8,'Real hurdle','C13'],[9,'Unit toll (C$/bbl)','C10']]){
 val(d,'B'+r,label);formula(d,'C'+r,'Forecast!'+ref)
}
get(d,'C7:C8').setNumberFormat(pct)
get(f,'E10:G10').values=[['Discount scenario','Rate','NPV (C$M)']];get(f,'E10').format.columnWidth=23
band(d,12,'D',['Discount scenario','Rate','NPV (C$M)'])
for(let n=11;n<16;n++){
 val(f,'B'+n,labels[n-6])
 val(f,'E'+n,['Low','Lower','Selected','Higher','High'][n-11])
 formula(f,'F'+n,'$C$13+('+(n-13)+')/100')
 formula(f,'G'+n,'IF(Assumptions!C18="Ready",O21+NPV(F'+n+',O22:O61),"Revise inputs")')
 get(d,'B'+(n+2)+':D'+(n+2)).formulas=[['E','F','G'].map(col=>'=Forecast!'+col+n)]
}
get(f,'F11:F15').setNumberFormat(pct)
get(d,'C13:C17').setNumberFormat(pct)
val(d,'B20','Future project only. Sensitivity holds contract terms fixed.')
val(d,'B21','The Risk sheet preserves the original simulation when assumptions change.')
val(d,'B22','The revenue requirement is illustrative. It does not determine approved tolls.')
const monthly=await csv('monthly')
band(h,5,'D',['Delivery month','Flow (kb/d)','Available (kb/d)'])
const history=monthly.filter(r=>r[5]).map(r=>[new Date(r[0]),+r[5],+r[6]])
get(h,'B6:D'+(history.length+5)).values=history
get(h,'B6:B'+(history.length+5)).setNumberFormat('mmm-yy')
h.freezePanes.freezeRows(5)
val(h,'B3','History')
val(h,'B'+(history.length+7),'Source: CER Pipeline Throughput and Capacity Data, Trans Mountain, December 2026 extract.')
band(k,5,'E',['Statistic','1,000 paths','5,000 paths','10,000 paths'])
const risk=await csv('risk')
get(k,'B6:E14').values=risk.map(([s,...v])=>[s,...v.map(Number)])
get(k,'C7:E7').setNumberFormat(pct)
val(k,'B16','Negative is the loss probability. ES5 is mean NPV in the worst 5% of paths.')
val(k,'B17','Python simulation with seed 42. MCSE measures precision of the mean.')
b.recalculate()
console.log((await b.inspect({kind:'table',range:'Dashboard!B5:C9',include:'values,formulas'})).ndjson)
console.log((await b.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME|#NUM!',options:{useRegex:true,maxResults:3}})).ndjson)
for(const [s,r] of [[d,'A1:F23'],[a,'A1:F22'],[f,'A1:P26'],[h,'A1:D10'],[k,'A1:F18']]){
 const img=await b.render({sheetName:s.name,range:r,scale:.78,format:'png'})
 await fs.writeFile('outputs/'+s.name+'.png',new Uint8Array(await img.arrayBuffer()))
}
const dest='reports/valuation.xlsx'
await (await SpreadsheetFile.exportXlsx(b)).save(dest)
const check=await SpreadsheetFile.importXlsx(await FileBlob.load(dest))
for(const toll of [9,11,0,null,9]){
 val(check.worksheets.getItem('Assumptions'),'C10',toll)
 check.recalculate()
 console.log(toll,check.worksheets.getItem('Dashboard').getRange('C6:C7').values)
}
