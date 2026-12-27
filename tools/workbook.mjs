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
const d=sheet('Dashboard','Pipeline investment in CAD millions','F',32)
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
band(d,5,'C',['Future addition (real)','Estimate'])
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
// Historical TMC book is deliberately separate from the prospective real-dollar model.
const owner=sheet('TMX','Trans Mountain expansion in nominal CAD millions','S',64)
const raw=sheet('Disclosures','TMC and model inputs by year in nominal CAD millions','N',63)
const annual=await csv('tmx_annual')
const names=['Year','Build','Firm','Renewal','Extra firm','Fee','Regulatory','Other','Operations','Legacy EBITDA','Maintenance','Legacy capex','Closure']
band(raw,10,'N',names)
val(raw,'B5','Annual components from the baseline Python reconstruction. TMC consolidated operating history covers 2024 and 2025.')
val(raw,'B6','2018 to 2020 are timing proxies. Values from 2026 are projections. The legacy comparator is modelled throughout.')
val(raw,'B7','Sources: TMC management reports 2020 pp. 3, 9, 2022 and 2023 p. 10, 2025 pp. 5 to 10 and Q1 2026 p. 10.')
val(raw,'B8','TMC 2025 statements pp. 19, 20, 23 and Interim Tariff 123 pp. 2 to 6. See configs/history.yaml for the allocation.')
const end=annual.length+10
get(raw,'B11:N'+end).values=annual.map(row=>[0,1,2,3,4,5,6,7,8,10,11,12,13].map(j=>Number(row[j])))
raw.freezePanes.freezeRows(10)
band(owner,10,'S',[...names,'Pre-tax cash','Tax proxy','Free cash','PV 2018','PV 2025'])
get(owner,'B11:N'+end).formulas=annual.map((row,i)=>[...'BCDEFGHIJKLMN'].map(col=>'=Disclosures!'+col+(11+i)))
get(owner,'B11:N'+end).format.font={...font,color:'#008040'}
get(owner,'O11:S'+end).format.font={...font,color:'#000000'}
val(owner,'B5','Nominal hurdle')
val(owner,'B6','Tax rate proxy')
val(owner,'B7','Legacy business multiplier')
val(owner,'B8','Years of tax depreciation')
get(owner,'C5:C8').values=[[.08],[.248],[1],[40]]
get(owner,'C5:C6').setNumberFormat(pct)
get(owner,'C5:C8').format.fill='#FFF2C7'
get(owner,'C5:C8').format.font={...font,color:'#004BCD'}
val(owner,'E5','2018 NPV')
val(owner,'E6','2025 forward')
val(owner,'E7','IRR')
val(owner,'E8','Annual shield base')
val(owner,'H5','At end 2018 using later information. No acquisition price or financing costs.')
val(owner,'H6','Forward incremental PV includes cash from 2026 only.')
val(owner,'H7','Original contract book. Cash flows after 2025 use model assumptions.')
val(owner,'H8','Legacy multiplier scales both operating surplus and reinvestment.')
formula(owner,'F8','IF(C8>0,SUM(C11:C18)/C8,0)')
formula(owner,'C9','IF(OR(COUNT(C5:C8)<4,MIN(C5:C7)<0,C6>=1,C8<1,INT(C8)<>C8),"Check inputs","Ready")')
for(let j=11;j<=end;j++){
 get(owner,'O'+j+':S'+j).formulas=[['SUM(D@:I@)-J@-K@*$C$7-L@+M@*$C$7-C@-N@','MAX(0,SUM(D@:I@)-J@-K@*$C$7-IF(AND(B@>=2024,B@<2024+$C$8),$F$8,0))*$C$6','O@-P@','Q@/(1+$C$5)^(B@-$B$11)','IF(B@>$B$18,Q@/(1+$C$5)^(B@-$B$18),0)'].map(x=>'='+x.replaceAll('@',j))]
}
for(const [j,col] of [[5,'R'],[6,'S']])formula(owner,'F'+j,'IF(C9="Ready",SUM('+col+'11:'+col+end+'),"Check inputs")')
formula(owner,'F7','IF(C9="Ready",IFERROR(IRR(Q11:Q'+end+'),"n.a."),"Check inputs")')
get(owner,'F5:F6').setNumberFormat(num)
get(owner,'F7').setNumberFormat(pct)
owner.freezePanes.freezeRows(10)
band(d,25,'C',['TMX expansion','Nominal'])
for(const [j,label] of ['NPV at end 2018 (C$M)','Forward PV at end 2025 (C$M)','Retrospective IRR'].entries()){
 val(d,'B'+(26+j),label)
 formula(d,'C'+(26+j),'TMX!F'+(5+j))
}
get(d,'C26:C27').setNumberFormat(num)
get(d,'C28').setNumberFormat(pct)
val(d,'B30','Hindsight estimates relative to the legacy system. Edit the nominal hurdle on TMX.')
val(d,'B20','The sensitivity above concerns the hypothetical future addition.')
console.log((await b.inspect({kind:'table',range:'TMX!E5:F8',include:'values,formulas'})).ndjson)

b.recalculate()
console.log((await b.inspect({kind:'table',range:'Dashboard!B5:C9',include:'values,formulas'})).ndjson)
console.log((await b.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME|#NUM!',options:{useRegex:true,maxResults:3}})).ndjson)
for(const [s,r] of [[d,'A1:F31'],[owner,'A1:S20'],[raw,'A1:N21'],[a,'A1:F22'],[f,'A1:P26'],[h,'A1:D10'],[k,'A1:F18']]){
 const img=await b.render({sheetName:s.name,range:r,scale:.78,format:'png'})
 await fs.writeFile('outputs/'+s.name+'.png',new Uint8Array(await img.arrayBuffer()))
}
const dest='reports/valuation.xlsx'
await (await SpreadsheetFile.exportXlsx(b)).save(dest)
const check=await SpreadsheetFile.importXlsx(await FileBlob.load(dest))
for(const hurdle of [.06,.1,0,null,.08]){
 val(check.worksheets.getItem('TMX'),'C5',hurdle)
 check.recalculate()
 console.log('hurdle',hurdle,check.worksheets.getItem('Dashboard').getRange('C26:C28').values)
}
for(const toll of [9,11,0,null,9]){
 val(check.worksheets.getItem('Assumptions'),'C10',toll)
 check.recalculate()
 console.log(toll,check.worksheets.getItem('Dashboard').getRange('C6:C7').values)
}
