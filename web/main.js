import {initPolicies} from './policies.js'
import readExcel, {readSheetNames} from 'read-excel-file'
import Papa from 'papaparse'
import demo from '../demo.csv?raw'
import {parse,valid,profile,fit,cluster,histogram} from './stats.js'

const $=id=>document.getElementById(id)
const fmt=n=>Number.isFinite(n)?n.toLocaleString('en-US',{maximumFractionDigits:3}):'—'
function el(tag,value) {
  const node=document.createElement(tag)
  node.textContent=value
  return node
}
function table(id,header,rows) {
  $(id).replaceChildren()
  for(const [i,row] of [header,...rows].entries()) {
    const tr=el('tr','')
    for(const item of row) tr.append(el(i?'td':'th',item))
    $(id).append(tr)
  }
}
let names,data,rows,stats
function options(id,indices) {
  $(id).replaceChildren(...indices.map(i=>new Option(names[i],i)))
}
function clear() {
  $('search').value=$('match').value=''
  $('complete').checked=$('unique').checked=false
}
function load(text,title,excel=false) {
  const parsed=parse(text)
  if(!excel) { workbook=null; $("sheet").hidden=true; $("sheet").replaceChildren() }
  names=parsed.names
  data=parsed.data
  $('title').textContent=title
  $('points').open=false
  $('error').textContent=''
  clear()
  const all=names.map((_,i)=>i)
  const nums=all.filter(i=>profile(data,i).avg!==undefined)
  for(const id of ['column','field']) options(id,all)
  for(const id of ['x','y']) options(id,nums)
  if(nums.length>1) $('y').selectedIndex=1
  render()
}
function render() {
  clearTimeout(timer)
  $('export').disabled=true
  const query=$('search').value.toLowerCase(), match=$('match').value
  const seen=new Set()
  let duplicates=0
  rows=data.filter(r=>{
    if(match && r[$('column').value]!==match) return false
    if(query && !r.some(v=>v.toLowerCase().includes(query))) return false
    if($('complete').checked && r.some(v=>!v.trim())) return false
    const key=JSON.stringify(r)
    if(seen.has(key)) {
      if($('unique').checked) return false
      duplicates++
    }
    seen.add(key)
    return true
  })
  stats=names.map((_,i)=>profile(rows,i))
  const missing=stats.reduce((n,s)=>n+s.missing,0)
  $('metrics').replaceChildren()
  for(const [label,n] of [['Visible rows',rows.length],['Columns',names.length],['Empty cells',missing],['Repeated rows',duplicates]]) {
    const card=el('article',label)
    card.append(el('strong',fmt(n)))
    $('metrics').append(card)
  }
  $('print').disabled=$('results').hidden=!rows.length
  $('status').textContent=rows.length?fmt(rows.length)+' matching rows':'No rows match. Clear filters to restore the data.'
  $('status').classList.toggle('sr-only',Boolean(rows.length))
  $('export').disabled=!rows.length
  if(!rows.length) return
  const worst=stats.reduce((a,b)=>a.missing>=b.missing?a:b)
  const flags=stats.reduce((n,s)=>n+(s.flags||0),0)
  $('findings').replaceChildren(...[
    missing?names[stats.indexOf(worst)]+' has the most gaps ('+fmt(100*worst.missing/rows.length)+'%).':'Every visible cell is filled.',
    fmt(duplicates)+(duplicates===1?' repeated copy':' repeated copies')+' among '+fmt(rows.length)+(rows.length===1?' visible row.':' visible rows.'),
    fmt(flags)+(flags===1?' numeric value falls':' numeric values fall')+' outside the 1.5 × IQR fences.',
    'Columns with one distinct nonblank value: '+fmt(stats.filter(s=>s.distinct===1).length)+'.'
  ].map(v=>el('p',v)))
  table('profile',['Column','Distinct','Missing','Minimum','Median','Mean','Maximum','IQR flags'],
    stats.map((s,i)=>[names[i],...[s.distinct,s.missing,s.min,s.median,s.avg,s.max,s.flags].map(fmt)]))
  table('rows',names,rows.slice(0,100))
  heatmap()
  distribution()
  model()
}
function distribution() {
  const counts=new Map()
  for(const r of rows) {
    const v=r[$('field').value]
    if(v.trim()) counts.set(v,(counts.get(v)||0)+1)
  }
  const numeric=stats[$('field').value].avg!==undefined
  const top=numeric?histogram(rows.map(r=>r[$('field').value]).filter(valid).map(Number)):[...counts].sort((a,b)=>b[1]-a[1]).slice(0,8)
  $('bars').replaceChildren(el('p',numeric?'Histogram · rows per interval':top.length?'Most frequent values · count':'No populated values'))
  for(const [label,n] of top) {
    const line=el('div',''), bar=el('progress','')
    bar.setAttribute('aria-label',label+' count')
    bar.setAttribute('aria-valuetext',fmt(n)+' rows')
    bar.max=Math.max(...top.map(t=>t[1]))
    bar.value=n
    line.append(el('span',label),bar,el('b',fmt(n)))
    $('bars').append(line)
  }
}
function heatmap() {
  const cols=names.map((_,i)=>i).filter(i=>stats[i].avg!==undefined).slice(0,8)
  const heat=$('heat')
  heat.replaceChildren(el('p',cols.length<2?'Choose data with at least two numeric fields.':
    'Pearson r · first 8 numeric fields and 5,000 visible rows · teal positive, orange negative'))
  if(cols.length<2) return
  const grid=el('table',''), header=el('tr','')
  grid.setAttribute('aria-label','Pearson correlations')
  header.append(el('th','Field'),...cols.map(i=>el('th',names[i])))
  grid.append(header)
  const sample=rows.slice(0,5000)
  for(const i of cols) {
    const line=el('tr','')
    line.append(el('th',names[i]))
    for(const j of cols) {
      const pairs=sample.filter(row=>valid(row[i])&&valid(row[j])).map(row=>[+row[i],+row[j]])
      const r=fit(pairs)?.r
      const cell=el('td',Number.isFinite(r)?r.toFixed(2):'—')
      cell.title=names[i]+' × '+names[j]+' · '+pairs.length+' complete pairs'
      if(Number.isFinite(r)) cell.style.backgroundColor='rgba('+(r<0?'244,133,55':'14,175,155')+','+Math.abs(r)*.32+')'
      line.append(cell)
    }
    grid.append(line)
  }
  heat.append(grid)
}
function model() {
  const x=$('x').value,y=$('y').value,k=+$('k').value
  const canvas=$('plot')
  $('points').hidden=canvas.hidden=true
  $('pairs').replaceChildren()
  $('points').ontoggle=null
  const pairs=rows.filter(r=>x!==y && valid(r[x]) && valid(r[y])).slice(0,5000).map(r=>[+r[x],+r[y]])
  const fitLine=fit(pairs)
  if(!fitLine) {
    $('model').textContent='Choose two different, varying numeric columns with at least three complete pairs.'
    return
  }
  const {slope,intercept,r}=fitLine
  const labels=cluster(pairs,k)
  const sizes=labels?Array.from({length:k},(_,i)=>labels.filter(l=>l===i).length).join(' / '):'too few distinct pairs'
  $('model').textContent='Y = '+fmt(slope)+' × X '+(intercept<0?'− ':'+ ')+fmt(Math.abs(intercept))+
    ' · Pearson r = '+fmt(r)+' · In-sample R² = '+fmt(r*r)+' · Cluster sizes (circle, square, triangle, diamond in order): '+sizes+
    ' · '+fmt(pairs.length)+' complete pairs (first 5,000 max)'
  $('points').hidden=canvas.hidden=false
  if($('points').open) showPairs()
  $('points').ontoggle=()=>{if($('points').open) showPairs()}
  function showPairs() {
    table('pairs',[names[x],names[y],'Cluster'],pairs.map(([u,v],i)=>[u,v,labels?labels[i]+1:'Unavailable']))
  }
  const ctx=canvas.getContext('2d')
  const xs=pairs.map(p=>p[0]),ys=pairs.map(p=>p[1])
  const a=Math.min(...xs), b=Math.max(...xs), c=Math.min(...ys), d=Math.max(...ys)
  const X=v=>90+740*(v-a)/(b-a), Y=v=>216-188*(v-c)/(d-c)
  ctx.clearRect(0,0,900,260)
  ctx.fillStyle=ctx.strokeStyle=getComputedStyle(document.body).color
  ctx.font='15px sans-serif'
  ctx.fillText(fmt(c),4,216)
  ctx.fillText(fmt(d),4,30)
  ctx.fillText(fmt(a),76,244)
  ctx.fillText(fmt(b),820,244)
  ctx.beginPath()
  ctx.moveTo(X(a),Y(slope*a+intercept))
  ctx.lineTo(X(b),Y(slope*b+intercept))
  ctx.stroke()
  pairs.forEach(([u,v],i)=>{
    const group=labels?.[i]??0
    const dark=document.body.classList.contains('dark')
    ctx.fillStyle=(dark?['#56e0c9','#ffb271','#b8adff','#ff9bc4']:['#00695f','#a54a00','#5941b5','#a82060'])[group]
    ctx.beginPath()
    const px=X(u),py=Y(v)
    if(group===0) ctx.arc(px,py,5,0,2*Math.PI)
    else if(group===1) ctx.rect(px-5,py-5,10,10)
    else {
      ctx.moveTo(px,py-7)
      ctx.lineTo(px+6,py+(group===2?5:0))
      if(group===3) ctx.lineTo(px,py+7)
      ctx.lineTo(px-6,py+(group===2?5:0))
    }
    ctx.fill()
  })
}
let workbook=null
async function openSheet(file,index) {
  const grid=await readExcel(file,{sheet:index+1,trim:false})
  const csv=Papa.unparse(grid.map(row=>row.map(v=>v instanceof Date?v.toISOString():v??'')))
  load(csv,file.name+' · '+$('sheet').options[index].text,true)
}
$('sheet').onchange=async()=>{
  busy(true)
  try {
    await openSheet(workbook,$('sheet').selectedIndex)
    $('sheet').dataset.index=$('sheet').selectedIndex
  } catch {
    $('sheet').selectedIndex=Number($('sheet').dataset.index)
    $('error').textContent='Sheet not loaded. Check the headers and size. The previous data is still displayed.'
  } finally { busy(false) }
}
$('print').onclick=()=>{render();if(rows.length) window.print()}
$('open').onclick=()=>$('file').click()
$('filters').onsubmit=e=>{e.preventDefault(); render()}
function busy(active) {
  for(const id of ['open','sheet','reset']) $(id).disabled=active
  $('workspace').setAttribute('aria-busy',String(active))
}
$('file').onchange=async e=>{
  const file=e.target.files[0]
  if(!file) return
  busy(true)
  try {
    if(file.size>20*1024**2) throw Error('Choose a CSV up to 20 MB.')
    if(file.name.toLowerCase().endsWith('.xlsx')) {
      const sheets=await readSheetNames(file)
      const previous=Array.from($('sheet').options)
      $('sheet').replaceChildren(...sheets.map((s,i)=>new Option(s,i)))
      for(let i=0;i<sheets.length;i++) {
        try { await openSheet(file,i) } catch { continue }
        workbook=file
        $('sheet').selectedIndex=i
        $('sheet').dataset.index=i
        $('sheet').hidden=false
        return
      }
      $('sheet').replaceChildren(...previous)
      throw Error('No readable sheet with unique headers and data.')
    }
    load(new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()),file.name)
  } catch { $('error').textContent='File not loaded. Check the 20 MiB limit, unique headers, UTF-8 CSV or readable XLSX format. Previous data remains displayed.' } finally { busy(false) }
  e.target.value=''
}
$('reset').onclick=()=>load(demo,'Demo · Retail sales in Bangladesh')
$('clear').onclick=()=>{clear();render()}
$('theme').onclick=()=>{
  $('theme').textContent=document.body.classList.toggle('dark')?'Light mode':'Dark mode'
  model()
}
$('export').onclick=()=>{
  render()
  if(!rows.length) return
  const link=document.createElement('a')
  const csv=Papa.unparse([names,...rows],{escapeFormulae:/^(?:\s*[=+@-]|[\t\r\n])/})
  link.href=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv'}))
  link.download='datalens-filtered.csv'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}
$('field').onchange=distribution
for(const id of ['x','y','k']) $(id).onchange=model
let timer
for(const id of ['search','match','column','complete','unique']) $(id).oninput=()=>{
  clearTimeout(timer)
  timer=setTimeout(render,180)
}
$('reset').click()

for(const region of document.querySelectorAll('.scroll')) {
  region.tabIndex=0
  region.setAttribute('role','region')
  region.setAttribute('aria-label',region.closest('article').querySelector('h2').textContent+' data')
}
initPolicies()
